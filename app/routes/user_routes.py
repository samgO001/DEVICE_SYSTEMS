from typing import Literal, Optional
from fastapi import APIRouter, Query, Response, status, Request

from app.dependencies.database_dependency import DbSession
from app.dependencies.user_dependencies import ApiConfigDep, UserDep
from app.dependencies.auth_dependency import CurrentUserDep
from app.dependencies.rate_limiter import limiter
from app.routes.helpers import add_api_headers
from app.schemas.loan_schema import LoanDetailResponse
from app.schemas.user_schema import UserCreate, UserPatch, UserResponse, UserUpdate
from app.services import loan_service, user_service

router = APIRouter(prefix="/users", tags=["Users"])


def _add_headers(response: Response, api_config: ApiConfigDep) -> None:
    add_api_headers(response, api_config)


@router.get(
    "",
    response_model=list[UserResponse],
    summary="Listar usuarios",
    description=(
        "Devuelve usuarios desde la base de datos. "
        "Permite filtrar por **role** y **is_active**, y ordenar por **name** o **created_at**."
    ),
    response_description="Lista de usuarios persistidos en SQLite.",
)
@limiter.limit("30/minute")
def list_users(
    request: Request,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
    role: Optional[str] = Query(None, description="Filtrar por rol: admin | support | user"),
    is_active: Optional[bool] = Query(None, description="Filtrar por estado activo/inactivo"),
    sort_by: Optional[Literal["name", "created_at"]] = Query(
        None, description="Ordenar por nombre o fecha de creación"
    ),
    order: Literal["asc", "desc"] = Query("asc", description="Dirección del ordenamiento"),
):
    _add_headers(response, api_config)
    return user_service.list_users(
        db, role=role, is_active=is_active, sort_by=sort_by, order=order
    )


@router.get(
    "/{user_id}/loans",
    response_model=list[LoanDetailResponse],
    summary="Préstamos de un usuario",
    description="Consulta los préstamos asociados a un usuario con información del dispositivo.",
    response_description="Lista de préstamos del usuario.",
)
def get_user_loans(
    user_id: int,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
):
    _add_headers(response, api_config)
    return loan_service.get_loans_by_user(db, user_id)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Consultar usuario por ID",
    description="Busca un usuario en la base de datos por su **user_id**.",
    response_description="Datos del usuario solicitado.",
)
def get_user(
    user: UserDep,
    response: Response,
    api_config: ApiConfigDep,
    current_user: CurrentUserDep,
):
    _add_headers(response, api_config)
    return user


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear usuario",
    description="Registra un nuevo usuario en la base de datos. El correo debe ser único.",
    response_description="Usuario creado correctamente.",
)
def create_user(
    payload: UserCreate,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
):
    _add_headers(response, api_config)
    return user_service.create_user(db, payload)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Actualizar usuario (completo)",
    description="Reemplaza por completo un usuario existente en la base de datos.",
    response_description="Usuario actualizado con todos sus campos.",
)
def update_user(
    payload: UserUpdate,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
    existing: UserDep,
):
    _add_headers(response, api_config)
    return user_service.replace_user(db, existing.id, payload)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Actualizar usuario (parcial)",
    description="Modifica solo los campos enviados. Body vacío responde **400 Bad Request**.",
    response_description="Usuario actualizado parcialmente.",
)
def partial_update_user(
    payload: UserPatch,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
    existing: UserDep,
):
    _add_headers(response, api_config)
    return user_service.patch_user(db, existing.id, payload)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar usuario",
    description="Elimina un usuario de la base de datos. No retorna cuerpo en la respuesta.",
    response_description="Usuario eliminado correctamente (sin contenido).",
)
def delete_user(
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
    existing: UserDep,
):
    _add_headers(response, api_config)
    user_service.delete_user(db, existing.id)
