from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr


class LoanStatusEnum(str, Enum):
    active = "active"
    returned = "returned"
    overdue = "overdue"


ALLOWED_LOAN_STATUSES = frozenset({"active", "returned", "overdue"})


class LoanCreate(BaseModel):
    user_id: int
    device_id: int

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "device_id": 1,
            }
        }
    }


class LoanUpdate(BaseModel):
    status: LoanStatusEnum
    return_date: Optional[datetime] = None


class LoanResponse(BaseModel):
    id: int
    user_id: int
    device_id: int
    loan_date: datetime
    return_date: Optional[datetime] = None
    status: str

    model_config = {"from_attributes": True}


class LoanUserBrief(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = {"from_attributes": True}


class LoanDeviceBrief(BaseModel):
    id: int
    name: str
    serial_number: str
    device_type: str

    model_config = {"from_attributes": True}


class LoanDetailResponse(BaseModel):
    loan_id: int
    status: str
    loan_date: datetime
    return_date: Optional[datetime] = None
    user: LoanUserBrief
    device: LoanDeviceBrief

    model_config = {
        "json_schema_extra": {
            "example": {
                "loan_id": 1,
                "status": "active",
                "loan_date": "2026-06-23T10:00:00",
                "return_date": None,
                "user": {
                    "id": 1,
                    "name": "Ana Pérez",
                    "email": "ana@sena.edu.co",
                },
                "device": {
                    "id": 3,
                    "name": "Laptop Lenovo ThinkPad",
                    "serial_number": "LEN-2024-001",
                    "device_type": "laptop",
                },
            }
        }
    }
