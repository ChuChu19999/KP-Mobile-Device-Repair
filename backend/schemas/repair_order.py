from __future__ import annotations
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from schemas.enums import RepairStatus


class RepairOrderCreate(BaseModel):
    """Новая заявка на ремонт."""

    client_id: str = Field(min_length=36, max_length=36)
    device_id: str = Field(min_length=36, max_length=36)
    intake_date: date
    problem_description: Optional[str] = Field(None, max_length=8000)


class RepairOrderUpdate(BaseModel):
    """Изменение заявки (статус и описание)."""

    status: Optional[RepairStatus] = None
    problem_description: Optional[str] = Field(None, max_length=8000)


class RepairOrderResponse(BaseModel):
    """Заявка в списке с ключевыми связями."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    client_id: str
    device_id: str
    intake_date: date
    status: RepairStatus
    problem_description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    client_name: Optional[str] = None
    client_phone: Optional[str] = None
    device_model: Optional[str] = None


class OrderLineCreate(BaseModel):
    """Добавление выполненной работы к заявке."""

    service_id: str = Field(min_length=36, max_length=36)
    quantity: int = Field(ge=1, le=999)
    unit_price_rub: Decimal = Field(ge=0)


class OrderLineResponse(BaseModel):
    """Строка заказа: услуга и сумма."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    order_id: str
    service_id: str
    service_name: str
    quantity: int
    unit_price_rub: Decimal
    line_total_rub: Decimal
    created_at: datetime


class RepairOrderDetailResponse(RepairOrderResponse):
    """Заявка с позициями работ."""

    lines: list["OrderLineResponse"] = Field(default_factory=list)
    total_rub: Decimal = Decimal("0")
