from typing import Optional
from fastapi import APIRouter, Query, Response, status, Request

from app.dependencies.database_dependency import DbSession
from app.dependencies.loan_dependencies import LoanDep
from app.dependencies.user_dependencies import ApiConfigDep
from app.dependencies.auth_dependency import CurrentUserDep, SupportUserDep
from app.dependencies.rate_limiter import limiter
from app.routes.helpers import add_api_headers
from app.schemas.loan_schema import LoanCreate, LoanDetailResponse, LoanResponse
from app.services import loan_service

router = APIRouter(prefix="/loans", tags=["Loans"])


@router.get(
    "/details",
    response_model=list[LoanDetailResponse],
    summary="Listar préstamos con información relacionada",
    description=(
        "Consulta préstamos usando **joins** entre usuarios y dispositivos. "
        "Permite filtrar por **status**, **user_email** y **device_type**."
    ),
    response_description="Lista de préstamos con datos de usuario y dispositivo.",
)
def list_loans_details(
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: SupportUserDep,
    status: Optional[str] = Query(None, description="Filtrar por estado: active, returned, overdue"),
    user_email: Optional[str] = Query(None, description="Filtrar por correo del usuario"),
    device_type: Optional[str] = Query(None, description="Filtrar por tipo de dispositivo"),
):
    add_api_headers(response, api_config)
    return loan_service.list_loans_with_details(
        db,
        loan_status=status,
        user_email=user_email,
        device_type=device_type,
    )


@router.get(
    "",
    response_model=list[LoanResponse],
    summary="Listar préstamos",
    description=(
        "Devuelve préstamos registrados. "
        "Permite filtrar por **status**, **user_email** y **device_type**."
    ),
    response_description="Lista de préstamos.",
)
def list_loans(
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
    status: Optional[str] = Query(None, description="Filtrar por estado: active, returned, overdue"),
    user_email: Optional[str] = Query(None, description="Filtrar por correo del usuario"),
    device_type: Optional[str] = Query(None, description="Filtrar por tipo de dispositivo"),
):
    add_api_headers(response, api_config)
    return loan_service.list_loans(
        db,
        loan_status=status,
        user_email=user_email,
        device_type=device_type,
    )


@router.get(
    "/{loan_id}",
    response_model=LoanResponse,
    summary="Consultar préstamo por ID",
    description="Busca un préstamo en la base de datos por su **loan_id**.",
    response_description="Datos del préstamo solicitado.",
)
def get_loan(
    loan: LoanDep,
    response: Response,
    api_config: ApiConfigDep,
    current_user: CurrentUserDep,
):
    add_api_headers(response, api_config)
    return loan


@router.post(
    "",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear préstamo",
    description=(
        "Asocia un dispositivo a un usuario mediante un préstamo. "
        "Valida existencia de usuario y dispositivo, y que el dispositivo esté disponible."
    ),
    response_description="Préstamo creado correctamente.",
    responses={
        404: {"description": "Usuario o dispositivo no encontrado"},
        409: {"description": "Dispositivo no disponible o préstamo activo existente"},
    },
)
@limiter.limit("10/minute")
def create_loan(
    request: Request,
    payload: LoanCreate,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: CurrentUserDep,
):
    add_api_headers(response, api_config)
    return loan_service.create_loan(db, payload)


@router.patch(
    "/{loan_id}/return",
    response_model=LoanResponse,
    summary="Devolver dispositivo",
    description=(
        "Marca el préstamo como **returned**, registra la fecha de devolución "
        "y libera el dispositivo (**is_available=true**)."
    ),
    response_description="Préstamo devuelto correctamente.",
    responses={
        404: {"description": "Préstamo no encontrado"},
        409: {"description": "El préstamo ya fue devuelto"},
    },
)
def return_loan(
    loan_id: int,
    response: Response,
    api_config: ApiConfigDep,
    db: DbSession,
    current_user: SupportUserDep,
):
    add_api_headers(response, api_config)
    return loan_service.return_loan(db, loan_id)
