from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user_model import User
from app.schemas.auth_schema import UserRegister
from app.auth.security import get_password_hash, verify_password


def register_user(db: Session, payload: UserRegister) -> User:
    """Registers a new user with hashed password."""
    # Check if the user already exists
    existing_user = db.query(User).filter(User.email == payload.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{payload.email}' ya está registrado",
        )

    # Hash the password
    hashed_pwd = get_password_hash(payload.password)

    new_user = User(
        name=payload.name,
        email=payload.email,
        role=payload.role.value,
        hashed_password=hashed_pwd,
        is_active=True,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    """Authenticates user credentials against database records."""
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
