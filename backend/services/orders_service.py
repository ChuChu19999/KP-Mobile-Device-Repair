from datetime import date
from decimal import Decimal
from typing import Optional
import asyncpg
from core.database import get_pool
from core.exceptions import ConflictError, NotFoundError
from schemas.enums import RepairStatus
from schemas.repair_order import (
    OrderLineCreate,
    OrderLineResponse,
    RepairOrderCreate,
    RepairOrderDetailResponse,
    RepairOrderResponse,
    RepairOrderUpdate,
)


def _row_list(row: asyncpg.Record) -> RepairOrderResponse:
    return RepairOrderResponse(
        id=str(row["id"]),
        client_id=str(row["client_id"]),
        device_id=str(row["device_id"]),
        intake_date=row["intake_date"],
        status=RepairStatus(row["status"]),
        problem_description=row["problem_description"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        client_name=row["client_name"],
        client_phone=row["client_phone"],
        device_model=row["device_model"],
    )


async def _validate_order_device_client(
    conn: asyncpg.Connection, client_id: str, device_id: str
) -> None:
    ok = await conn.fetchval(
        """
        SELECT 1 FROM devices
        WHERE id = $1::uuid AND client_id = $2::uuid
        """,
        device_id,
        client_id,
    )
    if ok is None:
        raise NotFoundError(
            "Устройство не найдено или не принадлежит указанному клиенту."
        )


async def create_order(data: RepairOrderCreate) -> RepairOrderResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        cc = await conn.fetchval(
            "SELECT 1 FROM clients WHERE id = $1::uuid",
            data.client_id,
        )
        if cc is None:
            raise NotFoundError("Клиент не найден.")
        await _validate_order_device_client(conn, data.client_id, data.device_id)
        row = await conn.fetchrow(
            """
            INSERT INTO repair_orders (
                client_id, device_id, intake_date, status, problem_description
            )
            VALUES (
                $1::uuid, $2::uuid, $3::date, 'accepted', $4
            )
            RETURNING
                id, client_id, device_id, intake_date, status::text, problem_description,
                created_at, updated_at
            """,
            data.client_id,
            data.device_id,
            data.intake_date,
            data.problem_description,
        )
    full = await get_order(str(row["id"]))
    return full


async def get_order(order_id: str) -> RepairOrderResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT
                o.id, o.client_id, o.device_id, o.intake_date, o.status::text,
                o.problem_description, o.created_at, o.updated_at,
                c.full_name AS client_name,
                c.phone AS client_phone,
                d.model AS device_model
            FROM repair_orders o
            JOIN clients c ON c.id = o.client_id
            JOIN devices d ON d.id = o.device_id
            WHERE o.id = $1::uuid
            """,
            order_id,
        )
    if row is None:
        raise NotFoundError("Заявка не найдена.")
    return _row_list(row)


async def get_order_detail(order_id: str) -> RepairOrderDetailResponse:
    base = await get_order(order_id)
    pool = get_pool()
    async with pool.acquire() as conn:
        lines = await conn.fetch(
            """
            SELECT
                l.id, l.order_id, l.service_id, s.name AS service_name,
                l.quantity, l.unit_price_rub,
                (l.quantity * l.unit_price_rub) AS line_total_rub,
                l.created_at
            FROM order_service_lines l
            JOIN services s ON s.id = l.service_id
            WHERE l.order_id = $1::uuid
            ORDER BY l.created_at ASC
            """,
            order_id,
        )
        total_row = await conn.fetchrow(
            """
            SELECT COALESCE(SUM(quantity * unit_price_rub), 0) AS total
            FROM order_service_lines
            WHERE order_id = $1::uuid
            """,
            order_id,
        )
    total = Decimal(str(total_row["total"])) if total_row else Decimal("0")
    line_models = [
        OrderLineResponse(
            id=str(r["id"]),
            order_id=str(r["order_id"]),
            service_id=str(r["service_id"]),
            service_name=r["service_name"],
            quantity=r["quantity"],
            unit_price_rub=r["unit_price_rub"],
            line_total_rub=r["line_total_rub"],
            created_at=r["created_at"],
        )
        for r in lines
    ]
    return RepairOrderDetailResponse(
        **base.model_dump(),
        lines=line_models,
        total_rub=total,
    )


async def update_order(order_id: str, data: RepairOrderUpdate) -> RepairOrderResponse:
    pool = get_pool()
    fields = data.model_dump(exclude_unset=True)
    if "status" in fields and fields["status"] is not None:
        status_val = fields["status"]
        fields["status"] = (
            status_val.value if isinstance(status_val, RepairStatus) else status_val
        )
    if not fields:
        return await get_order(order_id)
    assignments = []
    args: list = []
    i = 1
    for key, val in fields.items():
        if key == "status":
            assignments.append(f"status = ${i}::repair_status")
        else:
            assignments.append(f"{key} = ${i}")
        args.append(val)
        i += 1
    args.append(order_id)
    sql = f"""
        UPDATE repair_orders SET {", ".join(assignments)}, updated_at = NOW()
        WHERE id = ${i}::uuid
        RETURNING id
    """
    async with pool.acquire() as conn:
        row = await conn.fetchrow(sql, *args)
    if row is None:
        raise NotFoundError("Заявка не найдена.")
    return await get_order(order_id)


async def delete_order(order_id: str) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM repair_orders WHERE id = $1::uuid",
            order_id,
        )
    if result == "DELETE 0":
        raise NotFoundError("Заявка не найдена.")


async def list_orders(
    page: int,
    page_size: int,
    sort_by: Optional[str],
    sort_order: Optional[str],
    status: Optional[RepairStatus],
    date_from: Optional[date],
    date_to: Optional[date],
    client_search: Optional[str],
    device_model: Optional[str],
) -> tuple[list[RepairOrderResponse], int]:
    allowed_sort = {
        "intake_date",
        "status",
        "created_at",
        "updated_at",
        "client_name",
        "device_model",
    }
    col = sort_by if sort_by in allowed_sort else "intake_date"
    direction = "DESC" if sort_order == "desc" else "ASC"
    pool = get_pool()
    offset = (page - 1) * page_size
    conditions: list[str] = ["1=1"]
    args: list = []
    n = 1
    if status:
        conditions.append(f"o.status = ${n}::repair_status")
        args.append(status.value)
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
    order_expr = col
    if col == "client_name":
        order_expr = "c.full_name"
    elif col == "device_model":
        order_expr = "d.model"
    elif col in ("intake_date", "status", "created_at", "updated_at"):
        order_expr = f"o.{col}"
    limit_placeholder = n
    offset_placeholder = n + 1
    count_sql = f"""
        SELECT COUNT(*) FROM repair_orders o
        JOIN clients c ON c.id = o.client_id
        JOIN devices d ON d.id = o.device_id
        WHERE {where_clause}
    """
    list_sql = f"""
        SELECT
            o.id, o.client_id, o.device_id, o.intake_date, o.status::text,
            o.problem_description, o.created_at, o.updated_at,
            c.full_name AS client_name,
            c.phone AS client_phone,
            d.model AS device_model
        FROM repair_orders o
        JOIN clients c ON c.id = o.client_id
        JOIN devices d ON d.id = o.device_id
        WHERE {where_clause}
        ORDER BY {order_expr} {direction}
        LIMIT ${limit_placeholder} OFFSET ${offset_placeholder}
    """
    count_args = args.copy()
    list_args = args + [page_size, offset]
    async with pool.acquire() as conn:
        total = await conn.fetchval(count_sql, *count_args)
        rows = await conn.fetch(list_sql, *list_args)
    return [_row_list(r) for r in rows], int(total)


async def add_order_line(
    order_id: str, data: OrderLineCreate
) -> RepairOrderDetailResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        exists = await conn.fetchval(
            "SELECT 1 FROM repair_orders WHERE id = $1::uuid",
            order_id,
        )
        if exists is None:
            raise NotFoundError("Заявка не найдена.")
        svc = await conn.fetchrow(
            "SELECT id, price_rub FROM services WHERE id = $1::uuid",
            data.service_id,
        )
        if svc is None:
            raise NotFoundError("Услуга не найдена.")
        unit_price = data.unit_price_rub
        try:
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
                data.service_id,
                data.quantity,
                unit_price,
            )
        except asyncpg.ForeignKeyViolationError as exc:
            raise ConflictError("Не удалось добавить строку заказа.") from exc
    return await get_order_detail(order_id)


async def delete_order_line(order_id: str, line_id: str) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        result = await conn.execute(
            """
            DELETE FROM order_service_lines
            WHERE id = $1::uuid AND order_id = $2::uuid
            """,
            line_id,
            order_id,
        )
    if result == "DELETE 0":
        raise NotFoundError("Строка заказа не найдена.")
