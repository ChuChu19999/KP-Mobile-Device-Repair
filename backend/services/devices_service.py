from typing import Optional
import asyncpg
from core.database import get_pool
from core.exceptions import NotFoundError
from schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate


def _row_to_device(row: asyncpg.Record) -> DeviceResponse:
    return DeviceResponse(
        id=str(row["id"]),
        client_id=str(row["client_id"]),
        manufacturer=row["manufacturer"],
        model=row["model"],
        imei_or_serial=row["imei_or_serial"],
        intake_condition=row["intake_condition"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


async def create_device(data: DeviceCreate) -> DeviceResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        exists = await conn.fetchval(
            "SELECT 1 FROM clients WHERE id = $1::uuid",
            data.client_id,
        )
        if exists is None:
            raise NotFoundError("Клиент не найден.")
        row = await conn.fetchrow(
            """
            INSERT INTO devices (
                client_id, manufacturer, model, imei_or_serial, intake_condition
            )
            VALUES ($1::uuid, $2, $3, $4, $5)
            RETURNING id, client_id, manufacturer, model, imei_or_serial,
                      intake_condition, created_at, updated_at
            """,
            data.client_id,
            data.manufacturer,
            data.model,
            data.imei_or_serial,
            data.intake_condition,
        )
    return _row_to_device(row)


async def get_device(device_id: str) -> DeviceResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT id, client_id, manufacturer, model, imei_or_serial,
                   intake_condition, created_at, updated_at
            FROM devices
            WHERE id = $1::uuid
            """,
            device_id,
        )
    if row is None:
        raise NotFoundError("Устройство не найдено.")
    return _row_to_device(row)


async def update_device(device_id: str, data: DeviceUpdate) -> DeviceResponse:
    pool = get_pool()
    fields = data.model_dump(exclude_unset=True)
    if not fields:
        return await get_device(device_id)
    assignments = []
    args: list = []
    i = 1
    for key, val in fields.items():
        assignments.append(f"{key} = ${i}")
        args.append(val)
        i += 1
    args.append(device_id)
    sql = f"""
        UPDATE devices SET {", ".join(assignments)}, updated_at = NOW()
        WHERE id = ${i}::uuid
        RETURNING id, client_id, manufacturer, model, imei_or_serial,
                  intake_condition, created_at, updated_at
    """
    async with pool.acquire() as conn:
        row = await conn.fetchrow(sql, *args)
    if row is None:
        raise NotFoundError("Устройство не найдено.")
    return _row_to_device(row)


async def delete_device(device_id: str) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM devices WHERE id = $1::uuid",
            device_id,
        )
    if result == "DELETE 0":
        raise NotFoundError("Устройство не найдено.")


async def list_devices(
    page: int,
    page_size: int,
    sort_by: Optional[str],
    sort_order: Optional[str],
    client_id: Optional[str],
    model_search: Optional[str],
) -> tuple[list[DeviceResponse], int]:
    allowed_sort = {"manufacturer", "model", "created_at", "updated_at"}
    col = sort_by if sort_by in allowed_sort else "created_at"
    direction = "DESC" if sort_order == "desc" else "ASC"
    pool = get_pool()
    offset = (page - 1) * page_size
    conditions: list[str] = ["1=1"]
    args: list = []
    n = 1
    if client_id:
        conditions.append(f"client_id = ${n}::uuid")
        args.append(client_id)
        n += 1
    if model_search:
        conditions.append(f"model ILIKE ${n}")
        args.append(f"%{model_search}%")
        n += 1
    where_clause = " AND ".join(conditions)
    limit_placeholder = n
    offset_placeholder = n + 1
    count_sql = f"SELECT COUNT(*) FROM devices WHERE {where_clause}"
    list_sql = f"""
        SELECT id, client_id, manufacturer, model, imei_or_serial,
               intake_condition, created_at, updated_at
        FROM devices
        WHERE {where_clause}
        ORDER BY {col} {direction}
        LIMIT ${limit_placeholder} OFFSET ${offset_placeholder}
    """
    count_args = args.copy()
    list_args = args + [page_size, offset]
    async with pool.acquire() as conn:
        total = await conn.fetchval(count_sql, *count_args)
        rows = await conn.fetch(list_sql, *list_args)
    return [_row_to_device(r) for r in rows], int(total)


async def ensure_device_for_client(device_id: str, client_id: str) -> None:
    pool = get_pool()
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
        raise NotFoundError("Устройство не найдено или не принадлежит клиенту.")
