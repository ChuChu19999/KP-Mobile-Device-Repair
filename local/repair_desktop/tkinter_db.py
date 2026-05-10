"""Асинхронные операции с БД для локального tkinter-клиента."""

from __future__ import annotations
import asyncio
from datetime import date
from decimal import Decimal
from typing import Any
import asyncpg
import bcrypt
from repair_desktop.db import get_pool

PAGE_SIZE = 20

STATUS_LABELS = [
    ("Принят", "accepted"),
    ("Диагностика", "in_diagnostics"),
    ("В ремонте", "in_repair"),
    ("Готов", "ready"),
    ("Выдан", "issued"),
]


async def login_user(email: str, password: str) -> dict | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT id::text, email, full_name, role::text, password_hash
            FROM users WHERE email = $1 AND is_active = TRUE
            """,
            email,
        )
    if row is None:
        return None

    def check() -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            row["password_hash"].encode("utf-8"),
        )

    if not await asyncio.to_thread(check):
        return None
    return {
        "id": row["id"],
        "email": row["email"],
        "full_name": row["full_name"],
        "role": row["role"],
    }


async def fetch_clients_page(
    page: int,
    search: str,
    phone_filter: str,
) -> tuple[list[asyncpg.Record], int]:
    offset = (page - 1) * PAGE_SIZE
    conditions: list[str] = ["1=1"]
    args: list[Any] = []
    n = 1
    if search:
        conditions.append(
            f"(full_name ILIKE ${n} OR phone ILIKE ${n} "
            f"OR COALESCE(email,'') ILIKE ${n})"
        )
        args.append(f"%{search}%")
        n += 1
    if phone_filter:
        conditions.append(f"phone ILIKE ${n}")
        args.append(f"%{phone_filter}%")
        n += 1
    where_clause = " AND ".join(conditions)
    lim_idx = n
    off_idx = n + 1
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM clients WHERE {where_clause}",
            *args,
        )
        rows = await conn.fetch(
            f"""
            SELECT id::text, full_name, phone, COALESCE(email, '') AS email,
                   COALESCE(note, '') AS note
            FROM clients
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${lim_idx} OFFSET ${off_idx}
            """,
            *args,
            PAGE_SIZE,
            offset,
        )
    return list(rows), int(total or 0)


async def insert_client(
    full_name: str, phone: str, email: str | None, note: str | None
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO clients (full_name, phone, email, note)
            VALUES ($1, $2, $3, $4)
            """,
            full_name,
            phone,
            email,
            note,
        )


async def update_client(
    client_id: str,
    full_name: str,
    phone: str,
    email: str | None,
    note: str | None,
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE clients
            SET full_name = $1, phone = $2, email = $3, note = $4,
                updated_at = NOW()
            WHERE id = $5::uuid
            """,
            full_name,
            phone,
            email,
            note,
            client_id,
        )


async def delete_client(client_id: str) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("DELETE FROM clients WHERE id = $1::uuid", client_id)


async def get_client(client_id: str) -> asyncpg.Record | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        return await conn.fetchrow(
            """
            SELECT full_name, phone, email, COALESCE(note, '') AS note
            FROM clients WHERE id = $1::uuid
            """,
            client_id,
        )


async def fetch_client_options() -> list[asyncpg.Record]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT id::text, full_name, phone
            FROM clients ORDER BY full_name LIMIT 500
            """
        )
    return list(rows)


async def fetch_devices_page(
    page: int,
    client_id: str | None,
    model_search: str,
) -> tuple[list[asyncpg.Record], int]:
    offset = (page - 1) * PAGE_SIZE
    conditions: list[str] = ["1=1"]
    args: list[Any] = []
    n = 1
    if client_id:
        conditions.append(f"d.client_id = ${n}::uuid")
        args.append(client_id)
        n += 1
    if model_search:
        conditions.append(f"d.model ILIKE ${n}")
        args.append(f"%{model_search}%")
        n += 1
    where_clause = " AND ".join(conditions)
    lim_idx = n
    off_idx = n + 1
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval(
            f"""
            SELECT COUNT(*) FROM devices d
            JOIN clients c ON c.id = d.client_id
            WHERE {where_clause}
            """,
            *args,
        )
        rows = await conn.fetch(
            f"""
            SELECT d.id::text, c.full_name AS cn, d.manufacturer, d.model,
                   d.imei_or_serial
            FROM devices d
            JOIN clients c ON c.id = d.client_id
            WHERE {where_clause}
            ORDER BY d.created_at DESC
            LIMIT ${lim_idx} OFFSET ${off_idx}
            """,
            *args,
            PAGE_SIZE,
            offset,
        )
    return list(rows), int(total or 0)


async def insert_device(
    client_id: str,
    manufacturer: str,
    model: str,
    imei_or_serial: str,
    intake_condition: str,
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO devices (
                client_id, manufacturer, model, imei_or_serial, intake_condition
            )
            VALUES ($1::uuid, $2, $3, $4, $5)
            """,
            client_id,
            manufacturer,
            model,
            imei_or_serial,
            intake_condition,
        )


async def update_device(
    device_id: str,
    manufacturer: str,
    model: str,
    imei_or_serial: str,
    intake_condition: str,
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE devices
            SET manufacturer = $1, model = $2, imei_or_serial = $3,
                intake_condition = $4, updated_at = NOW()
            WHERE id = $5::uuid
            """,
            manufacturer,
            model,
            imei_or_serial,
            intake_condition,
            device_id,
        )


async def get_device(device_id: str) -> asyncpg.Record | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        return await conn.fetchrow(
            """
            SELECT client_id::text, manufacturer, model, imei_or_serial,
                   intake_condition
            FROM devices WHERE id = $1::uuid
            """,
            device_id,
        )


async def delete_device(device_id: str) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("DELETE FROM devices WHERE id = $1::uuid", device_id)


async def fetch_orders_page(
    page: int,
    status: str | None,
    date_from: date | None,
    date_to: date | None,
    client_search: str,
    device_model: str,
) -> tuple[list[asyncpg.Record], int]:
    offset = (page - 1) * PAGE_SIZE
    conditions: list[str] = ["1=1"]
    args: list[Any] = []
    n = 1
    if status:
        conditions.append(f"o.status = ${n}::repair_status")
        args.append(status)
        n += 1
    if date_from:
        conditions.append(f"o.intake_date >= ${n}")
        args.append(date_from)
        n += 1
    if date_to:
        conditions.append(f"o.intake_date <= ${n}")
        args.append(date_to)
        n += 1
    if client_search:
        conditions.append(f"(c.full_name ILIKE ${n} OR c.phone ILIKE ${n})")
        args.append(f"%{client_search}%")
        n += 1
    if device_model:
        conditions.append(f"d.model ILIKE ${n}")
        args.append(f"%{device_model}%")
        n += 1
    where_clause = " AND ".join(conditions)
    lim_idx = n
    off_idx = n + 1
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval(
            f"""
            SELECT COUNT(*) FROM repair_orders o
            JOIN clients c ON c.id = o.client_id
            JOIN devices d ON d.id = o.device_id
            WHERE {where_clause}
            """,
            *args,
        )
        rows = await conn.fetch(
            f"""
            SELECT o.id::text, o.intake_date::text, o.status::text,
                   c.full_name AS fn, c.phone AS ph, d.model AS dm
            FROM repair_orders o
            JOIN clients c ON c.id = o.client_id
            JOIN devices d ON d.id = o.device_id
            WHERE {where_clause}
            ORDER BY o.intake_date DESC
            LIMIT ${lim_idx} OFFSET ${off_idx}
            """,
            *args,
            PAGE_SIZE,
            offset,
        )
    return list(rows), int(total or 0)


async def insert_order(
    client_id: str,
    device_id: str,
    intake_date: date,
    problem: str | None,
) -> str:
    pool = await get_pool()
    async with pool.acquire() as conn:
        ok = await conn.fetchval(
            """
            SELECT 1 FROM devices
            WHERE id = $1::uuid AND client_id = $2::uuid
            """,
            device_id,
            client_id,
        )
        if ok is None:
            raise ValueError("Устройство не принадлежит выбранному клиенту.")
        row = await conn.fetchrow(
            """
            INSERT INTO repair_orders (
                client_id, device_id, intake_date, status, problem_description
            )
            VALUES ($1::uuid, $2::uuid, $3::date, 'accepted', $4)
            RETURNING id::text
            """,
            client_id,
            device_id,
            intake_date,
            problem,
        )
    return row["id"]


async def fetch_order_detail(
    order_id: str,
) -> tuple[asyncpg.Record | None, list[asyncpg.Record], str]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        o = await conn.fetchrow(
            """
            SELECT
                o.id::text, o.intake_date::text, o.status::text,
                COALESCE(o.problem_description, '') AS problem_description,
                c.full_name AS cn, c.phone AS cp,
                d.model AS dm
            FROM repair_orders o
            JOIN clients c ON c.id = o.client_id
            JOIN devices d ON d.id = o.device_id
            WHERE o.id = $1::uuid
            """,
            order_id,
        )
        if o is None:
            return None, [], "0"
        lines = await conn.fetch(
            """
            SELECT l.id::text, s.name AS sn, l.quantity,
                   l.unit_price_rub::text,
                   (l.quantity * l.unit_price_rub)::text AS lt
            FROM order_service_lines l
            JOIN services s ON s.id = l.service_id
            WHERE l.order_id = $1::uuid
            ORDER BY l.created_at ASC
            """,
            order_id,
        )
        tr = await conn.fetchrow(
            """
            SELECT COALESCE(SUM(quantity * unit_price_rub), 0)::text AS t
            FROM order_service_lines
            WHERE order_id = $1::uuid
            """,
            order_id,
        )
    total = tr["t"] if tr else "0"
    return o, list(lines), total


async def update_order_status_problem(
    order_id: str, status: str, problem: str | None
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE repair_orders
            SET status = $1::repair_status,
                problem_description = $2,
                updated_at = NOW()
            WHERE id = $3::uuid
            """,
            status,
            problem,
            order_id,
        )


async def delete_order_line(order_id: str, line_id: str) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            DELETE FROM order_service_lines
            WHERE id = $1::uuid AND order_id = $2::uuid
            """,
            line_id,
            order_id,
        )


async def delete_order(order_id: str) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM repair_orders WHERE id = $1::uuid",
            order_id,
        )


async def insert_order_line(
    order_id: str, service_id: str, quantity: int, unit_price: Decimal
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO order_service_lines (
                order_id, service_id, quantity, unit_price_rub
            )
            VALUES ($1::uuid, $2::uuid, $3, $4)
            ON CONFLICT (order_id, service_id) DO UPDATE SET
                quantity = order_service_lines.quantity + EXCLUDED.quantity,
                unit_price_rub = EXCLUDED.unit_price_rub
            """,
            order_id,
            service_id,
            quantity,
            unit_price,
        )


async def fetch_devices_for_client(client_id: str) -> list[asyncpg.Record]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT id::text, manufacturer, model
            FROM devices
            WHERE client_id = $1::uuid
            ORDER BY created_at DESC
            LIMIT 200
            """,
            client_id,
        )
    return list(rows)


async def fetch_services_options() -> list[asyncpg.Record]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT id::text, name, price_rub::text
            FROM services ORDER BY name LIMIT 500
            """
        )
    return list(rows)


async def fetch_services_page(
    page: int, name_search: str
) -> tuple[list[asyncpg.Record], int]:
    offset = (page - 1) * PAGE_SIZE
    conditions = ["1=1"]
    args: list[Any] = []
    n = 1
    if name_search:
        conditions.append(f"name ILIKE ${n}")
        args.append(f"%{name_search}%")
        n += 1
    where_clause = " AND ".join(conditions)
    lim_idx = n
    off_idx = n + 1
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM services WHERE {where_clause}",
            *args,
        )
        rows = await conn.fetch(
            f"""
            SELECT id::text, name, price_rub::text
            FROM services
            WHERE {where_clause}
            ORDER BY name ASC
            LIMIT ${lim_idx} OFFSET ${off_idx}
            """,
            *args,
            PAGE_SIZE,
            offset,
        )
    return list(rows), int(total or 0)


async def insert_service(name: str, price_rub: Decimal) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO services (name, price_rub) VALUES ($1, $2)",
            name,
            price_rub,
        )


async def update_service(service_id: str, name: str, price_rub: Decimal) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE services
            SET name = $1, price_rub = $2, updated_at = NOW()
            WHERE id = $3::uuid
            """,
            name,
            price_rub,
            service_id,
        )


async def delete_service(service_id: str) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("DELETE FROM services WHERE id = $1::uuid", service_id)


async def get_service(service_id: str) -> asyncpg.Record | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        return await conn.fetchrow(
            """
            SELECT id::text, name, price_rub::text
            FROM services WHERE id = $1::uuid
            """,
            service_id,
        )


async def fetch_users_page(page: int) -> tuple[list[asyncpg.Record], int]:
    offset = (page - 1) * PAGE_SIZE
    pool = await get_pool()
    async with pool.acquire() as conn:
        total = await conn.fetchval("SELECT COUNT(*) FROM users")
        rows = await conn.fetch(
            """
            SELECT email, full_name, role::text, is_active
            FROM users
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
            """,
            PAGE_SIZE,
            offset,
        )
    return list(rows), int(total or 0)


async def insert_user(
    email: str, password_hash: str, full_name: str, role: str
) -> None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO users (email, password_hash, full_name, role)
            VALUES ($1, $2, $3, $4::user_role)
            """,
            email,
            password_hash,
            full_name,
            role,
        )
