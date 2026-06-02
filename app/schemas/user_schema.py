from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator


class RoleEnum(str, Enum):
    admin = "admin"
    support = "support"
    user = "user"


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    role: RoleEnum
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def name_min_length(cls, v: str) -> str:
        if len(v.strip()) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Ana Torres",
                "email": "ana.torres@devicesystems.com",
                "role": "admin",
                "is_active": True,
            }
        }
    }


class UserUpdate(BaseModel):
    """Actualización completa (PUT): todos los campos son obligatorios."""

    name: str
    email: EmailStr
    role: RoleEnum
    is_active: bool

    @field_validator("name")
    @classmethod
    def name_min_length(cls, v: str) -> str:
        if len(v.strip()) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Ana Torres Actualizada",
                "email": "ana.torres@devicesystems.com",
                "role": "support",
                "is_active": False,
            }
        }
    }


class UserPatch(BaseModel):
    """Actualización parcial (PATCH): todos los campos son opcionales."""

    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[RoleEnum] = None
    is_active: Optional[bool] = None

    @field_validator("name")
    @classmethod
    def name_min_length(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v.strip()) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")
        return v.strip() if v is not None else v

    model_config = {
        "json_schema_extra": {
            "example": {
                "role": "support",
            }
        }
    }


class UserInDB(UserCreate):
    id: int


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: RoleEnum
    is_active: bool

    model_config = {"from_attributes": True}
