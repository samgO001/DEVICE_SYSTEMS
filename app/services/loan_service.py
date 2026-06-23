"""Lógica de negocio del recurso loans con joins y filtros avanzados."""

from datetime import datetime

from fastapi import HTTPException
from fastapi import status as http_status
from sqlalchemy import and_
from sqlalchemy.orm import Session, joinedload

from app.models.device_model import Device
from app.models.loan_model import Loan
from app.models.user_model import User
from app.schemas.loan_schema import ALLOWED_LOAN_STATUSES, LoanCreate, LoanDetailResponse
from app.services import device_service, user_service


def _loan_to_detail(loan: Loan) -> LoanDetailResponse:
    return LoanDetailResponse(
        loan_id=loan.id,
        status=loan.status,
        loan_date=loan.loan_date,
        return_date=loan.return_date,
        user=loan.user,
        device=loan.device,
    )


def _apply_loan_filters(
    query,
    loan_status: str | None = None,
    user_email: str | None = None,
    device_type: str | None = None,
    *,
    user_joined: bool = False,
    device_joined: bool = False,
):
    if loan_status is not None:
        if loan_status not in ALLOWED_LOAN_STATUSES:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Estado de préstamo no permitido: '{loan_status}'. "
                    f"Valores válidos: {sorted(ALLOWED_LOAN_STATUSES)}"
                ),
            )
        query = query.filter(Loan.status == loan_status)

    if user_email is not None:
        if not user_joined:
            query = query.join(User)
        query = query.filter(User.email.ilike(user_email.strip()))

    if device_type is not None:
        if not device_joined:
            query = query.join(Device)
        query = query.filter(Device.device_type == device_type)

    return query


def get_loan_by_id(db: Session, loan_id: int) -> Loan | None:
    return db.query(Loan).filter(Loan.id == loan_id).first()


def get_loan(db: Session, loan_id: int) -> Loan:
    loan = get_loan_by_id(db, loan_id)
    if loan is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="Préstamo no encontrado",
        )
    return loan


def list_loans(
    db: Session,
    loan_status: str | None = None,
    user_email: str | None = None,
    device_type: str | None = None,
) -> list[Loan]:
    query = db.query(Loan)
    query = _apply_loan_filters(
        query,
        loan_status=loan_status,
        user_email=user_email,
        device_type=device_type,
    )
    return query.order_by(Loan.id.asc()).all()


def list_loans_with_details(
    db: Session,
    loan_status: str | None = None,
    user_email: str | None = None,
    device_type: str | None = None,
) -> list[LoanDetailResponse]:
    query = (
        db.query(Loan)
        .options(joinedload(Loan.user), joinedload(Loan.device))
        .join(User)
        .join(Device)
    )
    query = _apply_loan_filters(
        query,
        loan_status=loan_status,
        user_email=user_email,
        device_type=device_type,
        user_joined=True,
        device_joined=True,
    )
    loans = query.order_by(Loan.id.asc()).all()
    return [_loan_to_detail(loan) for loan in loans]


def get_loans_by_user(db: Session, user_id: int) -> list[LoanDetailResponse]:
    user_service.get_user(db, user_id)
    loans = (
        db.query(Loan)
        .options(joinedload(Loan.user), joinedload(Loan.device))
        .filter(Loan.user_id == user_id)
        .order_by(Loan.id.asc())
        .all()
    )
    return [_loan_to_detail(loan) for loan in loans]


def get_loans_by_device(db: Session, device_id: int) -> list[LoanDetailResponse]:
    device_service.get_device(db, device_id)
    loans = (
        db.query(Loan)
        .options(joinedload(Loan.user), joinedload(Loan.device))
        .filter(Loan.device_id == device_id)
        .order_by(Loan.id.asc())
        .all()
    )
    return [_loan_to_detail(loan) for loan in loans]


def create_loan(db: Session, payload: LoanCreate) -> Loan:
    user_service.get_user(db, payload.user_id)
    device = device_service.get_device(db, payload.device_id)

    if not device.is_available:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="El dispositivo no está disponible para préstamo",
        )

    active_loan = (
        db.query(Loan)
        .filter(
            and_(
                Loan.device_id == payload.device_id,
                Loan.status == "active",
            )
        )
        .first()
    )
    if active_loan is not None:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="El dispositivo ya tiene un préstamo activo",
        )

    new_loan = Loan(
        user_id=payload.user_id,
        device_id=payload.device_id,
        loan_date=datetime.utcnow(),
        status="active",
    )
    device.is_available = False

    db.add(new_loan)
    db.commit()
    db.refresh(new_loan)
    return new_loan


def return_loan(db: Session, loan_id: int) -> Loan:
    loan = get_loan(db, loan_id)

    if loan.status == "returned":
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="El préstamo ya fue devuelto",
        )

    device = device_service.get_device(db, loan.device_id)
    loan.status = "returned"
    loan.return_date = datetime.utcnow()
    device.is_available = True

    db.commit()
    db.refresh(loan)
    return loan
