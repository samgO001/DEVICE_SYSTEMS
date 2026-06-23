from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, field_validator


class DeviceTypeEnum(str, Enum):
    laptop = "laptop"
    tablet = "tablet"
    proyector = "proyector"
    camara = "cámara"
    router = "router"
    monitor = "monitor"


ALLOWED_DEVICE_TYPES = frozenset(
    {"laptop", "tablet", "proyector", "cámara", "router", "monitor"}
)


class DeviceCreate(BaseModel):
    name: str
    serial_number: str
    device_type: DeviceTypeEnum
    brand: Optional[str] = None
    is_available: bool = True

    @field_validator("name", "serial_number")
    @classmethod
    def strip_required(cls, v: str) -> str:
        value = v.strip()
        if not value:
            raise ValueError("El campo no puede estar vacío")
        return value

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Laptop Lenovo ThinkPad",
                "serial_number": "LEN-2024-001",
                "device_type": "laptop",
                "brand": "Lenovo",
                "is_available": True,
            }
        }
    }


class DeviceUpdate(BaseModel):
    name: str
    serial_number: str
    device_type: DeviceTypeEnum
    brand: Optional[str] = None
    is_available: bool

    @field_validator("name", "serial_number")
    @classmethod
    def strip_required(cls, v: str) -> str:
        value = v.strip()
        if not value:
            raise ValueError("El campo no puede estar vacío")
        return value


class DevicePatch(BaseModel):
    name: Optional[str] = None
    serial_number: Optional[str] = None
    device_type: Optional[DeviceTypeEnum] = None
    brand: Optional[str] = None
    is_available: Optional[bool] = None

    @field_validator("name", "serial_number")
    @classmethod
    def strip_optional(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            value = v.strip()
            if not value:
                raise ValueError("El campo no puede estar vacío")
            return value
        return v


class DeviceResponse(BaseModel):
    id: int
    name: str
    serial_number: str
    device_type: str
    brand: Optional[str] = None
    is_available: bool
    created_at: datetime

    model_config = {"from_attributes": True}
