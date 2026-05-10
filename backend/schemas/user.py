from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from schemas.email_lab import LabEmailStr
from schemas.enums import UserRole


class UserResponse(BaseModel):
    """Публичные данные пользователя для /me и списка (без пароля)."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: LabEmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_login_at: Optional[datetime] = None
