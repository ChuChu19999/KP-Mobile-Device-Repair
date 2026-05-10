from pydantic import BaseModel, Field
from schemas.email_lab import LabEmailStr
from schemas.enums import UserRole


class LoginRequest(BaseModel):
    """Запрос входа по email и паролю."""

    email: LabEmailStr
    password: str = Field(min_length=1, max_length=256)


class RegisterRequest(BaseModel):
    """Регистрация нового пользователя с ролью приёмщика."""

    email: LabEmailStr
    password: str = Field(min_length=8, max_length=256)
    full_name: str = Field(min_length=1, max_length=500)


class TokenResponse(BaseModel):
    """Ответ с JWT для авторизации в заголовке Authorization."""

    access_token: str
    token_type: str = "bearer"


class TokenUser(BaseModel):
    """Данные пользователя из токена и для ответа /me."""

    id: str
    email: LabEmailStr
    full_name: str
    role: UserRole


class AdminUserCreate(BaseModel):
    """Создание пользователя администратором с явной ролью."""

    email: LabEmailStr
    password: str = Field(min_length=8, max_length=256)
    full_name: str = Field(min_length=1, max_length=500)
    role: UserRole
