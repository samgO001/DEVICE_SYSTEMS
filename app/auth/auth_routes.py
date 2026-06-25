from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.dependencies.database_dependency import get_db
from app.dependencies.rate_limiter import limiter
from app.dependencies.auth_dependency import get_current_active_user
from app.schemas.auth_schema import Token, UserRegister
from app.schemas.user_schema import UserResponse
from app.auth import auth_service
from app.auth.security import create_access_token
from app.models.user_model import User

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un usuario",
    description="Permite registrar un nuevo usuario en el sistema con contraseña encriptada.",
    responses={
        400: {"description": "Correo electrónico duplicado"},
        422: {"description": "Contraseña débil o datos inválidos"},
        429: {"description": "Límite de solicitudes excedido"},
    },
)
@limiter.limit("3/minute")
def register(
    request: Request,
    payload: UserRegister,
    db: Annotated[Session, Depends(get_db)],
):
    user = auth_service.register_user(db, payload)
    return user


@router.post(
    "/login",
    response_model=Token,
    summary="Iniciar sesión y obtener JWT",
    description="Autentica las credenciales del usuario y genera un token JWT de acceso.",
    responses={
        401: {"description": "Correo o contraseña incorrectos"},
        429: {"description": "Límite de solicitudes excedido"},
    },
)
@limiter.limit("5/minute")
def login(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
):
    user = auth_service.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario inactivo",
        )
        
    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return Token(access_token=access_token, token_type="bearer")


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Consultar usuario autenticado",
    description="Retorna el perfil del usuario autenticado basándose en el token enviado.",
    responses={
        401: {"description": "Token inválido o no enviado"},
    },
)
def get_me(
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    return current_user
