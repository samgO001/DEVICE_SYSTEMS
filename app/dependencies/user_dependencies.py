"""Dependencias reutilizables con Depends() para el recurso users."""

from typing import Annotated, Any

from fastapi import Depends, Header, HTTPException, Path, status

from app.dependencies.database_dependency import DbSession
from app.models.user_model import User
from app.schemas.user_schema import ALLOWED_ROLES, RoleEnum
from app.services import user_service


def get_api_config() -> dict[str, Any]:
    return {
        "app_name": "device_systems",
        "api_version": "3.0.0",
        "resources": ["auth", "users", "devices", "loans"],
        "database": "sqlite",
    }


def verify_api_key(x_api_key: Annotated[str | None, Header()] = None) -> str:
    if x_api_key is None:
        return "anonymous"
    if x_api_key != "device-systems-key":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clave de API inválida",
        )
    return x_api_key


def get_user_or_404(
    user_id: Annotated[int, Path(ge=1, description="ID del usuario")],
    db: DbSession,
) -> User:
    user = user_service.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )
    return user


def validate_role(role: str) -> str:
    role_value = role.value if isinstance(role, RoleEnum) else role
    if role_value not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Rol no permitido: '{role_value}'. Valores válidos: {sorted(ALLOWED_ROLES)}",
        )
    return role_value


ApiConfigDep = Annotated[dict[str, Any], Depends(get_api_config)]
UserDep = Annotated[User, Depends(get_user_or_404)]
ApiKeyDep = Annotated[str, Depends(verify_api_key)]
