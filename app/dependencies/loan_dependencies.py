"""Dependencias reutilizables para el recurso loans."""

from typing import Annotated

from fastapi import Depends, HTTPException, Path, status

from app.dependencies.database_dependency import DbSession
from app.models.loan_model import Loan
from app.services import loan_service


def get_loan_or_404(
    loan_id: Annotated[int, Path(ge=1, description="ID del préstamo")],
    db: DbSession,
) -> Loan:
    loan = loan_service.get_loan_by_id(db, loan_id)
    if loan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Préstamo no encontrado",
        )
    return loan


LoanDep = Annotated[Loan, Depends(get_loan_or_404)]
