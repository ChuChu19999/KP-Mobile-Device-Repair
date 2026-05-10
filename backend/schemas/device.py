from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class DeviceCreate(BaseModel):
    """Регистрация устройства у клиента."""

    client_id: str = Field(min_length=36, max_length=36)
    manufacturer: str = Field(min_length=1, max_length=255)
    model: str = Field(min_length=1, max_length=255)
    imei_or_serial: str = Field(min_length=1, max_length=100)
    intake_condition: str = Field(min_length=1, max_length=4000)


class DeviceUpdate(BaseModel):
    """Изменение карточки устройства."""

    manufacturer: Optional[str] = Field(None, min_length=1, max_length=255)
    model: Optional[str] = Field(None, min_length=1, max_length=255)
    imei_or_serial: Optional[str] = Field(None, min_length=1, max_length=100)
    intake_condition: Optional[str] = Field(None, min_length=1, max_length=4000)


class DeviceResponse(BaseModel):
    """Устройство."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    client_id: str
    manufacturer: str
    model: str
    imei_or_serial: str
    intake_condition: str
    created_at: datetime
    updated_at: datetime
