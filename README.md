# device_systems API

API REST para la gestión de usuarios del sistema **device_systems**, construida con **FastAPI** y **Pydantic v2**.

| Campo | Valor |
|-------|-------|
| **Actividad** | GA1-220501096-01-AA1-EV08 – FastAPI Intermedio |
| **Tema** | CRUD completo, manejo de errores, Swagger/OpenAPI y Dependency Injection |
| **Rama** | `feature/GA1-EV08-crud-completo` |
| **Versión API** | 2.0.0 |

---

## Descripción de la actividad realizada

En esta evidencia se documenta la **evolución** del proyecto `device_systems` respecto a la actividad anterior (EV07). Se partió de una API con **GET** y **POST** y se transformó en una solución más completa con:

- **CRUD completo** del recurso `/users` (GET, POST, PUT, PATCH, DELETE).
- **Arquitectura en capas**: routes, schemas, services, dependencies y data.
- **Códigos HTTP** según cada operación (200, 201, 204, 400, 404, 422).
- **Manejo de errores** con `HTTPException` y mensajes claros en español.
- **Dependency Injection** con `Depends()` para reutilizar lógica (usuario por ID, configuración, API key).
- **Documentación automática** mejorada en Swagger UI y ReDoc.

---

## Tecnologías utilizadas

| Tecnología | Uso |
|------------|-----|
| Python 3.10+ | Lenguaje base |
| FastAPI | Framework web y OpenAPI |
| Uvicorn | Servidor ASGI |
| Pydantic v2 | Validación y serialización |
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

| Recurso | URL |
|---------|-----|
| API base | http://127.0.0.1:8000 |
| **Swagger UI** | http://127.0.0.1:8000/docs |
| **ReDoc** | http://127.0.0.1:8000/redoc |

> Si el puerto 8000 está ocupado en Git Bash: `cmd //c "taskkill /PID NUMERO /F"` o usa `--port 8001`.

---

## Estructura del proyecto (EV08)

```
device_systems/
├── app/
│   ├── main.py                      # FastAPI + metadatos OpenAPI v2.0.0
│   ├── routes/user_routes.py        # Endpoints HTTP
│   ├── schemas/user_schema.py       # UserCreate, UserUpdate, UserPatch, UserResponse
│   ├── services/user_service.py     # Lógica de negocio
│   ├── dependencies/user_dependencies.py  # Depends()
│   └── data/users_db.py             # Base de datos en memoria
├── imagenes/                        # Evidencias (capturas)
├── requirements.txt
└── README.md
```

| Capa | Archivo | Responsabilidad |
|------|---------|-----------------|
| Routes | `user_routes.py` | Definir endpoints, tags, summary, códigos de respuesta |
| Schemas | `user_schema.py` | Validar entrada/salida con Pydantic |
| Services | `user_service.py` | CRUD, filtros, lanzar `HTTPException` |
| Dependencies | `user_dependencies.py` | `get_user_or_404`, `get_api_config`, `verify_api_key` |
| Data | `users_db.py` | Lista en memoria y operaciones sobre usuarios |

---

## Tabla de endpoints

| Método | Ruta | Descripción | Código éxito |
|--------|------|-------------|--------------|
| GET | `/` | Health check | 200 |
| GET | `/users` | Listar usuarios (filtros `role`, `is_active`) | 200 |
| GET | `/users/{user_id}` | Consultar por ID | 200 |
| POST | `/users` | Crear usuario | 201 |
| PUT | `/users/{user_id}` | Actualización **completa** | 200 |
| PATCH | `/users/{user_id}` | Actualización **parcial** | 200 |
| DELETE | `/users/{user_id}` | Eliminar usuario | 204 |

---

## Códigos de estado HTTP implementados

| Situación | Código |
|-----------|--------|
| Lectura / actualización exitosa | 200 OK |
| Usuario creado | 201 Created |
| Usuario eliminado | 204 No Content |
| Usuario no encontrado | 404 Not Found |
| Correo duplicado, PATCH vacío, rol inválido en filtro | 400 Bad Request |
| Validación Pydantic | 422 Unprocessable Entity |
| API key incorrecta (cabecera opcional) | 401 Unauthorized |

---

## Dependency Injection (`Depends()`)

Archivo: `app/dependencies/user_dependencies.py`

| Dependencia | Uso |
|-------------|-----|
| `get_api_config()` | Metadatos (`app_name`, `api_version`) → cabeceras `X-App-Name`, `X-API-Version` |
| `get_user_or_404()` | Busca usuario por `user_id`; si no existe → 404 |
| `verify_api_key()` | Lee cabecera `X-API-Key` (opcional; valor válido: `device-systems-key`) |
| `validate_role()` | Valida roles `admin`, `support`, `user` |
| `check_email_not_duplicate()` | Evita correos repetidos |

En las rutas se usan alias tipados:

```python
UserDep = Annotated[UserInDB, Depends(get_user_or_404)]
ApiConfigDep = Annotated[dict, Depends(get_api_config)]
ApiKeyDep = Annotated[str, Depends(verify_api_key)]
```

**Ventaja:** la validación “usuario existe” no se repite en GET, PUT, PATCH y DELETE; FastAPI la ejecuta antes del endpoint.

---

## Manejo de errores (`HTTPException`)

| Escenario | `detail` (ejemplo) | Código |
|-----------|-------------------|--------|
| Usuario no encontrado | `Usuario no encontrado` | 404 |
| Correo duplicado | `El correo electrónico '...' ya está registrado` | 400 |
| PATCH sin campos | `Debe enviar al menos un campo para actualizar` | 400 |
| Rol inválido en filtro | `Rol no permitido: '...'` | 400 |
| Datos inválidos | Detalle automático de Pydantic | 422 |

---

## Evolución EV07 → EV08

| EV07 | EV08 |
|------|------|
| Solo GET y POST | CRUD completo |
| Lógica en `user_routes.py` | Capas separadas |
| Versión 1.0.0 | Versión **2.0.0** |
| Sin `Depends()` reutilizable | `UserDep`, `ApiConfigDep`, `ApiKeyDep` |

---

## Evidencias de aprendizaje

Todas las capturas están en la carpeta **`imagenes/`**.

### Actividad anterior (EV07) — referencia

| Archivo | Contenido |
|---------|-----------|
| `01-swagger-ui.png` | Swagger EV07 |
| `02-get-users-endpoint.png` | GET /users |
| `03-post-users-endpoint.png` | POST /users |
| `04-get-user-by-id.png` | GET por ID |
| `05-health-check.png` | Health check |
| `06-schemas-pydantic.png` | Schemas Pydantic |
| `07-codigo-user-routes.png` | Código routes EV07 |
| `08-codigo-user-schema.png` | Código schemas EV07 |
| `09-codigo-main.png` | Código main EV07 |

---

### EV08 — Swagger UI

Vista general de la API con versión 2.0.0, actividad EV08 y todos los endpoints (GET, POST, PUT, PATCH, DELETE):

![Swagger UI - Vista general EV08](imagenes/10-swagger-ev08-general.png)

Listado de endpoints del recurso **Users** y **Root**:

![Swagger UI - Endpoints Users](imagenes/11-swagger-endpoints-users.png)

---

### EV08 — ReDoc (documentación OpenAPI)

Vista general de ReDoc con todos los endpoints documentados:

![ReDoc - Vista general](imagenes/12-redoc-vista-general.png)

#### GET — Listar y consultar

![ReDoc - GET listar usuarios](imagenes/28-redoc-get-listar-usuarios.png)

![ReDoc - GET consultar por ID](imagenes/16-redoc-get-consultar-por-id.png)

![ReDoc - GET response 200](imagenes/17-redoc-get-response-200.png)

#### POST — Crear usuario

![ReDoc - POST crear usuario](imagenes/13-redoc-post-crear-usuario.png)

![ReDoc - POST request samples](imagenes/14-redoc-post-request-samples.png)

![ReDoc - POST response 201](imagenes/15-redoc-post-response-201.png)

#### PUT — Actualización completa

![ReDoc - PUT actualizar completo](imagenes/18-redoc-put-actualizar-completo.png)

![ReDoc - PUT request samples](imagenes/19-redoc-put-request-samples.png)

![ReDoc - PUT response 200](imagenes/20-redoc-put-response-200.png)

#### PATCH — Actualización parcial

![ReDoc - PATCH actualizar parcial](imagenes/21-redoc-patch-actualizar-parcial.png)

![ReDoc - PATCH request samples](imagenes/22-redoc-patch-request-samples.png)

![ReDoc - PATCH response 200](imagenes/23-redoc-patch-response-200.png)

#### DELETE — Eliminar usuario

![ReDoc - DELETE eliminar usuario](imagenes/24-redoc-delete-eliminar-usuario.png)

Respuesta documentada (validación de parámetros — código 422):

![ReDoc - DELETE response 422](imagenes/25-redoc-delete-response-422.png)

#### Root — Health check

![ReDoc - Root health check](imagenes/26-redoc-root-health-check.png)

![ReDoc - Root response](imagenes/27-redoc-root-response.png)

---

### Pruebas funcionales recomendadas (Swagger — Try it out)

Para completar evidencia de **errores controlados**, ejecuta en http://127.0.0.1:8000/docs y guarda capturas adicionales si el instructor lo pide:

| Prueba | Resultado esperado |
|--------|-------------------|
| GET `/users/999` | 404 — Usuario no encontrado |
| POST con email `carlos@devicesystems.com` | 400 — Correo duplicado |
| POST con `"name": "Al"` | 422 — Validación |
| PATCH `/users/2` con `{}` | 400 — Sin campos |
| DELETE `/users/999` | 404 — Usuario no encontrado |

---

## Ejemplos de peticiones

### POST /users

```json
{
  "name": "María Fernanda",
  "email": "maria@devicesystems.com",
  "role": "support",
  "is_active": true
}
```

### PUT /users/2 (todos los campos obligatorios)

```json
{
  "name": "Laura Gómez Actualizada",
  "email": "laura@devicesystems.com",
  "role": "admin",
  "is_active": true
}
```

### PATCH /users/2 (solo un campo)

```json
{ "role": "support" }
```

---

## Reflexión final

La evolución de `device_systems` permitió comprender cómo una API REST crece desde operaciones básicas hacia una solución **profesional**: capas separadas, códigos HTTP explícitos, errores controlados y documentación automática.

- **PUT** reemplaza por completo el recurso; **PATCH** modifica solo lo enviado.
- **DELETE** con **204** indica éxito sin cuerpo de respuesta.
- **Swagger/ReDoc** facilitan probar y entregar evidencias sin Postman.
- **`Depends()`** centraliza validaciones (por ejemplo, que el usuario exista) y evita código duplicado en cada ruta.

---

## Rama de trabajo

```text
feature/GA1-EV08-crud-completo
```
