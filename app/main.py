import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from app.database.connection import SessionLocal
from app.dependencies.user_dependencies import ApiConfigDep, ApiKeyDep
from app.dependencies.rate_limiter import limiter
from app.middlewares.request_middleware import RequestMiddleware
from app.models.device_model import Device
from app.models.user_model import User
from app.routes.device_routes import router as device_router
from app.routes.loan_routes import router as loan_router
from app.routes.user_routes import router as user_router
from app.auth.auth_routes import router as auth_router


def _seed_initial_data() -> None:
    """Carga datos iniciales si las tablas están vacías."""
    db = SessionLocal()
    try:
        # Default password is "ChangeMe123*"
        default_pwd_hash = "$2b$12$1xuV0AHMzLYwYp3dMYHSQ.u1Zt56wWpxzFFr/5RdEXRzefsm9TpcW"
        if db.query(User).count() == 0:
            db.add_all(
                [
                    User(
                        name="Carlos Mendoza",
                        email="carlos@devicesystems.com",
                        role="admin",
                        hashed_password=default_pwd_hash,
                        is_active=True,
                    ),
                    User(
                        name="Laura Gómez",
                        email="laura@devicesystems.com",
                        role="support",
                        hashed_password=default_pwd_hash,
                        is_active=True,
                    ),
                    User(
                        name="Ana Pérez",
                        email="ana@sena.edu.co",
                        role="user",
                        hashed_password=default_pwd_hash,
                        is_active=True,
                    ),
                    User(
                        name="Pedro Ruiz",
                        email="pedro@devicesystems.com",
                        role="user",
                        hashed_password=default_pwd_hash,
                        is_active=False,
                    ),
                ]
            )
            db.commit()

        if db.query(Device).count() == 0:
            db.add_all(
                [
                    Device(
                        name="Laptop Lenovo ThinkPad",
                        serial_number="LEN-2024-001",
                        device_type="laptop",
                        brand="Lenovo",
                        is_available=True,
                    ),
                    Device(
                        name="Tablet Samsung Galaxy Tab",
                        serial_number="SAM-2024-002",
                        device_type="tablet",
                        brand="Samsung",
                        is_available=True,
                    ),
                    Device(
                        name="Proyector Epson PowerLite",
                        serial_number="EPS-2024-003",
                        device_type="proyector",
                        brand="Epson",
                        is_available=True,
                    ),
                    Device(
                        name="Router Cisco RV340",
                        serial_number="CIS-2024-004",
                        device_type="router",
                        brand="Cisco",
                        is_available=True,
                    ),
                ]
            )
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _seed_initial_data()
    yield


app = FastAPI(
    title="device_systems API",
    description="API REST segura para gestión de usuarios, dispositivos y préstamos",
    version="3.0.0",
    contact={
        "name": "device_systems Team",
        "email": "soporte@devicesystems.com",
    },
    license_info={"name": "Uso académico SENA"},
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Auth", "description": "Autenticación y registro"},
        {"name": "Users", "description": "Gestión de usuarios del sistema"},
        {"name": "Devices", "description": "Gestión de dispositivos tecnológicos"},
        {"name": "Loans", "description": "Préstamos y devoluciones de dispositivos"},
        {"name": "Security", "description": "CORS, rate limiting, middleware y cabeceras de seguridad"},
        {"name": "Root", "description": "Health check y metadatos de la API"},
    ],
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom tracking and logging middleware
app.add_middleware(RequestMiddleware)

# SlowAPI rate limiting configuration
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Include routers
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(device_router)
app.include_router(loan_router)


@app.get(
    "/",
    tags=["Root"],
    summary="Health check",
    description="Confirma que la API está en ejecución y enlaza la documentación interactiva.",
    response_description="Estado de la aplicación y enlaces útiles.",
)
def root(api_config: ApiConfigDep, _api_key: ApiKeyDep):
    return {
        "app": api_config["app_name"],
        "version": api_config["api_version"],
        "status": "running",
        "database": api_config["database"],
        "migrations": "alembic",
        "resources": ["auth", "users", "devices", "loans"],
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get(
    "/security/info",
    tags=["Security"],
    summary="Información de seguridad de la API",
    description=(
        "Resume las medidas de protección activas: CORS, rate limiting, "
        "middleware de trazabilidad y autenticación OAuth2 con JWT."
    ),
    response_description="Configuración de seguridad aplicada en la API.",
)
def security_info():
    return {
        "cors": {
            "allow_origins": ["http://localhost:5173", "http://localhost:3000"],
            "allow_credentials": True,
            "allow_methods": ["*"],
            "allow_headers": ["*"],
            "note": "En producción no se debe usar allow_origins=['*'] con allow_credentials=True",
        },
        "rate_limiting": {
            "POST /auth/login": "5/minute",
            "POST /auth/register": "3/minute",
            "GET /users": "30/minute",
            "POST /loans": "10/minute",
        },
        "middleware_headers": ["X-App-Name", "X-Process-Time", "X-Request-ID"],
        "authentication": "OAuth2 Password Bearer + JWT (HS256)",
        "password_hashing": "passlib bcrypt",
    }
