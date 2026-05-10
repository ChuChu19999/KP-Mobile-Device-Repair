"""Вкладки и диалоги главного окна (tkinter)."""

from __future__ import annotations
import tkinter as tk
from datetime import date
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk
from typing import Any
import asyncpg
from repair_desktop import tkinter_db as db
from repair_desktop.async_runner import run_async
from repair_desktop.roles import (
    can_create_order,
    can_edit_clients_devices,
    can_edit_order_workflow,
    is_admin,
    session_role,
)


def build_main_ui(parent: ttk.Frame, app: Any) -> None:
    menubar = tk.Menu(app)
    app.config(menu=menubar)
    file_m = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Файл", menu=file_m)
    file_m.add_command(label="Сменить пользователя", command=app.logout)
    file_m.add_separator()
    file_m.add_command(label="Выход", command=app._on_close)

    nb = ttk.Notebook(parent)
    nb.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

    nb.add(ClientsPanel(nb, app), text="Клиенты")
    nb.add(DevicesPanel(nb, app), text="Устройства")
    nb.add(OrdersPanel(nb, app), text="Заявки")
    nb.add(ServicesPanel(nb, app), text="Услуги")
    if is_admin(session_role(app)):
        nb.add(UsersPanel(nb, app), text="Пользователи")


def _pages_total(total: int) -> int:
    return max(1, (total + db.PAGE_SIZE - 1) // db.PAGE_SIZE)


class ClientsPanel(ttk.Frame):
    def __init__(self, parent: ttk.Notebook, app: Any) -> None:
        super().__init__(parent)
        self.app = app
        self.page = 1
        self.total = 0
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, pady=4)
        ttk.Label(bar, text="Поиск:").pack(side=tk.LEFT, padx=2)
        self.search_e = ttk.Entry(bar, width=22)
        self.search_e.pack(side=tk.LEFT, padx=2)
        ttk.Label(bar, text="Телефон:").pack(side=tk.LEFT, padx=2)
        self.phone_e = ttk.Entry(bar, width=14)
        self.phone_e.pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Применить", command=self._apply).pack(
            side=tk.LEFT, padx=4
        )
        self.can_edit = can_edit_clients_devices(session_role(app))
        if self.can_edit:
            ttk.Button(bar, text="Создать", command=self._create).pack(
                side=tk.LEFT, padx=4
            )
            ttk.Button(bar, text="Изменить", command=self._edit).pack(
                side=tk.LEFT, padx=2
            )
            ttk.Button(bar, text="Удалить", command=self._delete).pack(
                side=tk.LEFT, padx=2
            )

        tree_f = ttk.Frame(self)
        tree_f.pack(fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(tree_f)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree = ttk.Treeview(
            tree_f,
            columns=("fn", "ph", "em", "note"),
            show="headings",
            yscrollcommand=scroll.set,
            height=16,
        )
        scroll.config(command=self.tree.yview)
        for c, t, w in (
            ("fn", "ФИО", 220),
            ("ph", "Телефон", 110),
            ("em", "Email", 180),
            ("note", "Заметка", 200),
        ):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        pg = ttk.Frame(self)
        pg.pack(fill=tk.X, pady=4)
        ttk.Button(pg, text="«", width=3, command=self._prev).pack(side=tk.LEFT)
        self.lbl = ttk.Label(pg, text="")
        self.lbl.pack(side=tk.LEFT, padx=8)
        ttk.Button(pg, text="»", width=3, command=self._next).pack(side=tk.LEFT)
        self.refresh()

    def _apply(self) -> None:
        self.page = 1
        self.refresh()

    def _prev(self) -> None:
        if self.page > 1:
            self.page -= 1
            self.refresh()

    def _next(self) -> None:
        if self.page < _pages_total(self.total):
            self.page += 1
            self.refresh()

    def _sel_id(self) -> str | None:
        sel = self.tree.selection()
        return str(sel[0]) if sel else None

    def refresh(self) -> None:
        try:
            rows, self.total = run_async(
                db.fetch_clients_page(
                    self.page,
                    self.search_e.get().strip(),
                    self.phone_e.get().strip(),
                )
            )
        except Exception as e:
            messagebox.showerror("Клиенты", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            note = (r["note"] or "")[:40]
            self.tree.insert(
                "",
                tk.END,
                iid=r["id"],
                values=(r["full_name"], r["phone"], r["email"], note),
            )
        self.lbl.config(
            text=f"стр. {self.page}/{_pages_total(self.total)}, всего {self.total}"
        )

    def _create(self) -> None:
        ClientDialog(self.app, self.refresh)

    def _edit(self) -> None:
        cid = self._sel_id()
        if not cid:
            messagebox.showwarning("Клиенты", "Выберите строку.")
            return
        ClientDialog(self.app, self.refresh, cid)

    def _delete(self) -> None:
        cid = self._sel_id()
        if not cid:
            messagebox.showwarning("Клиенты", "Выберите строку.")
            return
        if not messagebox.askyesno("Удаление", "Удалить клиента из базы?"):
            return
        try:
            run_async(db.delete_client(cid))
        except asyncpg.ForeignKeyViolationError:
            messagebox.showerror("Ошибка", "Есть связанные записи.")
            return
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.refresh()


class ClientDialog:
    def __init__(
        self,
        app: Any,
        on_done: Any,
        client_id: str | None = None,
    ) -> None:
        self.win = tk.Toplevel(app)
        self.win.title("Клиент" if client_id else "Новый клиент")
        self.win.transient(app)
        self.win.grab_set()
        self.on_done = on_done
        self.client_id = client_id
        f = ttk.Frame(self.win, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text="ФИО").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.fn = ttk.Entry(f, width=44)
        self.fn.grid(row=0, column=1, pady=2)
        ttk.Label(f, text="Телефон").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.ph = ttk.Entry(f, width=44)
        self.ph.grid(row=1, column=1, pady=2)
        ttk.Label(f, text="Email").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.em = ttk.Entry(f, width=44)
        self.em.grid(row=2, column=1, pady=2)
        ttk.Label(f, text="Заметка").grid(row=3, column=0, sticky=tk.NW, pady=2)
        self.nt = tk.Text(f, width=44, height=4)
        self.nt.grid(row=3, column=1, pady=2)
        bf = ttk.Frame(f)
        bf.grid(row=4, column=0, columnspan=2, pady=12)
        ttk.Button(bf, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=4)
        ttk.Button(bf, text="Отмена", command=self.win.destroy).pack(
            side=tk.LEFT, padx=4
        )
        if client_id:
            row = run_async(db.get_client(client_id))
            if row:
                self.fn.insert(0, row["full_name"])
                self.ph.insert(0, row["phone"])
                self.em.insert(0, row["email"] or "")
                self.nt.insert("1.0", row["note"] or "")

    def _save(self) -> None:
        fn = self.fn.get().strip()
        ph = self.ph.get().strip()
        em = self.em.get().strip()
        nt = self.nt.get("1.0", tk.END).strip()
        if len(fn) < 1 or len(ph) < 5:
            messagebox.showwarning("Проверка", "ФИО и телефон (мин. 5 символов).")
            return
        email_val = em if em and "@" in em else None
        try:
            if self.client_id:
                run_async(
                    db.update_client(self.client_id, fn, ph, email_val, nt or None)
                )
            else:
                run_async(db.insert_client(fn, ph, email_val, nt or None))
        except asyncpg.UniqueViolationError:
            messagebox.showerror("Ошибка", "Такой телефон или email уже есть.")
            return
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.win.destroy()
        self.on_done()


class DevicesPanel(ttk.Frame):
    def __init__(self, parent: ttk.Notebook, app: Any) -> None:
        super().__init__(parent)
        self.app = app
        self.page = 1
        self.total = 0
        self._client_ids: list[str] = []
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, pady=4)
        ttk.Label(bar, text="Клиент:").pack(side=tk.LEFT)
        self.cb = ttk.Combobox(bar, width=36, state="readonly")
        self.cb.pack(side=tk.LEFT, padx=4)
        ttk.Label(bar, text="Модель:").pack(side=tk.LEFT)
        self.model_e = ttk.Entry(bar, width=18)
        self.model_e.pack(side=tk.LEFT, padx=4)
        ttk.Button(bar, text="Применить", command=self._apply).pack(
            side=tk.LEFT, padx=4
        )
        self.can_edit = can_edit_clients_devices(session_role(app))
        if self.can_edit:
            ttk.Button(bar, text="Создать", command=self._create).pack(
                side=tk.LEFT, padx=4
            )
            ttk.Button(bar, text="Изменить", command=self._edit).pack(
                side=tk.LEFT, padx=2
            )
            ttk.Button(bar, text="Удалить", command=self._delete).pack(
                side=tk.LEFT, padx=2
            )
        self._fill_clients()
        tree_f = ttk.Frame(self)
        tree_f.pack(fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(tree_f)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree = ttk.Treeview(
            tree_f,
            columns=("cn", "man", "mod", "imei"),
            show="headings",
            yscrollcommand=scroll.set,
            height=16,
        )
        scroll.config(command=self.tree.yview)
        for c, t, w in (
            ("cn", "Клиент", 180),
            ("man", "Производитель", 120),
            ("mod", "Модель", 140),
            ("imei", "IMEI/серийный", 140),
        ):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        pg = ttk.Frame(self)
        pg.pack(fill=tk.X, pady=4)
        ttk.Button(pg, text="«", width=3, command=self._prev).pack(side=tk.LEFT)
        self.lbl = ttk.Label(pg, text="")
        self.lbl.pack(side=tk.LEFT, padx=8)
        ttk.Button(pg, text="»", width=3, command=self._next).pack(side=tk.LEFT)
        self.refresh()

    def _fill_clients(self) -> None:
        rows = run_async(db.fetch_client_options())
        labels = [f'{r["full_name"]} ({r["phone"]})' for r in rows]
        self._client_ids = [r["id"] for r in rows]
        self.cb["values"] = ("",) + tuple(labels)
        self.cb.current(0)

    def _filter_client_id(self) -> str | None:
        i = self.cb.current()
        if i <= 0:
            return None
        return self._client_ids[i - 1]

    def _apply(self) -> None:
        self.page = 1
        self.refresh()

    def _prev(self) -> None:
        if self.page > 1:
            self.page -= 1
            self.refresh()

    def _next(self) -> None:
        if self.page < _pages_total(self.total):
            self.page += 1
            self.refresh()

    def _sel_id(self) -> str | None:
        sel = self.tree.selection()
        return str(sel[0]) if sel else None

    def refresh(self) -> None:
        try:
            rows, self.total = run_async(
                db.fetch_devices_page(
                    self.page,
                    self._filter_client_id(),
                    self.model_e.get().strip(),
                )
            )
        except Exception as e:
            messagebox.showerror("Устройства", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert(
                "",
                tk.END,
                iid=r["id"],
                values=(r["cn"], r["manufacturer"], r["model"], r["imei_or_serial"]),
            )
        self.lbl.config(
            text=f"стр. {self.page}/{_pages_total(self.total)}, всего {self.total}"
        )

    def _create(self) -> None:
        lock = self._filter_client_id()
        DeviceDialog(self.app, self.refresh, locked_client_id=lock)

    def _edit(self) -> None:
        did = self._sel_id()
        if not did:
            messagebox.showwarning("Устройства", "Выберите строку.")
            return
        DeviceDialog(self.app, self.refresh, device_id=did)

    def _delete(self) -> None:
        did = self._sel_id()
        if not did:
            messagebox.showwarning("Устройства", "Выберите строку.")
            return
        if not messagebox.askyesno("Удаление", "Удалить устройство?"):
            return
        try:
            run_async(db.delete_device(did))
        except asyncpg.ForeignKeyViolationError:
            messagebox.showerror("Ошибка", "Есть связанные заявки.")
            return
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.refresh()


class DeviceDialog:
    def __init__(
        self,
        app: Any,
        on_done: Any,
        device_id: str | None = None,
        locked_client_id: str | None = None,
    ) -> None:
        self.win = tk.Toplevel(app)
        self.win.title("Устройство" if device_id else "Новое устройство")
        self.win.transient(app)
        self.win.grab_set()
        self.on_done = on_done
        self.device_id = device_id
        self.locked = locked_client_id
        f = ttk.Frame(self.win, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        rows = run_async(db.fetch_client_options())
        labels = [f'{r["full_name"]} ({r["phone"]})' for r in rows]
        self.ids = [r["id"] for r in rows]
        ttk.Label(f, text="Клиент").grid(row=0, column=0, sticky=tk.W)
        self.cb = ttk.Combobox(f, width=40, state="readonly", values=labels)
        self.cb.grid(row=0, column=1, pady=4)
        if not labels:
            messagebox.showwarning(
                "Клиенты", "Сначала создайте клиента.", parent=self.win
            )
            self.win.destroy()
            return
        ttk.Label(f, text="Производитель").grid(row=1, column=0, sticky=tk.W)
        self.man = ttk.Entry(f, width=42)
        self.man.grid(row=1, column=1, pady=4)
        ttk.Label(f, text="Модель").grid(row=2, column=0, sticky=tk.W)
        self.mod = ttk.Entry(f, width=42)
        self.mod.grid(row=2, column=1, pady=4)
        ttk.Label(f, text="IMEI / серийный").grid(row=3, column=0, sticky=tk.W)
        self.imei = ttk.Entry(f, width=42)
        self.imei.grid(row=3, column=1, pady=4)
        ttk.Label(f, text="Состояние при приёмке").grid(row=4, column=0, sticky=tk.W)
        self.cond = ttk.Entry(f, width=42)
        self.cond.grid(row=4, column=1, pady=4)
        bf = ttk.Frame(f)
        bf.grid(row=5, column=0, columnspan=2, pady=12)
        ttk.Button(bf, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=4)
        ttk.Button(bf, text="Отмена", command=self.win.destroy).pack(
            side=tk.LEFT, padx=4
        )

        if device_id:
            row = run_async(db.get_device(device_id))
            if row:
                try:
                    ix = self.ids.index(row["client_id"])
                    self.cb.current(ix)
                except ValueError:
                    pass
                self.cb.configure(state="disabled")
                self.man.insert(0, row["manufacturer"])
                self.mod.insert(0, row["model"])
                self.imei.insert(0, row["imei_or_serial"])
                self.cond.insert(0, row["intake_condition"])
        elif self.locked:
            try:
                ix = self.ids.index(self.locked)
                self.cb.current(ix)
            except ValueError:
                pass

    def _save(self) -> None:
        ix = self.cb.current()
        if ix < 0:
            messagebox.showwarning("Проверка", "Выберите клиента.")
            return
        cid = self.ids[ix]
        man = self.man.get().strip()
        mod = self.mod.get().strip()
        imei = self.imei.get().strip()
        cond = self.cond.get().strip()
        if not all((man, mod, imei, cond)):
            messagebox.showwarning("Проверка", "Заполните все поля.")
            return
        try:
            if self.device_id:
                run_async(db.update_device(self.device_id, man, mod, imei, cond))
            else:
                run_async(db.insert_device(cid, man, mod, imei, cond))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.win.destroy()
        self.on_done()


class OrdersPanel(ttk.Frame):
    def __init__(self, parent: ttk.Notebook, app: Any) -> None:
        super().__init__(parent)
        self.app = app
        self.page = 1
        self.total = 0
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, pady=2)
        ttk.Label(bar, text="Статус:").pack(side=tk.LEFT)
        self.st = ttk.Combobox(
            bar,
            width=18,
            state="readonly",
            values=("",) + tuple(x[0] for x in db.STATUS_LABELS),
        )
        self.st.pack(side=tk.LEFT, padx=2)
        self.st.current(0)
        ttk.Label(bar, text="Дата с").pack(side=tk.LEFT)
        self.df = ttk.Entry(bar, width=11)
        self.df.pack(side=tk.LEFT, padx=2)
        ttk.Label(bar, text="по").pack(side=tk.LEFT)
        self.dt = ttk.Entry(bar, width=11)
        self.dt.pack(side=tk.LEFT, padx=2)
        bar2 = ttk.Frame(self)
        bar2.pack(fill=tk.X, pady=2)
        ttk.Label(bar2, text="Клиент:").pack(side=tk.LEFT)
        self.cs = ttk.Entry(bar2, width=20)
        self.cs.pack(side=tk.LEFT, padx=2)
        ttk.Label(bar2, text="Модель:").pack(side=tk.LEFT)
        self.dm = ttk.Entry(bar2, width=16)
        self.dm.pack(side=tk.LEFT, padx=2)
        ttk.Button(bar2, text="Применить", command=self._apply).pack(
            side=tk.LEFT, padx=6
        )
        self.can_create = can_create_order(session_role(app))
        if self.can_create:
            ttk.Button(bar2, text="Новая заявка", command=self._new).pack(
                side=tk.LEFT, padx=6
            )
        ttk.Button(bar2, text="Открыть", command=self._open).pack(side=tk.LEFT, padx=4)

        tree_f = ttk.Frame(self)
        tree_f.pack(fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(tree_f)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree = ttk.Treeview(
            tree_f,
            columns=("d", "st", "cl", "ph", "mod"),
            show="headings",
            yscrollcommand=scroll.set,
            height=14,
        )
        scroll.config(command=self.tree.yview)
        for c, t, w in (
            ("d", "Дата", 100),
            ("st", "Статус", 110),
            ("cl", "Клиент", 160),
            ("ph", "Телефон", 110),
            ("mod", "Модель", 140),
        ):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        pg = ttk.Frame(self)
        pg.pack(fill=tk.X, pady=4)
        ttk.Button(pg, text="«", width=3, command=self._prev).pack(side=tk.LEFT)
        self.lbl = ttk.Label(pg, text="")
        self.lbl.pack(side=tk.LEFT, padx=8)
        ttk.Button(pg, text="»", width=3, command=self._next).pack(side=tk.LEFT)
        self.refresh()

    def _status_value(self) -> str | None:
        i = self.st.current()
        if i <= 0:
            return None
        return db.STATUS_LABELS[i - 1][1]

    def _apply(self) -> None:
        self.page = 1
        self.refresh()

    def _prev(self) -> None:
        if self.page > 1:
            self.page -= 1
            self.refresh()

    def _next(self) -> None:
        if self.page < _pages_total(self.total):
            self.page += 1
            self.refresh()

    def _sel_id(self) -> str | None:
        sel = self.tree.selection()
        return str(sel[0]) if sel else None

    def refresh(self) -> None:
        df_s, dt_s = self.df.get().strip(), self.dt.get().strip()
        df = dt = None
        if df_s:
            try:
                df = date.fromisoformat(df_s)
            except ValueError:
                messagebox.showwarning("Дата", "Формат даты «с»: ГГГГ-ММ-ДД")
                return
        if dt_s:
            try:
                dt = date.fromisoformat(dt_s)
            except ValueError:
                messagebox.showwarning("Дата", "Формат даты «по»: ГГГГ-ММ-ДД")
                return
        try:
            rows, self.total = run_async(
                db.fetch_orders_page(
                    self.page,
                    self._status_value(),
                    df,
                    dt,
                    self.cs.get().strip(),
                    self.dm.get().strip(),
                )
            )
        except Exception as e:
            messagebox.showerror("Заявки", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert(
                "",
                tk.END,
                iid=r["id"],
                values=(r["intake_date"], r["status"], r["fn"], r["ph"], r["dm"]),
            )
        self.lbl.config(
            text=f"стр. {self.page}/{_pages_total(self.total)}, всего {self.total}"
        )

    def _new(self) -> None:
        OrderCreateDialog(self.app, self.refresh)

    def _open(self) -> None:
        oid = self._sel_id()
        if not oid:
            messagebox.showwarning("Заявки", "Выберите заявку.")
            return
        OrderDetailDialog(self.app, oid, self.refresh)


class OrderCreateDialog:
    def __init__(self, app: Any, on_done: Any) -> None:
        self.app = app
        self.win = tk.Toplevel(app)
        self.win.title("Новая заявка")
        self.win.transient(app)
        self.win.grab_set()
        self.on_done = on_done
        f = ttk.Frame(self.win, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        crows = run_async(db.fetch_client_options())
        clabels = [f'{r["full_name"]} ({r["phone"]})' for r in crows]
        self.cids = [r["id"] for r in crows]
        ttk.Label(f, text="Клиент").grid(row=0, column=0, sticky=tk.W)
        self.ccb = ttk.Combobox(f, width=40, state="readonly", values=clabels)
        self.ccb.grid(row=0, column=1, pady=4)
        self.ccb.bind("<<ComboboxSelected>>", self._load_dev)
        ttk.Label(f, text="Устройство").grid(row=1, column=0, sticky=tk.W)
        self.dcb = ttk.Combobox(f, width=40, state="readonly")
        self.dcb.grid(row=1, column=1, pady=4)
        self.dids: list[str] = []
        ttk.Label(f, text="Дата приёмки").grid(row=2, column=0, sticky=tk.W)
        self.de = ttk.Entry(f, width=42)
        self.de.insert(0, date.today().isoformat())
        self.de.grid(row=2, column=1, pady=4)
        ttk.Label(f, text="Описание").grid(row=3, column=0, sticky=tk.NW)
        self.pr = tk.Text(f, width=42, height=4)
        self.pr.grid(row=3, column=1, pady=4)
        bf = ttk.Frame(f)
        bf.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(bf, text="Создать", command=self._save).pack(side=tk.LEFT, padx=4)
        ttk.Button(bf, text="Отмена", command=self.win.destroy).pack(
            side=tk.LEFT, padx=4
        )
        if not clabels:
            messagebox.showwarning(
                "Клиенты", "Сначала создайте клиента.", parent=self.win
            )
            self.win.after(100, self.win.destroy)

    def _load_dev(self, _e: Any = None) -> None:
        ix = self.ccb.current()
        if ix < 0:
            return
        cid = self.cids[ix]
        rows = run_async(db.fetch_devices_for_client(cid))
        self.dids = [r["id"] for r in rows]
        labels = [f'{r["manufacturer"]} {r["model"]}' for r in rows]
        self.dcb["values"] = labels
        if labels:
            self.dcb.current(0)
        else:
            self.dcb.set("")

    def _save(self) -> None:
        cix = self.ccb.current()
        if cix < 0:
            messagebox.showwarning("Проверка", "Выберите клиента.")
            return
        dix = self.dcb.current()
        if dix < 0 or not self.dids:
            messagebox.showwarning("Проверка", "Выберите устройство.")
            return
        ds = self.de.get().strip()
        try:
            idate = date.fromisoformat(ds)
        except ValueError:
            messagebox.showwarning("Проверка", "Дата: ГГГГ-ММ-ДД.")
            return
        prob = self.pr.get("1.0", tk.END).strip() or None
        try:
            oid = run_async(
                db.insert_order(self.cids[cix], self.dids[dix], idate, prob)
            )
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.win.destroy()
        self.on_done()
        OrderDetailDialog(self.app, oid, self.on_done)


class OrderDetailDialog:
    def __init__(self, app: Any, order_id: str, on_done: Any) -> None:
        self.app = app
        self.order_id = order_id
        self.on_done = on_done
        self.win = tk.Toplevel(app)
        self.win.title(f"Заявка {order_id[:8]}…")
        self.win.transient(app)
        self.win.grab_set()
        self.win.geometry("720x520")
        main = ttk.Frame(self.win, padding=8)
        main.pack(fill=tk.BOTH, expand=True)
        self.info = ttk.Label(main, text="", justify=tk.LEFT)
        self.info.pack(anchor=tk.W, pady=4)
        role = session_role(app)
        self.edit_wf = can_edit_order_workflow(role)
        self.adm = is_admin(role)
        self.status_cb: ttk.Combobox | None = None
        self.prob_e: tk.Text | None = None
        if self.edit_wf:
            sf = ttk.LabelFrame(main, text="Статус и описание", padding=6)
            sf.pack(fill=tk.X, pady=4)
            ttk.Label(sf, text="Статус").grid(row=0, column=0, sticky=tk.W)
            self.status_cb = ttk.Combobox(
                sf,
                width=24,
                state="readonly",
                values=tuple(x[0] for x in db.STATUS_LABELS),
            )
            self.status_cb.grid(row=0, column=1, padx=4)
            ttk.Label(sf, text="Описание").grid(row=1, column=0, sticky=tk.NW)
            self.prob_e = tk.Text(sf, width=60, height=3)
            self.prob_e.grid(row=1, column=1, padx=4, pady=4)
            ttk.Button(sf, text="Сохранить", command=self._save_header).grid(
                row=2, column=1, sticky=tk.W, pady=4
            )
        lf = ttk.LabelFrame(main, text="Работы по заявке", padding=6)
        lf.pack(fill=tk.BOTH, expand=True, pady=4)
        scroll = ttk.Scrollbar(lf)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.lines = ttk.Treeview(
            lf,
            columns=("svc", "q", "p", "sum"),
            show="headings",
            yscrollcommand=scroll.set,
            height=10,
        )
        scroll.config(command=self.lines.yview)
        for c, t, w in (
            ("svc", "Услуга", 240),
            ("q", "Кол-во", 60),
            ("p", "Цена", 80),
            ("sum", "Сумма", 80),
        ):
            self.lines.heading(c, text=t)
            self.lines.column(c, width=w)
        self.lines.pack(fill=tk.BOTH, expand=True)
        bf = ttk.Frame(main)
        bf.pack(fill=tk.X, pady=4)
        if self.edit_wf:
            ttk.Button(bf, text="Добавить строку", command=self._add_line).pack(
                side=tk.LEFT, padx=4
            )
            ttk.Button(bf, text="Удалить строку", command=self._del_line).pack(
                side=tk.LEFT, padx=4
            )
        if self.adm:
            ttk.Button(bf, text="Удалить заявку", command=self._del_order).pack(
                side=tk.LEFT, padx=12
            )
        ttk.Button(bf, text="Закрыть", command=self.win.destroy).pack(
            side=tk.RIGHT, padx=4
        )
        self._reload()

    def _reload(self) -> None:
        o, lines, total = run_async(db.fetch_order_detail(self.order_id))
        if not o:
            messagebox.showerror("Ошибка", "Заявка не найдена.")
            self.win.destroy()
            return
        self.info.config(
            text=(
                f"Клиент: {o['cn']}  {o['cp']}\n"
                f"Устройство: {o['dm']}\n"
                f"Дата приёмки: {o['intake_date']}   Статус: {o['status']}\n"
                f"Итого ₽: {total}"
            )
        )
        if self.edit_wf and self.status_cb and self.prob_e:
            vals = [x[1] for x in db.STATUS_LABELS]
            try:
                ix = vals.index(o["status"])
                self.status_cb.current(ix)
            except ValueError:
                pass
            self.prob_e.delete("1.0", tk.END)
            self.prob_e.insert("1.0", o["problem_description"] or "")
        self.lines.delete(*self.lines.get_children())
        for ln in lines:
            self.lines.insert(
                "",
                tk.END,
                iid=ln["id"],
                values=(ln["sn"], ln["quantity"], ln["unit_price_rub"], ln["lt"]),
            )

    def _save_header(self) -> None:
        if not self.status_cb or not self.prob_e:
            return
        ix = self.status_cb.current()
        if ix < 0:
            return
        st = db.STATUS_LABELS[ix][1]
        pr = self.prob_e.get("1.0", tk.END).strip() or None
        try:
            run_async(db.update_order_status_problem(self.order_id, st, pr))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self._reload()
        self.on_done()

    def _add_line(self) -> None:
        OrderLineDialog(self.win, self.order_id, self._reload)

    def _del_line(self) -> None:
        sel = self.lines.selection()
        if not sel:
            messagebox.showwarning("Строка", "Выберите строку.")
            return
        lid = str(sel[0])
        if not messagebox.askyesno("Удаление", "Удалить строку?"):
            return
        try:
            run_async(db.delete_order_line(self.order_id, lid))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self._reload()
        self.on_done()

    def _del_order(self) -> None:
        if not messagebox.askyesno("Удаление", "Удалить заявку полностью?"):
            return
        try:
            run_async(db.delete_order(self.order_id))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.win.destroy()
        self.on_done()


class OrderLineDialog:
    def __init__(self, parent: tk.Toplevel, order_id: str, on_done: Any) -> None:
        self.win = tk.Toplevel(parent)
        self.win.title("Добавить работу")
        self.win.transient(parent)
        self.win.grab_set()
        self.order_id = order_id
        self.on_done = on_done
        f = ttk.Frame(self.win, padding=10)
        f.pack(fill=tk.BOTH, expand=True)
        rows = run_async(db.fetch_services_options())
        labels = [f'{r["name"]} — {r["price_rub"]} ₽' for r in rows]
        self.sids = [r["id"] for r in rows]
        ttk.Label(f, text="Услуга").grid(row=0, column=0, sticky=tk.W)
        self.cb = ttk.Combobox(f, width=44, state="readonly", values=labels)
        self.cb.grid(row=0, column=1, pady=4)
        ttk.Label(f, text="Кол-во").grid(row=1, column=0, sticky=tk.W)
        self.qty = ttk.Entry(f, width=12)
        self.qty.insert(0, "1")
        self.qty.grid(row=1, column=1, sticky=tk.W, pady=4)
        ttk.Label(f, text="Цена за ед.").grid(row=2, column=0, sticky=tk.W)
        self.price = ttk.Entry(f, width=16)
        self.price.grid(row=2, column=1, sticky=tk.W, pady=4)
        bf = ttk.Frame(f)
        bf.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(bf, text="Добавить", command=self._save).pack(side=tk.LEFT, padx=4)
        ttk.Button(bf, text="Отмена", command=self.win.destroy).pack(
            side=tk.LEFT, padx=4
        )

    def _save(self) -> None:
        ix = self.cb.current()
        if ix < 0:
            messagebox.showwarning("Проверка", "Выберите услугу.")
            return
        try:
            q = int(self.qty.get().strip())
            if q < 1:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Проверка", "Количество — целое число ≥ 1.")
            return
        try:
            price = Decimal(self.price.get().strip().replace(",", "."))
            if price < 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            messagebox.showwarning("Проверка", "Некорректная цена.")
            return
        try:
            run_async(db.insert_order_line(self.order_id, self.sids[ix], q, price))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.win.destroy()
        self.on_done()


class ServicesPanel(ttk.Frame):
    def __init__(self, parent: ttk.Notebook, app: Any) -> None:
        super().__init__(parent)
        self.app = app
        self.page = 1
        self.total = 0
        self.adm = is_admin(session_role(app))
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, pady=4)
        ttk.Label(bar, text="Название:").pack(side=tk.LEFT)
        self.se = ttk.Entry(bar, width=28)
        self.se.pack(side=tk.LEFT, padx=4)
        ttk.Button(bar, text="Применить", command=self._apply).pack(
            side=tk.LEFT, padx=4
        )
        if self.adm:
            ttk.Button(bar, text="Создать", command=self._create).pack(
                side=tk.LEFT, padx=4
            )
            ttk.Button(bar, text="Изменить", command=self._edit).pack(
                side=tk.LEFT, padx=2
            )
            ttk.Button(bar, text="Удалить", command=self._delete).pack(
                side=tk.LEFT, padx=2
            )
        tree_f = ttk.Frame(self)
        tree_f.pack(fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(tree_f)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree = ttk.Treeview(
            tree_f,
            columns=("name", "price"),
            show="headings",
            yscrollcommand=scroll.set,
            height=16,
        )
        scroll.config(command=self.tree.yview)
        self.tree.heading("name", text="Название")
        self.tree.heading("price", text="Цена ₽")
        self.tree.column("name", width=420)
        self.tree.column("price", width=100)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        pg = ttk.Frame(self)
        pg.pack(fill=tk.X, pady=4)
        ttk.Button(pg, text="«", width=3, command=self._prev).pack(side=tk.LEFT)
        self.lbl = ttk.Label(pg, text="")
        self.lbl.pack(side=tk.LEFT, padx=8)
        ttk.Button(pg, text="»", width=3, command=self._next).pack(side=tk.LEFT)
        self.refresh()

    def _apply(self) -> None:
        self.page = 1
        self.refresh()

    def _prev(self) -> None:
        if self.page > 1:
            self.page -= 1
            self.refresh()

    def _next(self) -> None:
        if self.page < _pages_total(self.total):
            self.page += 1
            self.refresh()

    def _sel_id(self) -> str | None:
        sel = self.tree.selection()
        return str(sel[0]) if sel else None

    def refresh(self) -> None:
        try:
            rows, self.total = run_async(
                db.fetch_services_page(self.page, self.se.get().strip())
            )
        except Exception as e:
            messagebox.showerror("Услуги", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert(
                "",
                tk.END,
                iid=r["id"],
                values=(r["name"], r["price_rub"]),
            )
        self.lbl.config(
            text=f"стр. {self.page}/{_pages_total(self.total)}, всего {self.total}"
        )

    def _create(self) -> None:
        ServiceDialog(self.app, self.refresh)

    def _edit(self) -> None:
        sid = self._sel_id()
        if not sid:
            messagebox.showwarning("Услуги", "Выберите строку.")
            return
        ServiceDialog(self.app, self.refresh, sid)

    def _delete(self) -> None:
        sid = self._sel_id()
        if not sid:
            messagebox.showwarning("Услуги", "Выберите строку.")
            return
        if not messagebox.askyesno("Удаление", "Удалить услугу?"):
            return
        try:
            run_async(db.delete_service(sid))
        except asyncpg.ForeignKeyViolationError:
            messagebox.showerror("Ошибка", "Услуга используется в заявках.")
            return
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.refresh()


class ServiceDialog:
    def __init__(self, app: Any, on_done: Any, service_id: str | None = None) -> None:
        self.win = tk.Toplevel(app)
        self.win.title("Услуга" if service_id else "Новая услуга")
        self.win.transient(app)
        self.win.grab_set()
        self.on_done = on_done
        self.sid = service_id
        f = ttk.Frame(self.win, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text="Название").grid(row=0, column=0, sticky=tk.W)
        self.nm = ttk.Entry(f, width=40)
        self.nm.grid(row=0, column=1, pady=4)
        ttk.Label(f, text="Цена ₽").grid(row=1, column=0, sticky=tk.W)
        self.pr = ttk.Entry(f, width=40)
        self.pr.grid(row=1, column=1, pady=4)
        bf = ttk.Frame(f)
        bf.grid(row=2, column=0, columnspan=2, pady=10)
        ttk.Button(bf, text="Сохранить", command=self._save).pack(side=tk.LEFT, padx=4)
        ttk.Button(bf, text="Отмена", command=self.win.destroy).pack(
            side=tk.LEFT, padx=4
        )
        if service_id:
            row = run_async(db.get_service(service_id))
            if row:
                self.nm.insert(0, row["name"])
                self.pr.insert(0, row["price_rub"])

    def _save(self) -> None:
        nm = self.nm.get().strip()
        try:
            price = Decimal(self.pr.get().strip().replace(",", "."))
            if price < 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            messagebox.showwarning("Проверка", "Некорректная цена.")
            return
        if len(nm) < 1:
            messagebox.showwarning("Проверка", "Укажите название.")
            return
        try:
            if self.sid:
                run_async(db.update_service(self.sid, nm, price))
            else:
                run_async(db.insert_service(nm, price))
        except asyncpg.UniqueViolationError:
            messagebox.showerror("Ошибка", "Такое название уже есть.")
            return
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.win.destroy()
        self.on_done()


class UsersPanel(ttk.Frame):
    def __init__(self, parent: ttk.Notebook, app: Any) -> None:
        super().__init__(parent)
        self.app = app
        self.page = 1
        self.total = 0
        bar = ttk.Frame(self)
        bar.pack(fill=tk.X, pady=4)
        ttk.Button(bar, text="Создать пользователя", command=self._create).pack(
            side=tk.LEFT, padx=4
        )
        tree_f = ttk.Frame(self)
        tree_f.pack(fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(tree_f)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree = ttk.Treeview(
            tree_f,
            columns=("em", "fn", "role", "act"),
            show="headings",
            yscrollcommand=scroll.set,
            height=18,
        )
        scroll.config(command=self.tree.yview)
        for c, t, w in (
            ("em", "Email", 240),
            ("fn", "ФИО", 200),
            ("role", "Роль", 100),
            ("act", "Активен", 70),
        ):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        pg = ttk.Frame(self)
        pg.pack(fill=tk.X, pady=4)
        ttk.Button(pg, text="«", width=3, command=self._prev).pack(side=tk.LEFT)
        self.lbl = ttk.Label(pg, text="")
        self.lbl.pack(side=tk.LEFT, padx=8)
        ttk.Button(pg, text="»", width=3, command=self._next).pack(side=tk.LEFT)
        self.refresh()

    def _prev(self) -> None:
        if self.page > 1:
            self.page -= 1
            self.refresh()

    def _next(self) -> None:
        if self.page < _pages_total(self.total):
            self.page += 1
            self.refresh()

    def refresh(self) -> None:
        try:
            rows, self.total = run_async(db.fetch_users_page(self.page))
        except Exception as e:
            messagebox.showerror("Пользователи", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert(
                "",
                tk.END,
                values=(
                    r["email"],
                    r["full_name"],
                    r["role"],
                    "да" if r["is_active"] else "нет",
                ),
            )
        self.lbl.config(
            text=f"стр. {self.page}/{_pages_total(self.total)}, всего {self.total}"
        )

    def _create(self) -> None:
        UserCreateDialog(self.app, self.refresh)


class UserCreateDialog:
    def __init__(self, app: Any, on_done: Any) -> None:
        self.win = tk.Toplevel(app)
        self.win.title("Новый пользователь")
        self.win.transient(app)
        self.win.grab_set()
        self.on_done = on_done
        f = ttk.Frame(self.win, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text="Email").grid(row=0, column=0, sticky=tk.W)
        self.em = ttk.Entry(f, width=36)
        self.em.grid(row=0, column=1, pady=4)
        ttk.Label(f, text="Пароль").grid(row=1, column=0, sticky=tk.W)
        self.pw = ttk.Entry(f, width=36, show="*")
        self.pw.grid(row=1, column=1, pady=4)
        ttk.Label(f, text="ФИО").grid(row=2, column=0, sticky=tk.W)
        self.fn = ttk.Entry(f, width=36)
        self.fn.grid(row=2, column=1, pady=4)
        ttk.Label(f, text="Роль").grid(row=3, column=0, sticky=tk.W)
        self.role = ttk.Combobox(
            f,
            width=34,
            state="readonly",
            values=("admin", "master", "reception"),
        )
        self.role.grid(row=3, column=1, pady=4)
        self.role.current(2)
        bf = ttk.Frame(f)
        bf.grid(row=4, column=0, columnspan=2, pady=12)
        ttk.Button(bf, text="Создать", command=self._save).pack(side=tk.LEFT, padx=4)
        ttk.Button(bf, text="Отмена", command=self.win.destroy).pack(
            side=tk.LEFT, padx=4
        )

    def _save(self) -> None:
        import bcrypt

        em = self.em.get().strip()
        pw = self.pw.get()
        fn = self.fn.get().strip()
        rl = self.role.get()
        if not em or "@" not in em:
            messagebox.showwarning("Проверка", "Укажите email.")
            return
        if len(pw) < 8:
            messagebox.showwarning("Проверка", "Пароль не короче 8 символов.")
            return
        if len(fn) < 1:
            messagebox.showwarning("Проверка", "Укажите ФИО.")
            return
        salt = bcrypt.gensalt()
        h = bcrypt.hashpw(pw.encode("utf-8"), salt).decode("utf-8")
        try:
            run_async(db.insert_user(em, h, fn, rl))
        except asyncpg.UniqueViolationError:
            messagebox.showerror("Ошибка", "Такой email уже есть.")
            return
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.win.destroy()
        self.on_done()
