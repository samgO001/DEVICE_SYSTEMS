"""Lógica de negocio del recurso devices con persistencia SQLAlchemy."""

from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.device_model import Device
from app.schemas.device_schema import (
    ALLOWED_DEVICE_TYPES,
    DeviceCreate,
    DevicePatch,
    DeviceUpdate,
)


def get_device_by_id(db: Session, device_id: int) -> Device | None:
    return db.query(Device).filter(Device.id == device_id).first()


def get_device_by_serial(db: Session, serial_number: str) -> Device | None:
    return db.query(Device).filter(Device.serial_number == serial_number).first()


def get_device(db: Session, device_id: int) -> Device:
    device = get_device_by_id(db, device_id)
    if device is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dispositivo no encontrado",
        )
    return device


def list_devices(
    db: Session,
    device_type: str | None = None,
    is_available: bool | None = None,
    brand: str | None = None,
    search: str | None = None,
) -> list[Device]:
    query = db.query(Device)

    if device_type is not None:
        if device_type not in ALLOWED_DEVICE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Tipo de dispositivo no permitido: '{device_type}'. "
                    f"Valores válidos: {sorted(ALLOWED_DEVICE_TYPES)}"
                ),
            )
        query = query.filter(Device.device_type == device_type)

    if is_available is not None:
        query = query.filter(Device.is_available == is_available)

    if brand is not None:
        query = query.filter(Device.brand.ilike(f"%{brand.strip()}%"))

    if search is not None:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Device.name.ilike(term),
                Device.serial_number.ilike(term),
                Device.brand.ilike(term),
            )
        )

    return query.order_by(Device.id.asc()).all()


def create_device(db: Session, payload: DeviceCreate) -> Device:
    if get_device_by_serial(db, payload.serial_number):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El número de serie '{payload.serial_number}' ya está registrado",
        )

    new_device = Device(
        name=payload.name,
        serial_number=payload.serial_number,
        device_type=payload.device_type.value,
        brand=payload.brand,
        is_available=payload.is_available,
    )

    try:
        db.add(new_device)
        db.commit()
        db.refresh(new_device)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El número de serie '{payload.serial_number}' ya está registrado",
        )

    return new_device


def replace_device(db: Session, device_id: int, payload: DeviceUpdate) -> Device:
    device = get_device(db, device_id)

    existing_serial = get_device_by_serial(db, payload.serial_number)
    if existing_serial is not None and existing_serial.id != device_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El número de serie '{payload.serial_number}' ya está registrado",
        )

    device.name = payload.name
    device.serial_number = payload.serial_number
    device.device_type = payload.device_type.value
    device.brand = payload.brand
    device.is_available = payload.is_available

    try:
        db.commit()
        db.refresh(device)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El número de serie '{payload.serial_number}' ya está registrado",
        )

    return device


def patch_device(db: Session, device_id: int, payload: DevicePatch) -> Device:
    device = get_device(db, device_id)
    patch_data = payload.model_dump(exclude_unset=True)

    if not patch_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe enviar al menos un campo para actualizar",
        )

    if "device_type" in patch_data and patch_data["device_type"] is not None:
        patch_data["device_type"] = patch_data["device_type"].value

    if "serial_number" in patch_data:
        existing_serial = get_device_by_serial(db, patch_data["serial_number"])
        if existing_serial is not None and existing_serial.id != device_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El número de serie '{patch_data['serial_number']}' ya está registrado",
            )

    for field, value in patch_data.items():
        setattr(device, field, value)

    try:
        db.commit()
        db.refresh(device)
    except IntegrityError:
        db.rollback()
        serial = patch_data.get("serial_number", device.serial_number)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El número de serie '{serial}' ya está registrado",
        )

    return device


def delete_device(db: Session, device_id: int) -> None:
    device = get_device_by_id(db, device_id)
    if device is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dispositivo no encontrado",
        )
    db.delete(device)
    db.commit()
