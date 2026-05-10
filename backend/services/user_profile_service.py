from schemas.enums import UserRole
from schemas.user import UserResponse
from services.auth_service import get_user_row_by_id


async def build_user_response(user_id: str) -> UserResponse:
    """Загрузка пользователя из БД для ответа API."""
    row = await get_user_row_by_id(user_id)
    if row is None:
        from core.exceptions import NotFoundError

        raise NotFoundError("Пользователь не найден.")
    return UserResponse(
        id=str(row["id"]),
        email=row["email"],
        full_name=row["full_name"],
        role=UserRole(row["role"]),
        is_active=row["is_active"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )
