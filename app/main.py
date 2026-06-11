from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import Base, engine, SessionLocal
from app.dependencies.user_dependencies import ApiConfigDep, ApiKeyDep
from app.models.user_model import User
from app.routes.user_routes import router as user_router


def _seed_initial_users() -> None:
    """Carga datos iniciales si la tabla users está vacía."""
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            return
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
                    name="Pedro Ruiz",
                    email="pedro@devicesystems.com",
                    role="user",
                    is_active=False,
                ),
                User(
                    name="Diana López",
                    email="diana@devicesystems.com",
                    role="user",
                    is_active=True,
                ),
            ]
        )
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _seed_initial_users()
    yield


app = FastAPI(
    title="device_systems API",
    description=(
        "API REST para la gestión de usuarios del sistema **device_systems**.\n\n"
        "Evolución EV09: persistencia con **SQLAlchemy** y SQLite, "
        "modelos ORM, schemas Pydantic y CRUD sobre base de datos.\n\n"
        "**Actividad:** GA1-220501096-01-AA1-EV09 – FastAPI con SQLAlchemy."
    ),
    version="3.0.0",
    contact={
        "name": "device_systems Team",
        "email": "soporte@devicesystems.com",
    },
    license_info={"name": "Uso académico SENA"},
    lifespan=lifespan,
)

app.include_router(user_router)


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
        "docs": "/docs",
        "redoc": "/redoc",
    }
