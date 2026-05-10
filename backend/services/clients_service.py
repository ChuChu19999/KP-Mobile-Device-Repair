from typing import Optional
from uuid import UUID
import asyncpg
from core.database import get_pool
from core.exceptions import NotFoundError
from schemas.client import ClientCreate, ClientResponse, ClientUpdate


def _row_to_client(row: asyncpg.Record) -> ClientResponse:
    return ClientResponse(
        id=str(row["id"]),
        full_name=row["full_name"],
        phone=row["phone"],
        email=row["email"],
        note=row["note"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


async def create_client(data: ClientCreate) -> ClientResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO clients (full_name, phone, email, note)
            VALUES ($1, $2, $3, $4)
            RETURNING id, full_name, phone, email, note, created_at, updated_at
            """,
            data.full_name,
            data.phone,
            data.email,
            data.note,
        )
    return _row_to_client(row)


async def get_client(client_id: str) -> ClientResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT id, full_name, phone, email, note, created_at, updated_at
            FROM clients
            WHERE id = $1::uuid
            """,
            client_id,
        )
    if row is None:
        raise NotFoundError("Клиент не найден.")
    return _row_to_client(row)


async def update_client(client_id: str, data: ClientUpdate) -> ClientResponse:
    pool = get_pool()
    fields = data.model_dump(exclude_unset=True)
    if not fields:
        return await get_client(client_id)
    assignments = []
    args: list = []
    i = 1
    for key, val in fields.items():
        assignments.append(f"{key} = ${i}")
        args.append(val)
        i += 1
    args.append(client_id)
    sql = f"""
        UPDATE clients SET {", ".join(assignments)}, updated_at = NOW()
        WHERE id = ${i}::uuid
        RETURNING id, full_name, phone, email, note, created_at, updated_at
    """
    async with pool.acquire() as conn:
        row = await conn.fetchrow(sql, *args)
    if row is None:
        raise NotFoundError("Клиент не найден.")
    return _row_to_client(row)


async def delete_client(client_id: str) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM clients WHERE id = $1::uuid",
            client_id,
        )
    if result == "DELETE 0":
        raise NotFoundError("Клиент не найден.")


async def list_clients(
    page: int,
    page_size: int,
    sort_by: Optional[str],
    sort_order: Optional[str],
    search: Optional[str],
    phone_filter: Optional[str],
) -> tuple[list[ClientResponse], int]:
    allowed_sort = {"full_name", "phone", "created_at", "updated_at"}
    col = sort_by if sort_by in allowed_sort else "created_at"
    direction = "DESC" if sort_order == "desc" else "ASC"
    pool = get_pool()
    offset = (page - 1) * page_size
    conditions: list[str] = ["1=1"]
    args: list = []
    n = 1
    if search:
        conditions.append(
            f"(full_name ILIKE ${n} OR phone ILIKE ${n} OR COALESCE(email,'') ILIKE ${n})"
        )
        args.append(f"%{search}%")
        n += 1
    if phone_filter:
        conditions.append(f"phone ILIKE ${n}")
        args.append(f"%{phone_filter}%")
        n += 1
    where_clause = " AND ".join(conditions)
    limit_placeholder = n
    offset_placeholder = n + 1
    count_sql = f"SELECT COUNT(*) FROM clients WHERE {where_clause}"
    list_sql = f"""
        SELECT id, full_name, phone, email, note, created_at, updated_at
        FROM clients
        WHERE {where_clause}
        ORDER BY {col} {direction}
        LIMIT ${limit_placeholder} OFFSET ${offset_placeholder}
    """
    count_args = args.copy()
    list_args = args + [page_size, offset]
    async with pool.acquire() as conn:
        total = await conn.fetchval(count_sql, *count_args)
        rows = await conn.fetch(list_sql, *list_args)
    return [_row_to_client(r) for r in rows], int(total)


async def ensure_client_exists(client_id: str) -> UUID:
    pool = get_pool()
    async with pool.acquire() as conn:
        val = await conn.fetchval(
            "SELECT id FROM clients WHERE id = $1::uuid",
            client_id,
        )
    if val is None:
        raise NotFoundError("Клиент не найден.")
    return val
