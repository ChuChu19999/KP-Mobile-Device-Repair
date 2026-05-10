from typing import Optional
import asyncpg
from repair_desktop.config import settings


def normalize_dsn(url: str) -> str:
    if "+asyncpg" in url:
        return url.replace("postgresql+asyncpg://", "postgresql://")
    return url


_pool: Optional[asyncpg.Pool] = None


async def setup_conn(conn: asyncpg.Connection) -> None:
    schema = settings.POSTGRES_DB_SCHEMA.strip()
    if schema:
        await conn.execute(f'SET search_path TO "{schema}", public')


async def reset_conn(conn: asyncpg.Connection) -> None:
    await conn.reset()
    await setup_conn(conn)


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        kwargs: dict = {
            "dsn": normalize_dsn(settings.DATABASE_URL),
            "min_size": 1,
            "max_size": 6,
            "init": setup_conn,
            "reset": reset_conn,
        }
        schema = settings.POSTGRES_DB_SCHEMA.strip()
        if schema:
            kwargs["server_settings"] = {"search_path": f"{schema}, public"}
        _pool = await asyncpg.create_pool(**kwargs)
    return _pool


async def close_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
