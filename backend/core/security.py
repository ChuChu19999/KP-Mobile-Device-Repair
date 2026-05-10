from typing import Annotated, Optional
import jwt
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from core.config import settings
from schemas.auth import TokenUser
from schemas.enums import UserRole

security_bearer = HTTPBearer(auto_error=False)


async def get_current_token_user(
    credentials: Annotated[
        Optional[HTTPAuthorizationCredentials],
        Security(security_bearer),
    ],
) -> TokenUser:
    """Извлекает и проверяет JWT, возвращает роль и идентификатор пользователя."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется авторизация.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return TokenUser(
            id=payload["sub"],
            email=payload["email"],
            full_name=payload["full_name"],
            role=UserRole(payload["role"]),
        )
    except (InvalidTokenError, KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный или просроченный токен.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def require_roles(*roles: UserRole):
    """Зависимость FastAPI: доступ только для указанных ролей."""

    async def _checker(user: TokenUser = Depends(get_current_token_user)) -> TokenUser:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для выполнения операции.",
            )
        return user

    return _checker
