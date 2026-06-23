from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import SessionLocal
from app.dependencies.user_dependencies import ApiConfigDep, ApiKeyDep
from app.models.device_model import Device
from app.models.user_model import User
from app.routes.device_routes import router as device_router
from app.routes.loan_routes import router as loan_router
from app.routes.user_routes import router as user_router


def _seed_initial_data() -> None:
    """Carga datos iniciales si las tablas están vacías."""
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            db.add_all(
                [
                    User(
                        name="Carlos Mendoza",
                        email="carlos@devicesystems.com",
                        role="admin",
                        is_active=True,
                    ),
                    User(
                        name="Laura Gómez",
                        email="laura@devicesystems.com",
                        role="support",
                        is_active=True,
                    ),
                    User(
                        name="Ana Pérez",
                        email="ana@sena.edu.co",
                        role="user",
                        is_active=True,
                    ),
                    User(
                        name="Pedro Ruiz",
                        email="pedro@devicesystems.com",
                        role="user",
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
    description=(
        "API REST para la gestión de **usuarios**, **dispositivos** y **préstamos** "
        "del sistema **device_systems**.\n\n"
        "Evolución EV10: migraciones con **Alembic**, relaciones entre modelos "
        "y consultas con **joins** y filtros avanzados.\n\n"
        "**Actividad:** GA1-220501096-01-AA1-EV10 – FastAPI Avanzado."
    ),
    version="4.0.0",
    contact={
        "name": "device_systems Team",
        "email": "soporte@devicesystems.com",
    },
    license_info={"name": "Uso académico SENA"},
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Users", "description": "Gestión de usuarios del sistema"},
        {"name": "Devices", "description": "Gestión de dispositivos tecnológicos"},
        {"name": "Loans", "description": "Préstamos y devoluciones de dispositivos"},
        {"name": "Root", "description": "Health check y metadatos de la API"},
    ],
)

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
        "resources": ["users", "devices", "loans"],
        "docs": "/docs",
        "redoc": "/redoc",
    }
