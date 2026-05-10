from typing import Optional
import asyncpg
from core.config import settings

_pool: Optional[asyncpg.Pool] = None


def normalize_postgres_dsn(url: str) -> str:
    """Приводит URL из настроек к формату asyncpg (без префикса драйвера SQLAlchemy)."""
    if "+asyncpg" in url:
        return url.replace("postgresql+asyncpg://", "postgresql://")
    return url


async def setup_connection(conn: asyncpg.Connection) -> None:
    """Устанавливает search_path для каждого соединения из пула."""
    schema = settings.DATABASE_SCHEMA
    if schema:
        await conn.execute(f'SET search_path TO "{schema}", public')


async def reset_connection(conn: asyncpg.Connection) -> None:
    """
    После возврата соединения в пул asyncpg вызывает Connection.reset() с RESET ALL —
    это сбрасывает search_path, заданный в init. Без повторной установки следующий
    запрос видит только public и не находит таблицы в целевой схеме.
    """
    await conn.reset()
    await setup_connection(conn)


async def init_db_pool() -> None:
    """Создаёт пул соединений asyncpg при старте приложения."""
    global _pool
    if _pool is None:
        connect_kwargs: dict = {
            "dsn": normalize_postgres_dsn(settings.DATABASE_URL),
            "min_size": 2,
            "max_size": 14,
            "init": setup_connection,
            "reset": reset_connection,
        }
        schema = settings.DATABASE_SCHEMA.strip()
        if schema:
            connect_kwargs["server_settings"] = {"search_path": f"{schema}, public"}
        _pool = await asyncpg.create_pool(**connect_kwargs)


async def close_db_pool() -> None:
    """Закрывает пул при остановке приложения."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


def get_pool() -> asyncpg.Pool:
    """Возвращает пул соединений."""
    if _pool is None:
        raise RuntimeError("Пул базы данных не инициализирован")
    return _pool
