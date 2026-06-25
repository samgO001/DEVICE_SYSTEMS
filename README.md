# device_systems API

API REST **segura** para la gestión de **usuarios**, **dispositivos tecnológicos** y **préstamos** del sistema **device_systems**, construida con **FastAPI**, **Pydantic v2**, **SQLAlchemy**, **Alembic**, **OAuth2/JWT**, **passlib** y **slowapi**.

| Campo | Valor |
|-------|-------|
| **Actividad** | GA1-220501096-01-AA1-EV11 – FastAPI Seguridad: Autenticación, Middleware, CORS, Rate Limiting y Validación Avanzada |
| **Tema** | Seguridad REST, OAuth2, JWT, roles, middleware, CORS y rate limiting |
| **Rama de entrega (unificar con main)** | `device_systems_security` |
| **Versión API** | 3.0.0 |
| **Base de datos** | SQLite (`device_systems.db`) |
| **Migraciones** | Alembic (`alembic/versions/`) |

---

## Descripción de la actividad realizada

En esta evidencia se **evoluciona** `device_systems` respecto a EV10, agregando una capa de seguridad profesional sobre la API relacional existente. La funcionalidad de usuarios, dispositivos y préstamos se conserva, pero ahora está **protegida por autenticación, autorización por roles, validaciones avanzadas y controles de abuso**.

Cambios principales:

- Autenticación **OAuth2 + JWT** con endpoints `/auth/register`, `/auth/login` y `/auth/me`.
- Hash seguro de contraseñas con **passlib (bcrypt)** — ninguna contraseña se guarda en texto plano.
- Protección de rutas mediante dependencias: `get_current_user`, `get_current_active_user`, `require_admin`, `require_admin_or_support`.
- Validaciones avanzadas con **Pydantic v2** (`Field`, `field_validator`, `ConfigDict`).
- **Middleware personalizado** con trazabilidad (`X-Request-ID`, `X-Process-Time`, `X-App-Name`).
- Configuración **CORS** para clientes frontend locales.
- **Rate limiting** con slowapi en endpoints sensibles.
- Migración Alembic para el campo `hashed_password` en la tabla `users`.
- Documentación Swagger/OpenAPI v3.0.0 con esquema OAuth2 y tags organizados.

---

## Relación de temas aplicados

| Tema | Aplicación en el proyecto |
|------|---------------------------|
| Pydantic v2 | `Field()`, `field_validator`, `ConfigDict(from_attributes=True)` en schemas de auth y respuesta |
| Middleware | `RequestMiddleware`: tiempo de respuesta, cabeceras globales, correlation ID y logging |
| CORS | `CORSMiddleware` con orígenes locales y `allow_credentials=True` |
| Hash con passlib | `get_password_hash()` / `verify_password()` en `app/auth/security.py` |
| OAuth2 + JWT | Login con `OAuth2PasswordRequestForm`, tokens HS256, protección con `OAuth2PasswordBearer` |
| Rate limiting | slowapi: login 5/min, register 3/min, GET /users 30/min, POST /loans 10/min |
| Seguridad REST | Roles (`admin`, `support`, `user`), códigos 401/403/429, variables en `.env` |

---

## Tecnologías utilizadas

| Tecnología | Uso |
|------------|-----|
| Python 3.10+ | Lenguaje base |
| FastAPI | Framework web y OpenAPI |
| Uvicorn | Servidor ASGI |
| SQLAlchemy 2.x | ORM y consultas con joins |
| Alembic | Migraciones de base de datos |
| Pydantic v2 | Validación y serialización |
| passlib + bcrypt | Hash seguro de contraseñas |
| python-jose | Generación y validación de JWT |
| slowapi | Rate limiting por IP |
| SQLite | Base de datos relacional local |
| Git / GitHub | Control de versiones |

---

## Instalación y ejecución

### 1. Instalar dependencias

```powershell
cd "c:\Users\alexc\OneDrive\Documentos\Samuel\DEVICE_SYSTEMS"
py -m pip install -r requirements.txt
```

### 2. Configurar variables de entorno

Copiar `.env.example` a `.env` y ajustar valores:

```env
DATABASE_URL=sqlite:///./device_systems.db
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 3. Aplicar migraciones

```powershell
py -m alembic upgrade head
py -m alembic history
```

Migración de autenticación:

```powershell
py -m alembic revision --autogenerate -m "add authentication fields to users"
py -m alembic upgrade head
```

### 4. Ejecutar el servidor

```powershell
py -m uvicorn app.main:app --reload
```

| Recurso | URL |
|---------|-----|
| API base | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

**Usuarios de prueba (contraseña por defecto: `ChangeMe123*`):**

| Email | Rol |
|-------|-----|
| carlos@devicesystems.com | admin |
| laura@devicesystems.com | support |
| pedro@devicesystems.com | user |

---

## Estructura del proyecto (EV11)

```
device_systems/
├── app/
│   ├── main.py
│   ├── auth/
│   │   ├── auth_routes.py          # POST /register, /login, GET /me
│   │   ├── auth_service.py         # Lógica de registro y autenticación
│   │   └── security.py             # Hash, JWT create/decode
│   ├── database/
│   │   └── connection.py
│   ├── models/
│   │   ├── user_model.py           # + hashed_password, role, is_active
│   │   ├── device_model.py
│   │   └── loan_model.py
│   ├── schemas/
│   │   ├── user_schema.py
│   │   ├── device_schema.py
│   │   ├── loan_schema.py
│   │   └── auth_schema.py          # UserRegister, Token, TokenData
│   ├── routes/
│   │   ├── user_routes.py
│   │   ├── device_routes.py
│   │   └── loan_routes.py
│   ├── services/
│   │   ├── user_service.py
│   │   ├── device_service.py
│   │   └── loan_service.py
│   ├── dependencies/
│   │   ├── database_dependency.py
│   │   ├── auth_dependency.py      # OAuth2, roles
│   │   └── rate_limiter.py
│   └── middlewares/
│       └── request_middleware.py   # X-Request-ID, X-Process-Time
├── alembic/
│   └── versions/
│       └── 81352877db7e_add_authentication_fields_to_users.py
├── .env
├── .env.example
├── alembic.ini
├── requirements.txt
└── README.md
```

Captura de la estructura del proyecto en VS Code:

![Estructura del proyecto EV11](imagenes/ev11/01-estructura-proyecto.png)

---

## Modelo User actualizado

| Campo | Tipo | Restricción |
|-------|------|-------------|
| `id` | Integer | Primary Key |
| `name` | String | Obligatorio |
| `email` | String | Único, obligatorio |
| `role` | String | `admin` \| `support` \| `user` |
| `hashed_password` | String | Obligatorio — **nunca se expone en respuestas** |
| `is_active` | Boolean | default `True` |
| `created_at` | DateTime | Fecha de creación |

---

## Autenticación OAuth2 + JWT

### POST /auth/register

Registra un usuario con contraseña segura (validada por Pydantic v2):

- Mínimo 8 caracteres, mayúscula, minúscula, número, sin espacios.
- Email único.
- Rol permitido: `admin`, `support`, `user`.

### POST /auth/login

Autentica con `username` (email) y `password` (form-urlencoded). Respuesta:

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### GET /auth/me

Requiere cabecera `Authorization: Bearer <token>`. Retorna el perfil sin `hashed_password`.

---

## Protección de rutas por rol

| Ruta | Protección requerida |
|------|---------------------|
| GET /users | Usuario autenticado |
| GET /users/{user_id} | Usuario autenticado |
| POST /devices | Admin o support |
| PUT /devices/{device_id} | Admin o support |
| DELETE /devices/{device_id} | Admin |
| POST /loans | Usuario autenticado |
| PATCH /loans/{loan_id}/return | Admin o support |
| GET /loans/details | Admin o support |

| Situación | Código HTTP |
|-----------|-------------|
| Token inválido o ausente | 401 Unauthorized |
| Rol sin permisos | 403 Forbidden |
| Límite de peticiones excedido | 429 Too Many Requests |

---

## CORS configurado

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### ¿Por qué no usar `allow_origins=["*"]` en producción con credenciales?

Cuando `allow_credentials=True`, el navegador envía cookies y cabeceras de autorización al origen permitido. Si se usa `"*"` como origen, **cualquier sitio web** podría hacer peticiones autenticadas a la API desde el navegador del usuario (ataques CSRF cross-origin). Por eso en producción se deben listar **explícitamente** los dominios del frontend autorizados (por ejemplo, `https://app.midominio.com`), nunca el comodín `"*"`.

---

## Middleware personalizado

El `RequestMiddleware` agrega en cada respuesta:

| Cabecera | Ejemplo | Propósito |
|----------|---------|-----------|
| `X-App-Name` | `device_systems` | Identificación de la API |
| `X-Process-Time` | `0.004215` | Tiempo de procesamiento en segundos |
| `X-Request-ID` | `8f42e9c1-...` | Trazabilidad / correlation ID |

También registra en consola: método, ruta, código de estado y tiempo.

---

## Rate limiting (slowapi)

| Endpoint | Límite |
|----------|--------|
| POST /auth/login | 5 solicitudes / minuto |
| POST /auth/register | 3 solicitudes / minuto |
| GET /users | 30 solicitudes / minuto |
| POST /loans | 10 solicitudes / minuto |

Al superar el límite, la API responde **429 Too Many Requests**.

**Prueba de rate limiting (PowerShell):**

```powershell
for ($i=1; $i -le 6; $i++) {
  try {
    Invoke-WebRequest -Uri "http://127.0.0.1:8000/auth/login" `
      -Method POST `
      -Body "username=carlos@devicesystems.com&password=ChangeMe123*" `
      -ContentType "application/x-www-form-urlencoded" -UseBasicParsing
    Write-Host "$i OK"
  } catch {
    Write-Host "$i FAIL $($_.Exception.Response.StatusCode.value__)"
  }
}
```

Resultado esperado: las primeras 5 peticiones responden 200; a partir de la 6.ª, **429**.

---

## Pruebas funcionales mínimas

| # | Escenario | Resultado esperado |
|---|-----------|-------------------|
| 1 | Registro de usuario (`POST /auth/register`) | 201 Created |
| 2 | Registro con contraseña débil | 422 Unprocessable Entity |
| 3 | Registro con email duplicado | 400 Bad Request |
| 4 | Login correcto (`POST /auth/login`) | 200 + `access_token` |
| 5 | Login con contraseña incorrecta | 401 Unauthorized |
| 6 | Consulta `/auth/me` con token válido | 200 + datos del usuario |
| 7 | Acceso a ruta protegida sin token | 401 Unauthorized |
| 8 | Acceso con token inválido | 401 Unauthorized |
| 9 | Acceso con rol sin permisos (ej. user DELETE /devices) | 403 Forbidden |
| 10 | Crear dispositivo con rol support/admin | 201 Created |
| 11 | Eliminar dispositivo con rol user | 403 Forbidden |
| 12 | Cabeceras del middleware en cualquier respuesta | X-App-Name, X-Process-Time, X-Request-ID |
| 13 | Rate limiting en `/auth/login` | 429 al superar 5/min |
| 14 | Swagger con OAuth2 | Botón Authorize + esquema Bearer |

---

## Evolución EV10 → EV11

| EV10 | EV11 |
|------|------|
| Endpoints públicos | Rutas protegidas con JWT |
| Sin contraseñas | Hash bcrypt con passlib |
| Sin roles en autorización | Autorización por rol (admin/support/user) |
| Sin rate limiting | slowapi en endpoints críticos |
| Sin middleware de trazabilidad | RequestMiddleware con cabeceras |
| Sin CORS explícito | CORSMiddleware para frontend local |
| Versión 4.0.0 | Versión **3.0.0** (seguridad) |

---

## Evidencias de aprendizaje

Capturas en la carpeta **`imagenes/ev11/`**.

### Estructura del proyecto

![Estructura del proyecto](imagenes/ev11/01-estructura-proyecto.png)

Se observan las carpetas `auth/`, `middlewares/`, `dependencies/auth_dependency.py`, `schemas/auth_schema.py` y la migración `81352877db7e_add_authentication_fields_to_users.py`.

### Swagger/OpenAPI — tags Auth y Users

Documentación v3.0.0 con botón **Authorize** y rutas protegidas (icono de candado en `/auth/me` y `/users`):

![Swagger Auth y Users](imagenes/ev11/02-swagger-auth-users.png)

### Swagger/OpenAPI — tags Devices y Loans

Todos los endpoints de dispositivos y préstamos requieren autenticación JWT:

![Swagger Devices y Loans](imagenes/ev11/03-swagger-devices-loans.png)

### Rutas protegidas y validaciones

Detalle de `PATCH` y `DELETE /devices/{device_id}` con candado de OAuth2 y validación Pydantic (`device_id` mínimo 1):

![Rutas protegidas en Swagger](imagenes/ev11/04-swagger-rutas-protegidas.png)

### Esquema OAuth2 en Swagger

Modal **Available authorizations** con flujo `OAuth2PasswordBearer`, token URL `/auth/login` y campos `username` / `password`:

![OAuth2 Authorize en Swagger](imagenes/ev11/05-swagger-oauth2-authorize.png)

### Resumen de evidencias EV11

| # | Archivo | Estado |
|---|---------|--------|
| 01 | `01-estructura-proyecto.png` | ✅ |
| 02 | `02-swagger-auth-users.png` | ✅ |
| 03 | `03-swagger-devices-loans.png` | ✅ |
| 04 | `04-swagger-rutas-protegidas.png` | ✅ |
| 05 | `05-swagger-oauth2-authorize.png` | ✅ |

> **Pendientes opcionales:** migración Alembic, registro/login, `/auth/me`, respuestas 401/403, cabeceras del middleware y rate limiting (429). Puedes agregarlas con los nombres sugeridos en `imagenes/ev11/README.md`.

---

## Reflexión final

La seguridad en APIs REST no es un complemento opcional: es un requisito fundamental cuando la API expone datos sensibles y se consume desde aplicaciones frontend.

- **Autenticación OAuth2 + JWT** permite identificar al usuario en cada petición sin mantener sesiones en el servidor.
- **Hash de contraseñas** garantiza que, aunque la base de datos sea comprometida, las contraseñas originales no puedan recuperarse.
- **Autorización por roles** limita las operaciones según el perfil del usuario, aplicando el principio de mínimo privilegio.
- **Rate limiting** protege contra abuso y ataques de fuerza bruta en login y registro.
- **Middleware y CORS** mejoran la trazabilidad y controlan qué clientes pueden consumir la API desde el navegador.
- **Validaciones Pydantic v2** rechazan datos inválidos antes de que lleguen a la lógica de negocio.

Implementar estas capas transforma una API funcional en una API **profesional, controlada y preparada para producción**.

---

## Rama de trabajo

Rama de entrega para unificar con `main` (según guía de la actividad):

```text
device_systems_security
```

**Material de apoyo:** [Guía de aprendizaje – Material de apoyo](https://educated-show-144.notion.site/Guia-de-aprendizaje-Material-de-apoyo-2414671e02a180eebe92d827e2f7c8d1)



Video EV11: https://drive.google.com/file/d/1kT2lTqIUIXnElXEQUkl36LgChniqK99z/view?usp=sharing