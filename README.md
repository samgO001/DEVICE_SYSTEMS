# device_systems API

API REST para la gestión de usuarios del sistema **device_systems**, construida con **FastAPI**, **Pydantic v2** y **SQLAlchemy**.

| Campo | Valor |
|-------|-------|
| **Actividad** | GA1-220501096-01-AA1-EV09 – FastAPI con SQLAlchemy |
| **Tema** | Persistencia de datos y CRUD sobre base de datos |
| **Rama** | `feature/GA1-EV09-sqlalchemy` |
| **Versión API** | 3.0.0 |
| **Base de datos** | SQLite (`device_systems.db`) |

---

## Descripción de la actividad realizada

En esta evidencia se documenta la **evolución** de `device_systems` respecto a EV08. Los usuarios ya **no se almacenan en memoria**; ahora persisten en una base de datos relacional con **SQLAlchemy**.

Cambios principales:

- Conexión a SQLite mediante `engine`, `SessionLocal` y `Base`.
- Modelo ORM `User` con constraints (`nullable`, `unique`, `index`).
- Schemas Pydantic separados del modelo de base de datos.
- Dependencia `get_db()` con `Depends()` para inyectar la sesión.
- CRUD completo sobre la tabla `users`.
- Filtros por rol/estado y ordenamiento por nombre o `created_at`.
- Manejo de errores y códigos HTTP (200, 201, 204, 400, 404, 422).

---

## Diferencia entre modelo SQLAlchemy y schema Pydantic

| Aspecto | Modelo SQLAlchemy (`User`) | Schema Pydantic (`UserCreate`, `UserResponse`) |
|---------|---------------------------|-----------------------------------------------|
| Ubicación | `app/models/user_model.py` | `app/schemas/user_schema.py` |
| Propósito | Representa la **tabla** en la BD | Valida **entrada/salida** de la API |
| Uso | Consultas, inserts, updates con ORM | Body del request y JSON de respuesta |
| Constraints | `unique=True`, `nullable=False` en columnas | Validadores (`EmailStr`, min length, Enum) |
| Exposición | **No** se envía directamente al cliente | Sí, define qué ve el cliente |

**Flujo:** el cliente envía `UserCreate` → el servicio crea un `User` (ORM) → la BD guarda el registro → la API responde con `UserResponse`.

---

## Tecnologías utilizadas

| Tecnología | Uso |
|------------|-----|
| Python 3.10+ | Lenguaje base |
| FastAPI | Framework web y OpenAPI |
| Uvicorn | Servidor ASGI |
| SQLAlchemy 2.x | ORM y persistencia |
| Pydantic v2 | Validación y serialización |
| SQLite | Base de datos relacional local |
| Git / GitHub | Control de versiones |

---

## Instalación y ejecución

### Instalar dependencias

```powershell
cd "c:\Users\Sena\Documents\Adso3144585\Navia\DEVICE_SYSTEMS"
py -m pip install -r requirements.txt
```

### Ejecutar el servidor

```bash
py -m uvicorn app.main:app --reload
```

Al iniciar, la API crea automáticamente la tabla `users` y carga datos iniciales si la BD está vacía.

| Recurso | URL |
|---------|-----|
| API base | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

**Archivo de BD generado:** `device_systems.db` (en la raíz del proyecto).

---

## Estructura del proyecto (EV09)

```
device_systems/
├── app/
│   ├── main.py
│   ├── database/
│   │   └── connection.py          # Engine, SessionLocal, Base
│   ├── models/
│   │   └── user_model.py          # Modelo SQLAlchemy User
│   ├── schemas/
│   │   └── user_schema.py         # Schemas Pydantic
│   ├── routes/
│   │   └── user_routes.py
│   ├── services/
│   │   └── user_service.py        # CRUD con sesión DB
│   └── dependencies/
│       ├── database_dependency.py # get_db()
│       └── user_dependencies.py
├── device_systems.db              # SQLite (generado al ejecutar)
├── imagenes/
├── requirements.txt
└── README.md
```

---

## Modelo SQLAlchemy — tabla `users`

| Campo | Tipo | Restricción |
|-------|------|-------------|
| `id` | Integer | Primary Key, index |
| `name` | String | `nullable=False` |
| `email` | String | `unique=True`, `nullable=False`, index |
| `role` | String | `nullable=False` |
| `is_active` | Boolean | default `True` |
| `created_at` | DateTime | default `datetime.utcnow` |

---

## Tabla de endpoints

| Método | Ruta | Descripción | Código éxito |
|--------|------|-------------|--------------|
| GET | `/` | Health check | 200 |
| GET | `/users` | Listar (filtros + orden) | 200 |
| GET | `/users/{user_id}` | Consultar por ID | 200 |
| POST | `/users` | Crear en BD | 201 |
| PUT | `/users/{user_id}` | Actualización completa | 200 |
| PATCH | `/users/{user_id}` | Actualización parcial | 200 |
| DELETE | `/users/{user_id}` | Eliminar de BD | 204 |

### Query parameters (GET /users)

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `role` | string | `admin`, `support`, `user` |
| `is_active` | boolean | `true` o `false` |
| `sort_by` | string | `name` o `created_at` |
| `order` | string | `asc` o `desc` |

---

## Códigos de estado HTTP

| Situación | Código |
|-----------|--------|
| Consulta / actualización exitosa | 200 OK |
| Usuario creado | 201 Created |
| Usuario eliminado | 204 No Content |
| Usuario no encontrado | 404 Not Found |
| Email duplicado, PATCH vacío | 400 Bad Request |
| Validación Pydantic | 422 Unprocessable Entity |

---

## Dependency Injection

| Dependencia | Archivo | Función |
|-------------|---------|---------|
| `get_db()` | `database_dependency.py` | Entrega sesión SQLAlchemy; cierra al finalizar |
| `get_user_or_404()` | `user_dependencies.py` | Busca usuario en BD o 404 |
| `get_api_config()` | `user_dependencies.py` | Metadatos de la API |
| `verify_api_key()` | `user_dependencies.py` | Cabecera opcional `X-API-Key` |

```python
DbSession = Annotated[Session, Depends(get_db)]
UserDep = Annotated[User, Depends(get_user_or_404)]
```

---

## Pruebas funcionales recomendadas

1. Crear usuario válido (POST) → **201**
2. Crear con email repetido → **400**
3. Listar usuarios (GET `/users`) → **200**
4. Consultar por ID → **200**
5. Consultar ID inexistente → **404**
6. Filtrar `?role=admin` y `?is_active=true`
7. Ordenar `?sort_by=name&order=asc`
8. PUT actualización completa → **200**
9. PATCH parcial → **200**
10. DELETE → **204** y verificar que ya no existe

---

## Evolución EV08 → EV09

| EV08 | EV09 |
|------|------|
| Datos en memoria (`users_db.py`) | SQLite + SQLAlchemy |
| Sin modelo ORM | `models/user_model.py` |
| Sin `created_at` | Campo `created_at` en BD y respuesta |
| Sin `get_db()` | `database_dependency.py` |
| Versión 2.0.0 | Versión **3.0.0** |

---

## Evidencias de aprendizaje

Capturas en la carpeta **`imagenes/`**. Para EV09 se recomienda agregar:

| Archivo sugerido | Contenido |
|------------------|-----------|
| `30-estructura-ev09.png` | Estructura del proyecto en el editor |
| `31-device-systems-db.png` | Archivo `device_systems.db` generado |
| `32-swagger-ev09.png` | Swagger UI v3.0.0 |
| `33-crud-bd.png` | Pruebas CRUD en Swagger |
| `34-errores-bd.png` | 404, 400, 422 |

### EV08 — referencia anterior

Ver capturas `01`–`28` en `imagenes/` (documentación de la actividad previa).

---

## Reflexión final

La persistencia con SQLAlchemy permite que los datos **sobrevivan** al reinicio del servidor, algo imposible con listas en memoria. Separar **modelo ORM** y **schema Pydantic** mantiene la API segura y clara: la BD define la estructura real y Pydantic controla lo que entra y sale por HTTP. Los **constraints** en el modelo (`unique` en email) complementan las validaciones de Pydantic y evitan datos inconsistentes en la base de datos.

---

## Rama de trabajo

```text
feature/GA1-EV09-sqlalchemy
```
