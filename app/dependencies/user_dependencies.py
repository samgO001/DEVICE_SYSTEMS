"""Dependencias reutilizables con Depends() para el recurso users."""

from typing import Annotated, Any

from fastapi import Depends, Header, HTTPException, Path, status

from app.data import users_db
from app.schemas.user_schema import RoleEnum, UserInDB


def get_api_config() -> dict[str, Any]:
    """Configuración general de la API (metadatos reutilizables)."""
    return {
        "app_name": "device_systems",
        "api_version": "2.0.0",
        "resource": "users",
    }


def verify_api_key(x_api_key: Annotated[str | None, Header()] = None) -> str:
    """Simula autenticación básica mediante cabecera X-API-Key."""
    if x_api_key is None:
        return "anonymous"
    if x_api_key != "device-systems-key":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clave de API inválida",
        )
    return x_api_key


def get_user_or_404(user_id: Annotated[int, Path(ge=1, description="ID del usuario")]) -> UserInDB:
    """Obtiene un usuario por ID o responde 404."""
    user = users_db.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )
    return user


def validate_role(role: str) -> str:
    """Valida que el rol pertenezca a los valores permitidos."""
    role_value = role.value if isinstance(role, RoleEnum) else role
    if role_value not in users_db.ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Rol no permitido: '{role_value}'. Valores válidos: {sorted(users_db.ALLOWED_ROLES)}",
        )
    return role_value


def check_email_not_duplicate(email: str, exclude_user_id: int | None = None) -> str:
    """Valida que el correo no exista en la base de datos."""
    if users_db.email_exists(email, exclude_user_id=exclude_user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{email}' ya está registrado",
        )
    return email


ApiConfigDep = Annotated[dict[str, Any], Depends(get_api_config)]
UserDep = Annotated[UserInDB, Depends(get_user_or_404)]
ApiKeyDep = Annotated[str, Depends(verify_api_key)]
