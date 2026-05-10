"""Локальный клиент на tkinter + asyncpg (те же данные и права, что у веб-приложения)."""

from __future__ import annotations
import tkinter as tk
from tkinter import messagebox, ttk
from repair_desktop.async_runner import run_async, stop_loop
from repair_desktop.db import close_pool
from repair_desktop.tkinter_panels import build_main_ui


class RepairGuiApp(tk.Tk):
    """Главное окно: после входа — вкладки с разделами."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Сервис ремонта — локальный клиент")
        self.minsize(900, 550)
        self.session_user: dict | None = None
        self._container: ttk.Frame | None = None
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._show_login()

    def _on_close(self) -> None:
        try:
            run_async(close_pool())
        except Exception:
            pass
        stop_loop()
        self.destroy()

    def _show_login(self) -> None:
        if self._container:
            self._container.destroy()
        self._container = ttk.Frame(self, padding=16)
        self._container.pack(fill=tk.BOTH, expand=True)

        ttk.Label(self._container, text="Вход", font=("", 14, "bold")).pack(
            pady=(0, 12)
        )
        row = ttk.Frame(self._container)
        row.pack(fill=tk.X, pady=4)
        ttk.Label(row, text="Email:", width=10).pack(side=tk.LEFT)
        self._email = ttk.Entry(row, width=40)
        self._email.pack(side=tk.LEFT, fill=tk.X, expand=True)

        row2 = ttk.Frame(self._container)
        row2.pack(fill=tk.X, pady=4)
        ttk.Label(row2, text="Пароль:", width=10).pack(side=tk.LEFT)
        self._password = ttk.Entry(row2, width=40, show="*")
        self._password.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Button(self._container, text="Войти", command=self._try_login).pack(pady=16)
        self._email.focus_set()
        self.bind("<Return>", lambda e: self._try_login())

    def _try_login(self) -> None:
        from repair_desktop.tkinter_db import login_user

        email = self._email.get().strip()
        pw = self._password.get()
        if not email or not pw:
            messagebox.showwarning("Вход", "Укажите email и пароль.")
            return
        try:
            user = run_async(login_user(email, pw))
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return
        if user is None:
            messagebox.showerror("Вход", "Неверный email или пароль.")
            return
        self.session_user = user
        self.unbind("<Return>")
        self._show_main()

    def logout(self) -> None:
        self.session_user = None
        self.unbind("<Return>")
        self._show_login()

    def _show_main(self) -> None:
        if self._container:
            self._container.destroy()
        self._container = ttk.Frame(self)
        self._container.pack(fill=tk.BOTH, expand=True)
        build_main_ui(self._container, self)


def main() -> None:
    app = RepairGuiApp()
    app.mainloop()


if __name__ == "__main__":
    main()
