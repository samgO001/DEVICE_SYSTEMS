# device_systems API

API REST para la gestión de usuarios del sistema **device_systems**, construida con **FastAPI** y **Pydantic v2** como actividad integradora de SENA (GA1-220501096-01-AA1-EV07).

---

## Descripción

`device_systems` expone un conjunto de endpoints REST que permiten consultar, filtrar y registrar usuarios del sistema. Aplica validaciones automáticas con Pydantic, modelos de respuesta limpios y cabeceras HTTP personalizadas en cada respuesta.

---

## Instalación de dependencias

Abre **PowerShell** o **Terminal** en la carpeta del proyecto (`device_systems`).

### Windows — Git Bash (terminal de Cursor)

```bash
cd ~/OneDrive/Documentos/Samuel/device_systems

# Instalar dependencias (solo la primera vez)
py -m pip install -r requirements.txt

# Iniciar el servidor (deja esta terminal abierta)
py -m uvicorn app.main:app --reload
```

> En Git Bash **no** uses `.\venv\Scripts\activate` (es sintaxis de PowerShell). Si quieres el venv: `source venv/Scripts/activate`

### Windows — PowerShell

```powershell
cd "c:\Users\alexc\OneDrive\Documentos\Samuel\device_systems"
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload
```

> Si `uvicorn` no está en el PATH, siempre funciona: `py -m uvicorn app.main:app --reload`

### Linux / macOS

```bash
cd device_systems
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Dependencias (`requirements.txt`):** FastAPI, Uvicorn y Pydantic con validación de email.

---

## Ejecución del servidor

En la terminal del proyecto (Git Bash o PowerShell):

```bash
py -m uvicorn app.main:app --reload
```

Deberías ver algo como:

```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**No cierres esa terminal** mientras pruebas la API o tomas capturas.

| Recurso        | URL                          |
|----------------|------------------------------|
| API base       | http://127.0.0.1:8000        |
| Swagger UI     | http://127.0.0.1:8000/docs   |
| ReDoc          | http://127.0.0.1:8000/redoc  |

Para detener el servidor: `Ctrl + C` en la terminal.

---

## Estructura del proyecto

```
device_systems/
├── app/
│   ├── main.py              # Punto de entrada de la aplicación
│   ├── schemas/
│   │   └── user_schema.py   # Modelos Pydantic (entrada, DB, respuesta)
│   └── routes/
│       └── user_routes.py   # Endpoints del recurso /users
├── imagenes/                # Evidencias de la actividad (capturas)
├── requirements.txt
└── README.md
```

---

## Tabla de endpoints

| Método | Ruta               | Descripción                                   | Código éxito |
|--------|--------------------|-----------------------------------------------|--------------|
| GET    | `/`                | Health check                                  | 200          |
| GET    | `/users`           | Listar todos los usuarios                     | 200          |
| GET    | `/users?role=admin`| Filtrar usuarios por rol (Query Parameter)    | 200          |
| GET    | `/users?is_active=true` | Filtrar por estado activo/inactivo       | 200          |
| GET    | `/users/{user_id}` | Obtener usuario por ID (Path Parameter)       | 200          |
| POST   | `/users`           | Crear nuevo usuario                           | 201          |

---

## Cabeceras HTTP personalizadas

Todas las respuestas incluyen:

```
X-App-Name: device_systems
X-API-Version: 1.0
```

---

## Modelo de usuario

### Entrada (`UserCreate`) — body del POST

```json
{
  "name": "Ana Torres",
  "email": "ana.torres@devicesystems.com",
  "role": "admin",
  "is_active": true
}
```

**Validaciones:**
- `name`: obligatorio, mínimo 3 caracteres.
- `email`: formato válido (usa `EmailStr` de Pydantic).
- `role`: solo acepta `admin`, `support` o `user`.
- `is_active`: booleano, por defecto `true`.

### Respuesta (`UserResponse`)

```json
{
  "id": 5,
  "name": "Ana Torres",
  "email": "ana.torres@devicesystems.com",
  "role": "admin",
  "is_active": true
}
```

---

## Ejemplos de peticiones

### GET /users — Listar todos los usuarios

**Request:**
```
GET http://127.0.0.1:8000/users
```

**Response 200:**
```json
[
  { "id": 1, "name": "Carlos Mendoza", "email": "carlos@devicesystems.com", "role": "admin",   "is_active": true  },
  { "id": 2, "name": "Laura Gómez",    "email": "laura@devicesystems.com",  "role": "support", "is_active": true  },
  { "id": 3, "name": "Pedro Ruiz",     "email": "pedro@devicesystems.com",  "role": "user",    "is_active": false },
  { "id": 4, "name": "Diana López",    "email": "diana@devicesystems.com",  "role": "user",    "is_active": true  }
]
```

---

### GET /users?role=admin — Filtrar por rol

**Request:**
```
GET http://127.0.0.1:8000/users?role=admin
```

**Response 200:**
```json
[
  { "id": 1, "name": "Carlos Mendoza", "email": "carlos@devicesystems.com", "role": "admin", "is_active": true }
]
```

---

### GET /users?is_active=false — Filtrar usuarios inactivos

**Request:**
```
GET http://127.0.0.1:8000/users?is_active=false
```

**Response 200:**
```json
[
  { "id": 3, "name": "Pedro Ruiz", "email": "pedro@devicesystems.com", "role": "user", "is_active": false }
]
```

---

### GET /users/{user_id} — Obtener usuario por ID

**Request:**
```
GET http://127.0.0.1:8000/users/2
```

**Response 200:**
```json
{ "id": 2, "name": "Laura Gómez", "email": "laura@devicesystems.com", "role": "support", "is_active": true }
```

**Usuario no encontrado — Response 404:**
```json
{ "detail": "User with id=999 not found" }
```

---

### POST /users — Crear usuario

**Request:**
```
POST http://127.0.0.1:8000/users
Content-Type: application/json

{
  "name": "María Fernanda",
  "email": "maria@devicesystems.com",
  "role": "support",
  "is_active": true
}
```

**Response 201:**
```json
{ "id": 5, "name": "María Fernanda", "email": "maria@devicesystems.com", "role": "support", "is_active": true }
```

---

### Errores de validación

**Email duplicado — Response 409:**
```json
{ "detail": "A user with email 'carlos@devicesystems.com' already exists" }
```

**Nombre muy corto — Response 422:**
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "name"],
      "msg": "Value error, name must have at least 3 characters",
      "input": "Al"
    }
  ]
}
```

**Rol inválido — Response 422:**
```json
{
  "detail": [
    {
      "type": "enum",
      "loc": ["body", "role"],
      "msg": "Input should be 'admin', 'support' or 'user'"
    }
  ]
}
```

---

## Evidencias de aprendizaje

Todas las capturas están en la carpeta **`imagenes/`** del repositorio.

### Swagger UI — Documentación automática

Vista general de la API en `http://127.0.0.1:8000/docs` con los endpoints **Users** y **Root**.

![Swagger UI - device_systems API](imagenes/01-swagger-ui.png)

### GET /users — Listar usuarios y query parameters

Endpoint para listar usuarios. Permite filtrar por **`role`** (admin | support | user) y por **`is_active`** (booleano).

![GET /users - Query parameters](imagenes/02-get-users-endpoint.png)

### POST /users — Crear usuario

Endpoint para registrar usuarios. Valida el body con Pydantic y exige email único.

![POST /users - Create user](imagenes/03-post-users-endpoint.png)

### GET /users/{user_id} — Path parameter

Consulta un usuario por su ID usando **path parameter** `user_id`.

![GET /users/{user_id} - Path parameter](imagenes/04-get-user-by-id.png)

### GET / — Health check

Endpoint raíz que confirma que la API está en ejecución.

![GET / - Health check](imagenes/05-health-check.png)

### Schemas Pydantic — Modelos de datos

Modelos `UserCreate`, `UserInDB`, `UserResponse` y `RoleEnum` generados automáticamente en Swagger.

![Schemas Pydantic](imagenes/06-schemas-pydantic.png)

### Código fuente del proyecto

**`app/routes/user_routes.py`** — Endpoints GET/POST, filtros, cabeceras HTTP y base de datos en memoria.

![Código user_routes.py](imagenes/07-codigo-user-routes.png)

**`app/schemas/user_schema.py`** — Validaciones Pydantic v2 (`EmailStr`, `RoleEnum`, validador de `name`).

![Código user_schema.py](imagenes/08-codigo-user-schema.png)

**`app/main.py`** — Configuración de FastAPI e inclusión del router de usuarios.

![Código main.py](imagenes/09-codigo-main.png)

### Resumen de evidencias

| Archivo | Evidencia |
|---------|-----------|
| `01-swagger-ui.png` | Documentación Swagger UI |
| `02-get-users-endpoint.png` | GET /users + query parameters |
| `03-post-users-endpoint.png` | POST /users + validación body |
| `04-get-user-by-id.png` | GET /users/{user_id} + path parameter |
| `05-health-check.png` | API en ejecución |
| `06-schemas-pydantic.png` | Modelos Pydantic v2 |
| `07-codigo-user-routes.png` | Implementación de endpoints |
| `08-codigo-user-schema.png` | Validaciones de datos |
| `09-codigo-main.png` | Configuración del proyecto |

---

## Reflexión sobre FastAPI

FastAPI demostró ser un framework muy productivo para construir APIs REST. Algunos aprendizajes clave:

- **Pydantic v2** simplifica enormemente la validación de datos: al declarar el modelo, las validaciones se ejecutan automáticamente sin escribir código extra.
- **Swagger UI integrado** permite probar la API directamente en el navegador, lo que acelera el desarrollo y la detección de errores.
- **Los decoradores de rutas** (`@router.get`, `@router.post`) junto con los **type hints** de Python hacen que el código sea muy legible y expresivo.
- **`response_model`** es una herramienta poderosa para controlar qué datos se exponen al cliente, separando la representación interna del dato de la respuesta pública.
- El uso de **Path Parameters** y **Query Parameters** con tipos Python permite filtrar y consultar recursos de manera clara y segura.

FastAPI combina velocidad de desarrollo, rendimiento y documentación automática, siendo una excelente opción para proyectos backend modernos en Python.
