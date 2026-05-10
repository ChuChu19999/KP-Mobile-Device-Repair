from decimal import Decimal
from typing import Optional
import asyncpg
from core.database import get_pool
from core.exceptions import NotFoundError
from schemas.service_catalog import ServiceCreate, ServiceResponse, ServiceUpdate


def _row_to_service(row: asyncpg.Record) -> ServiceResponse:
    return ServiceResponse(
        id=str(row["id"]),
        name=row["name"],
        price_rub=row["price_rub"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


async def create_service(data: ServiceCreate) -> ServiceResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO services (name, price_rub)
            VALUES ($1, $2)
            RETURNING id, name, price_rub, created_at, updated_at
            """,
            data.name,
            data.price_rub,
        )
    return _row_to_service(row)


async def get_service(service_id: str) -> ServiceResponse:
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT id, name, price_rub, created_at, updated_at
            FROM services
            WHERE id = $1::uuid
            """,
            service_id,
        )
    if row is None:
        raise NotFoundError("Услуга не найдена.")
    return _row_to_service(row)


async def update_service(service_id: str, data: ServiceUpdate) -> ServiceResponse:
    pool = get_pool()
    fields = data.model_dump(exclude_unset=True)
    if not fields:
        return await get_service(service_id)
    assignments = []
    args: list = []
    i = 1
    for key, val in fields.items():
        assignments.append(f"{key} = ${i}")
        args.append(val)
        i += 1
    args.append(service_id)
    sql = f"""
        UPDATE services SET {", ".join(assignments)}, updated_at = NOW()
        WHERE id = ${i}::uuid
        RETURNING id, name, price_rub, created_at, updated_at
    """
    async with pool.acquire() as conn:
        row = await conn.fetchrow(sql, *args)
    if row is None:
        raise NotFoundError("Услуга не найдена.")
    return _row_to_service(row)


async def delete_service(service_id: str) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM services WHERE id = $1::uuid",
            service_id,
        )
    if result == "DELETE 0":
        raise NotFoundError("Услуга не найдена.")


async def list_services(
    page: int,
    page_size: int,
    sort_by: Optional[str],
    sort_order: Optional[str],
    name_search: Optional[str],
) -> tuple[list[ServiceResponse], int]:
    allowed_sort = {"name", "price_rub", "created_at"}
    col = sort_by if sort_by in allowed_sort else "name"
    direction = "DESC" if sort_order == "desc" else "ASC"
    pool = get_pool()
    offset = (page - 1) * page_size
    conditions: list[str] = ["1=1"]
    args: list = []
    n = 1
    if name_search:
        conditions.append(f"name ILIKE ${n}")
        args.append(f"%{name_search}%")
        n += 1
    where_clause = " AND ".join(conditions)
    limit_placeholder = n
    offset_placeholder = n + 1
    count_sql = f"SELECT COUNT(*) FROM services WHERE {where_clause}"
    list_sql = f"""
        SELECT id, name, price_rub, created_at, updated_at
        FROM services
        WHERE {where_clause}
        ORDER BY {col} {direction}
        LIMIT ${limit_placeholder} OFFSET ${offset_placeholder}
    """
    count_args = args.copy()
    list_args = args + [page_size, offset]
    async with pool.acquire() as conn:
        total = await conn.fetchval(count_sql, *count_args)
        rows = await conn.fetch(list_sql, *list_args)
    return [_row_to_service(r) for r in rows], int(total)


async def get_service_price(service_id: str) -> Decimal:
    pool = get_pool()
    async with pool.acquire() as conn:
        price = await conn.fetchval(
            "SELECT price_rub FROM services WHERE id = $1::uuid",
            service_id,
        )
    if price is None:
        raise NotFoundError("Услуга не найдена.")
    return price
