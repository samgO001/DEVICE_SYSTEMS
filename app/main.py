from fastapi import FastAPI

from app.dependencies.user_dependencies import ApiConfigDep, ApiKeyDep
from app.routes.user_routes import router as user_router

app = FastAPI(
    title="device_systems API",
    description=(
        "API REST para la gestión de usuarios del sistema **device_systems**.\n\n"
        "Evolución EV08: CRUD completo, manejo de errores, Dependency Injection "
        "y documentación OpenAPI/Swagger.\n\n"
        "**Actividad:** GA1-220501096-01-AA1-EV08 – FastAPI Intermedio."
    ),
    version="2.0.0",
    contact={
        "name": "device_systems Team",
        "email": "soporte@devicesystems.com",
    },
    license_info={"name": "Uso académico SENA"},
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
        "docs": "/docs",
        "redoc": "/redoc",
    }
