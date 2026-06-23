"""Dependencias reutilizables para el recurso devices."""

from typing import Annotated

from fastapi import Depends, HTTPException, Path, status

from app.dependencies.database_dependency import DbSession
from app.models.device_model import Device
from app.services import device_service


def get_device_or_404(
    device_id: Annotated[int, Path(ge=1, description="ID del dispositivo")],
    db: DbSession,
) -> Device:
    device = device_service.get_device_by_id(db, device_id)
    if device is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dispositivo no encontrado",
        )
    return device


DeviceDep = Annotated[Device, Depends(get_device_or_404)]
