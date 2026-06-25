from typing import Optional
from fastapi import APIRouter, Query, Response, status

from app.dependencies.database_dependency import DbSession
from app.dependencies.device_dependencies import DeviceDep
from app.dependencies.user_dependencies import ApiConfigDep
from app.dependencies.auth_dependency import CurrentUserDep, SupportUserDep, AdminUserDep
from app.routes.helpers import add_api_headers
from app.schemas.device_schema import DeviceCreate, DevicePatch, DeviceResponse, DeviceUpdate
from app.schemas.loan_schema import LoanDetailResponse
from app.services import device_service, loan_service

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.get(
    "",
    response_model=list[DeviceResponse],
    summary="Listar dispositivos",
    description=(
        "Devuelve dispositivos desde la base de datos. "
        "Permite filtrar por **device_type**, **is_available**, **brand** y búsqueda parcial con **search**."
    ),
    response_description="Lista de dispositivos tecnológicos.",
)
def list_devices(
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
    device_type: Optional[str] = Query(
        None, description="Filtrar por tipo: laptop, tablet, proyector, cámara, router, monitor"
    ),
    is_available: Optional[bool] = Query(None, description="Filtrar por disponibilidad"),
    brand: Optional[str] = Query(None, description="Filtrar por marca (búsqueda parcial)"),
    search: Optional[str] = Query(None, description="Buscar en nombre, serial o marca"),
):
    add_api_headers(response, api_config)
    return device_service.list_devices(
        db,
        device_type=device_type,
        is_available=is_available,
        brand=brand,
        search=search,
    )


@router.get(
    "/{device_id}/loans",
    response_model=list[LoanDetailResponse],
    summary="Historial de préstamos del dispositivo",
    description="Consulta todos los préstamos asociados a un dispositivo con información del usuario.",
    response_description="Historial de préstamos del dispositivo.",
)
def get_device_loans(
    existing: DeviceDep,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
):
    add_api_headers(response, api_config)
    return loan_service.get_loans_by_device(db, existing.id)


@router.get(
    "/{device_id}",
    response_model=DeviceResponse,
    summary="Consultar dispositivo por ID",
    description="Busca un dispositivo en la base de datos por su **device_id**.",
    response_description="Datos del dispositivo solicitado.",
)
def get_device(
    device: DeviceDep,
    response: Response,
    api_config: ApiConfigDep,
    current_user: CurrentUserDep,
):
    add_api_headers(response, api_config)
    return device


@router.post(
    "",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear dispositivo",
    description="Registra un nuevo dispositivo. El número de serie debe ser único.",
    response_description="Dispositivo creado correctamente.",
)
def create_device(
    payload: DeviceCreate,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: SupportUserDep,
):
    add_api_headers(response, api_config)
    return device_service.create_device(db, payload)


@router.put(
    "/{device_id}",
    response_model=DeviceResponse,
    summary="Actualizar dispositivo (completo)",
    description="Reemplaza por completo un dispositivo existente en la base de datos.",
    response_description="Dispositivo actualizado con todos sus campos.",
)
def update_device(
    payload: DeviceUpdate,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: SupportUserDep,
    existing: DeviceDep,
):
    add_api_headers(response, api_config)
    return device_service.replace_device(db, existing.id, payload)


@router.patch(
    "/{device_id}",
    response_model=DeviceResponse,
    summary="Actualizar dispositivo (parcial)",
    description="Modifica solo los campos enviados. Body vacío responde **400 Bad Request**.",
    response_description="Dispositivo actualizado parcialmente.",
)
def partial_update_device(
    payload: DevicePatch,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: SupportUserDep,
    existing: DeviceDep,
):
    add_api_headers(response, api_config)
    return device_service.patch_device(db, existing.id, payload)


@router.delete(
    "/{device_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar dispositivo",
    description="Elimina un dispositivo de la base de datos. No retorna cuerpo en la respuesta.",
    response_description="Dispositivo eliminado correctamente (sin contenido).",
)
def delete_device(
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: AdminUserDep,
    existing: DeviceDep,
):
    add_api_headers(response, api_config)
    device_service.delete_device(db, existing.id)
