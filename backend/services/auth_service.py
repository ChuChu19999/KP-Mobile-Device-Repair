import asyncio
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID
import asyncpg
import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError
from core.config import settings
from core.database import get_pool
from core.exceptions import ConflictError, NotFoundError, ValidationError
from schemas.auth import AdminUserCreate, LoginRequest, RegisterRequest, TokenUser
from schemas.enums import UserRole


def hash_password(plain: str) -> str:
    """Хеширование пароля для хранения в PostgreSQL."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain.encode("utf-8"), salt)
    return hashed.decode("utf-8")


async def verify_password(plain: str, password_hash: str) -> bool:
    """Проверка пароля без блокировки event loop."""

    def _check() -> bool:
        return bcrypt.checkpw(
            plain.encode("utf-8"),
            password_hash.encode("utf-8"),
        )

    return await asyncio.to_thread(_check)


def create_access_token(
    user_id: UUID, email: str, role: UserRole, full_name: str
) -> str:
    """Выпуск JWT для клиента."""
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role.value,
        "full_name": full_name,
        "exp": expire,
    }
    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_token(token: str) -> dict:
    """Декодирование JWT без проверки БД."""
    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except InvalidTokenError as exc:
        raise ValidationError("Недействительный или просроченный токен.") from exc


async def register_user(data: RegisterRequest) -> TokenUser:
    """Регистрация: новые пользователи получают роль приёмщика."""
    pool = get_pool()
    pw_hash = hash_password(data.password)
    async with pool.acquire() as conn:
        try:
            row = await conn.fetchrow(
                """
                INSERT INTO users (email, password_hash, full_name, role)
                VALUES ($1, $2, $3, 'reception')
                RETURNING id, email, full_name, role::text
                """,
                data.email,
                pw_hash,
                data.full_name,
            )
        except asyncpg.UniqueViolationError as exc:
            raise ConflictError(
                "Пользователь с таким email уже зарегистрирован."
            ) from exc
    return TokenUser(
        id=str(row["id"]),
        email=row["email"],
        full_name=row["full_name"],
        role=UserRole(row["role"]),
    )


async def login_user(data: LoginRequest) -> tuple[str, TokenUser]:
    """Вход: проверка пароля и выпуск токена."""
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT id, email, password_hash, full_name, role::text, is_active
            FROM users
            WHERE email = $1
            """,
            data.email,
        )
    if row is None:
        raise ValidationError("Неверный email или пароль.")
    if not row["is_active"]:
        raise ValidationError("Учётная запись отключена.")
    if not await verify_password(data.password, row["password_hash"]):
        raise ValidationError("Неверный email или пароль.")
    role = UserRole(row["role"])
    user = TokenUser(
        id=str(row["id"]),
        email=row["email"],
        full_name=row["full_name"],
        role=role,
    )
    token = create_access_token(row["id"], row["email"], role, row["full_name"])
    return token, user


async def create_user_by_admin(data: AdminUserCreate) -> TokenUser:
    """Создание пользователя администратором с любой ролью."""
    pool = get_pool()
    pw_hash = hash_password(data.password)
    async with pool.acquire() as conn:
        try:
            row = await conn.fetchrow(
                """
                INSERT INTO users (email, password_hash, full_name, role)
                VALUES ($1, $2, $3, $4::user_role)
                RETURNING id, email, full_name, role::text
                """,
                data.email,
                pw_hash,
                data.full_name,
                data.role.value,
            )
        except asyncpg.UniqueViolationError as exc:
            raise ConflictError("Пользователь с таким email уже существует.") from exc
    return TokenUser(
        id=str(row["id"]),
        email=row["email"],
        full_name=row["full_name"],
        role=UserRole(row["role"]),
    )


async def get_user_row_by_id(user_id: str) -> Optional[asyncpg.Record]:
    """Загрузка строки пользователя по id."""
    pool = get_pool()
    async with pool.acquire() as conn:
        return await conn.fetchrow(
            """
            SELECT id, email, full_name, role::text, is_active, created_at, updated_at
            FROM users
            WHERE id = $1::uuid
            """,
            user_id,
        )


async def list_users(
    page: int,
    page_size: int,
    sort_by: Optional[str],
    sort_order: Optional[str],
) -> tuple[list[asyncpg.Record], int]:
    """Список пользователей для администрирования."""
    allowed_sort = {"email", "full_name", "role", "created_at"}
    col = sort_by if sort_by in allowed_sort else "created_at"
    direction = "DESC" if sort_order == "desc" else "ASC"
    pool = get_pool()
    offset = (page - 1) * page_size
    async with pool.acquire() as conn:
        total = await conn.fetchval("SELECT COUNT(*) FROM users")
        rows = await conn.fetch(
            f"""
            SELECT id, email, full_name, role::text, is_active, created_at, updated_at
            FROM users
            ORDER BY {col} {direction}
            LIMIT $1 OFFSET $2
            """,
            page_size,
            offset,
        )
    return list(rows), int(total)
