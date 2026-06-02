from typing import Optional

from fastapi import APIRouter, Depends, Query, Response, status

from app.dependencies.user_dependencies import ApiConfigDep, ApiKeyDep, UserDep
from app.schemas.user_schema import UserCreate, UserPatch, UserResponse, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])


def _add_headers(response: Response, api_config: ApiConfigDep) -> None:
    response.headers["X-App-Name"] = api_config["app_name"]
    response.headers["X-API-Version"] = api_config["api_version"]


@router.get(
    "",
    response_model=list[UserResponse],
    summary="Listar usuarios",
    description="Devuelve todos los usuarios. Permite filtrar por **role** y/o **is_active**.",
    response_description="Lista de usuarios registrados en el sistema.",
)
def list_users(
    response: Response,
    api_config: ApiConfigDep,
    _api_key: ApiKeyDep,
    role: Optional[str] = Query(None, description="Filtrar por rol: admin | support | user"),
    is_active: Optional[bool] = Query(None, description="Filtrar por estado activo/inactivo"),
):
    _add_headers(response, api_config)
    return user_service.list_users(role=role, is_active=is_active)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Consultar usuario por ID",
    description="Devuelve un usuario existente identificado por su **user_id**.",
    response_description="Datos del usuario solicitado.",
)
def get_user(
    user: UserDep,
    response: Response,
    api_config: ApiConfigDep,
    _api_key: ApiKeyDep,
):
    _add_headers(response, api_config)
    return user


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear usuario",
    description="Registra un nuevo usuario. El correo debe ser único y el rol debe ser válido.",
    response_description="Usuario creado correctamente.",
)
def create_user(
    payload: UserCreate,
    response: Response,
    api_config: ApiConfigDep,
    _api_key: ApiKeyDep,
):
    _add_headers(response, api_config)
    return user_service.create_user(payload)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Actualizar usuario (completo)",
    description=(
        "Reemplaza por completo la información de un usuario existente. "
        "Todos los campos (**name**, **email**, **role**, **is_active**) son obligatorios."
    ),
    response_description="Usuario actualizado con todos sus campos.",
)
def update_user(
    user_id: int,
    payload: UserUpdate,
    response: Response,
    api_config: ApiConfigDep,
    _api_key: ApiKeyDep,
    _existing: UserDep,
):
    _add_headers(response, api_config)
    return user_service.replace_user(user_id, payload)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Actualizar usuario (parcial)",
    description=(
        "Modifica solo los campos enviados en el body. "
        "Si no se envía ningún campo, la API responde con **400 Bad Request**."
    ),
    response_description="Usuario actualizado parcialmente.",
)
def partial_update_user(
    user_id: int,
    payload: UserPatch,
    response: Response,
    api_config: ApiConfigDep,
    _api_key: ApiKeyDep,
    _existing: UserDep,
):
    _add_headers(response, api_config)
    return user_service.patch_user(user_id, payload)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar usuario",
    description="Elimina un usuario existente del sistema. No retorna cuerpo en la respuesta.",
    response_description="Usuario eliminado correctamente (sin contenido).",
)
def delete_user(
    user_id: int,
    response: Response,
    api_config: ApiConfigDep,
    _api_key: ApiKeyDep,
    _existing: UserDep,
):
    _add_headers(response, api_config)
    user_service.delete_user(user_id)
