"""Lógica de negocio del recurso users con persistencia SQLAlchemy."""

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user_model import User
from app.schemas.user_schema import ALLOWED_ROLES, UserCreate, UserPatch, UserUpdate
from app.auth.security import get_password_hash


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_user(db: Session, user_id: int) -> User:
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )
    return user


def list_users(
    db: Session,
    role: str | None = None,
    is_active: bool | None = None,
    sort_by: str | None = None,
    order: str = "asc",
) -> list[User]:
    query = db.query(User)

    if role is not None:
        if role not in ALLOWED_ROLES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Rol no permitido: '{role}'. Valores válidos: {sorted(ALLOWED_ROLES)}",
            )
        query = query.filter(User.role == role)

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    if sort_by == "name":
        sort_column = User.name
    elif sort_by == "created_at":
        sort_column = User.created_at
    else:
        sort_column = User.id

    if order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    return query.all()


def create_user(db: Session, payload: UserCreate) -> User:
    if get_user_by_email(db, payload.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{payload.email}' ya está registrado",
        )

    new_user = User(
        name=payload.name,
        email=payload.email,
        role=payload.role.value,
        hashed_password=get_password_hash(payload.password),
        is_active=payload.is_active,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{payload.email}' ya está registrado",
        )

    return new_user


def replace_user(db: Session, user_id: int, payload: UserUpdate) -> User:
    user = get_user(db, user_id)

    existing_email = get_user_by_email(db, payload.email)
    if existing_email is not None and existing_email.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{payload.email}' ya está registrado",
        )

    user.name = payload.name
    user.email = payload.email
    user.role = payload.role.value
    user.is_active = payload.is_active

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{payload.email}' ya está registrado",
        )

    return user


def patch_user(db: Session, user_id: int, payload: UserPatch) -> User:
    user = get_user(db, user_id)
    patch_data = payload.model_dump(exclude_unset=True)

    if not patch_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe enviar al menos un campo para actualizar",
        )

    if "role" in patch_data and patch_data["role"] is not None:
        patch_data["role"] = patch_data["role"].value

    if "email" in patch_data:
        existing_email = get_user_by_email(db, patch_data["email"])
        if existing_email is not None and existing_email.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El correo electrónico '{patch_data['email']}' ya está registrado",
            )

    for field, value in patch_data.items():
        setattr(user, field, value)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        email = patch_data.get("email", user.email)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{email}' ya está registrado",
        )

    return user


def delete_user(db: Session, user_id: int) -> None:
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )
    db.delete(user)
    db.commit()
