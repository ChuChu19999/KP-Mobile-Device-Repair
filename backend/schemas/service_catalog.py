from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ServiceCreate(BaseModel):
    """Позиция прайса: название и цена в рублях."""

    name: str = Field(min_length=1, max_length=500)
    price_rub: Decimal = Field(ge=0)


class ServiceUpdate(BaseModel):
    """Обновление услуги."""

    name: Optional[str] = Field(None, min_length=1, max_length=500)
    price_rub: Optional[Decimal] = Field(None, ge=0)


class ServiceResponse(BaseModel):
    """Услуга справочника."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    price_rub: Decimal
    created_at: datetime
    updated_at: datetime
