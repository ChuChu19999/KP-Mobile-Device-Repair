from datetime import datetime
from typing import Annotated, Optional
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from schemas.email_lab import normalize_lab_email


def _optional_email(v: object) -> object:
    if v is None:
        return None
    if isinstance(v, str) and not v.strip():
        return None
    if not isinstance(v, str):
        raise ValueError("Некорректный email.")
    return normalize_lab_email(v)


OptionalLabEmail = Annotated[Optional[str], BeforeValidator(_optional_email)]


class ClientCreate(BaseModel):
    """Создание клиента."""

    full_name: str = Field(min_length=1, max_length=500)
    phone: str = Field(min_length=5, max_length=50)
    email: OptionalLabEmail = None
    note: Optional[str] = None


class ClientUpdate(BaseModel):
    """Обновление данных клиента."""

    full_name: Optional[str] = Field(None, min_length=1, max_length=500)
    phone: Optional[str] = Field(None, min_length=5, max_length=50)
    email: OptionalLabEmail = None
    note: Optional[str] = None


class ClientResponse(BaseModel):
    """Клиент в списке и деталях."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    full_name: str
    phone: str
    email: Optional[str] = None
    note: Optional[str] = None
    created_at: datetime
    updated_at: datetime
