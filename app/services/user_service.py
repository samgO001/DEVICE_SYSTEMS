"""Lógica de negocio del recurso users."""

from fastapi import HTTPException, status

from app.data import users_db
from app.schemas.user_schema import UserCreate, UserInDB, UserPatch, UserUpdate


def list_users(role: str | None = None, is_active: bool | None = None) -> list[UserInDB]:
    result = users_db.get_all_users()

    if role is not None:
        if role not in users_db.ALLOWED_ROLES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Rol no permitido: '{role}'. Valores válidos: {sorted(users_db.ALLOWED_ROLES)}",
            )
        result = [u for u in result if u.role == role]

    if is_active is not None:
        result = [u for u in result if u.is_active == is_active]

    return result


def get_user(user_id: int) -> UserInDB:
    user = users_db.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )
    return user


def create_user(payload: UserCreate) -> UserInDB:
    if users_db.email_exists(payload.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{payload.email}' ya está registrado",
        )

    new_user = UserInDB(id=users_db.get_next_id(), **payload.model_dump())
    users_db.add_user(new_user)
    return new_user


def replace_user(user_id: int, payload: UserUpdate) -> UserInDB:
    existing = get_user(user_id)

    if users_db.email_exists(payload.email, exclude_user_id=user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{payload.email}' ya está registrado",
        )

    updated = UserInDB(id=existing.id, **payload.model_dump())
    users_db.update_user_in_db(user_id, updated)
    return updated


def patch_user(user_id: int, payload: UserPatch) -> UserInDB:
    existing = get_user(user_id)
    patch_data = payload.model_dump(exclude_unset=True)

    if not patch_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debe enviar al menos un campo para actualizar",
        )

    if "email" in patch_data and users_db.email_exists(
        patch_data["email"], exclude_user_id=user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{patch_data['email']}' ya está registrado",
        )

    current = existing.model_dump()
    current.update(patch_data)
    updated = UserInDB(**current)
    users_db.update_user_in_db(user_id, updated)
    return updated


def delete_user(user_id: int) -> None:
    if not users_db.delete_user_from_db(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado",
        )
