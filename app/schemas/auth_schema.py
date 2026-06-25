from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.schemas.user_schema import RoleEnum
from app.schemas.validators import validate_password_strength


class UserRegister(BaseModel):
    name: str = Field(..., description="Nombre completo del usuario")
    email: EmailStr = Field(..., description="Correo electrónico único")
    password: str = Field(..., description="Contraseña de acceso")
    role: RoleEnum = Field(default=RoleEnum.user, description="Rol asignado al usuario")

    @field_validator("name")
    @classmethod
    def name_min_length(cls, v: str) -> str:
        if len(v.strip()) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")
        return v.strip()

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        return validate_password_strength(v)


class UserLogin(BaseModel):
    email: EmailStr = Field(..., description="Correo electrónico del usuario")
    password: str = Field(..., description="Contraseña")


class Token(BaseModel):
    access_token: str = Field(..., description="JWT firmado con HS256")
    token_type: str = Field(default="bearer", description="Tipo de token OAuth2")

    model_config = ConfigDict(from_attributes=True)


class TokenData(BaseModel):
    email: str | None = None
    role: str | None = None

    model_config = ConfigDict(from_attributes=True)
