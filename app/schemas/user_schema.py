from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from enum import Enum


class RoleEnum(str, Enum):
    admin = "admin"
    support = "support"
    user = "user"


# ── Input model (POST body) ────────────────────────────────────────────────────
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    role: RoleEnum
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def name_min_length(cls, v: str) -> str:
        if len(v.strip()) < 3:
            raise ValueError("name must have at least 3 characters")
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


# ── Full internal model (includes id) ─────────────────────────────────────────
class UserInDB(UserCreate):
    id: int


# ── Response model (what the API returns) ─────────────────────────────────────
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: RoleEnum
    is_active: bool

    model_config = {"from_attributes": True}
