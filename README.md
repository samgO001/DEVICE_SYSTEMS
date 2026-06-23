# device_systems API

API REST para la gestión de **usuarios**, **dispositivos tecnológicos** y **préstamos** del sistema **device_systems**, construida con **FastAPI**, **Pydantic v2**, **SQLAlchemy** y **Alembic**.

| Campo | Valor |
|-------|-------|
| **Actividad** | GA1-220501096-01-AA1-EV10 – FastAPI Avanzado: Migraciones con Alembic, Asociaciones de Modelos y Consultas con Joins |
| **Tema** | Migraciones de BD, relaciones entre modelos y consultas avanzadas |
| **Rama** | `feature/GA1-EV10-alembic-relaciones` |
| **Rama de entrega (unificar con main)** | `device_systems_alembic_relaciones` |
| **Versión API** | 4.0.0 |
| **Base de datos** | SQLite (`device_systems.db`) |
| **Migraciones** | Alembic (`alembic/versions/`) |

---

## Descripción de la actividad realizada

En esta evidencia se documenta la **evolución** de `device_systems` respecto a EV09. La API deja de gestionar solo usuarios y pasa a un sistema relacional completo con **dispositivos** y **préstamos**, versionando los cambios estructurales de la base de datos con **Alembic**.

Cambios principales:

- Configuración e inicialización de **Alembic** para migraciones controladas.
- Nuevos modelos ORM: `Device` y `Loan`, con **ForeignKey** e integridad referencial.
- Relaciones **One-to-Many** y **Many-to-One** entre `User`, `Device` y `Loan` con `relationship()` y `back_populates`.
- CRUD completo del recurso `/devices` con filtros avanzados.
- Gestión de préstamos en `/loans` (crear, devolver, consultar con joins).
- Consultas con `join()`, `where()`, `like()` / `ilike()`, `and_()` / `or_()`.
- Schemas Pydantic ampliados (`LoanDetailResponse` con datos relacionados).
- Manejo de errores y reglas de negocio (dispositivo no disponible, préstamo ya devuelto, etc.).
- Documentación Swagger/OpenAPI organizada por tags: **Users**, **Devices**, **Loans**.

---

## Relación de temas aplicados

| Tema | Aplicación en el proyecto |
|------|---------------------------|
| Alembic | Versionar cambios estructurales y aplicar migraciones con `revision`, `upgrade`, `history` |
| Asociaciones de modelos | `User` ↔ `Loan` ↔ `Device` con `ForeignKey()` y `relationship()` |
| One-to-Many / Many-to-One | Un usuario tiene muchos préstamos; un dispositivo aparece en varios préstamos históricos |
| Consultas con joins | Endpoints que combinan datos de usuario, dispositivo y préstamo |
| Filtros avanzados | Por nombre, correo, tipo de dispositivo, estado del préstamo o disponibilidad |
| Integridad referencial | Todo préstamo pertenece a un usuario y dispositivo existentes |

---

## Tecnologías utilizadas

| Tecnología | Uso |
|------------|-----|
| Python 3.10+ | Lenguaje base |
| FastAPI | Framework web y OpenAPI |
| Uvicorn | Servidor ASGI |
| SQLAlchemy 2.x | ORM, relaciones y consultas con joins |
| Alembic | Migraciones de base de datos |
| Pydantic v2 | Validación y serialización |
| SQLite | Base de datos relacional local |
| Git / GitHub | Control de versiones |

---

## Instalación y ejecución

### Instalar dependencias

```powershell
cd "c:\Users\Sena\Documents\Adso3144585\DEVICE_SYSTEMS"
py -m pip install -r requirements.txt
```

**Dependencias adicionales (EV10):** `alembic` agregado a `requirements.txt`.

### Configurar y aplicar migraciones con Alembic

```bash
# Inicializar Alembic (solo la primera vez, desde la raíz del proyecto)
alembic init alembic

# Generar migración automática a partir de los modelos
alembic revision --autogenerate -m "create devices and loans tables"

# Aplicar migraciones pendientes
alembic upgrade head

# Consultar historial de migraciones
alembic history
```

### Ejecutar el servidor

```bash
py -m uvicorn app.main:app --reload
```

| Recurso | URL |
|---------|-----|
| API base | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

**Archivo de BD:** `device_systems.db` (en la raíz del proyecto).

---

## Estructura del proyecto (EV10)

```
device_systems/
├── app/
│   ├── main.py
│   ├── database/
│   │   └── connection.py              # Engine, SessionLocal, Base, metadata
│   ├── models/
│   │   ├── user_model.py              # Modelo User + relación loans
│   │   ├── device_model.py            # Modelo Device + relación loans
│   │   └── loan_model.py              # Modelo Loan + FK user_id, device_id
│   ├── schemas/
│   │   ├── user_schema.py
│   │   ├── device_schema.py           # DeviceCreate, DeviceUpdate, DeviceResponse
│   │   └── loan_schema.py             # LoanCreate, LoanUpdate, LoanResponse, LoanDetailResponse
│   ├── routes/
│   │   ├── user_routes.py
│   │   ├── device_routes.py
│   │   └── loan_routes.py
│   ├── services/
│   │   ├── user_service.py
│   │   ├── device_service.py
│   │   └── loan_service.py
│   └── dependencies/
│       └── database_dependency.py     # get_db()
├── alembic/
│   ├── env.py                         # Configuración: URL BD + metadata
│   └── versions/                      # Migraciones generadas
├── alembic.ini
├── device_systems.db
├── imagenes/
├── requirements.txt
└── README.md
```

---

## Modelos SQLAlchemy y relaciones

### Tabla `users` (heredada de EV09)

| Campo | Tipo | Restricción |
|-------|------|-------------|
| `id` | Integer | Primary Key |
| `name` | String | Obligatorio |
| `email` | String | Único, obligatorio |
| `role` | String | Obligatorio |
| `is_active` | Boolean | default `True` |
| `created_at` | DateTime | Fecha de creación |

**Relación:** `loans = relationship("Loan", back_populates="user")`

### Tabla `devices`

| Campo | Tipo | Restricción |
|-------|------|-------------|
| `id` | Integer | Primary Key |
| `name` | String | Obligatorio |
| `serial_number` | String | Único, obligatorio |
| `device_type` | String | Obligatorio (`laptop`, `tablet`, `proyector`, `cámara`, `router`, `monitor`) |
| `brand` | String | Opcional |
| `is_available` | Boolean | default `True` |
| `created_at` | DateTime | Fecha de creación |

**Relación:** `loans = relationship("Loan", back_populates="device")`

### Tabla `loans`

| Campo | Tipo | Restricción |
|-------|------|-------------|
| `id` | Integer | Primary Key |
| `user_id` | Integer | Foreign Key → `users.id` |
| `device_id` | Integer | Foreign Key → `devices.id` |
| `loan_date` | DateTime | Fecha de préstamo |
| `return_date` | DateTime | Opcional |
| `status` | String | Obligatorio (`active`, `returned`, `overdue`) |

**Relaciones:**

```python
user = relationship("User", back_populates="loans")
device = relationship("Device", back_populates="loans")
```

### Diagrama de relaciones

```
User (1) ──────< (N) Loan (N) >────── (1) Device
  │                    │                    │
  id              user_id, device_id         id
```

---

## Tabla de endpoints

### Users (heredado de EV09)

| Método | Ruta | Descripción | Código éxito |
|--------|------|-------------|--------------|
| GET | `/users` | Listar usuarios (filtros + orden) | 200 |
| GET | `/users/{user_id}` | Consultar por ID | 200 |
| GET | `/users/{user_id}/loans` | Préstamos de un usuario (join) | 200 |
| POST | `/users` | Crear usuario | 201 |
| PUT | `/users/{user_id}` | Actualización completa | 200 |
| PATCH | `/users/{user_id}` | Actualización parcial | 200 |
| DELETE | `/users/{user_id}` | Eliminar usuario | 204 |

### Devices

| Método | Ruta | Descripción | Código éxito |
|--------|------|-------------|--------------|
| GET | `/devices` | Listar dispositivos (filtros) | 200 |
| GET | `/devices/{device_id}` | Consultar por ID | 200 |
| GET | `/devices/{device_id}/loans` | Historial de préstamos del dispositivo | 200 |
| POST | `/devices` | Crear dispositivo | 201 |
| PUT | `/devices/{device_id}` | Actualización completa | 200 |
| PATCH | `/devices/{device_id}` | Actualización parcial | 200 |
| DELETE | `/devices/{device_id}` | Eliminar dispositivo | 204 |

**Query parameters (GET /devices):**

| Parámetro | Ejemplo | Descripción |
|-----------|---------|-------------|
| `device_type` | `?device_type=laptop` | Filtrar por tipo |
| `is_available` | `?is_available=true` | Filtrar por disponibilidad |
| `brand` | `?brand=lenovo` | Filtrar por marca |
| `search` | `?search=thinkpad` | Búsqueda parcial en nombre |

### Loans

| Método | Ruta | Descripción | Código éxito |
|--------|------|-------------|--------------|
| GET | `/loans` | Listar préstamos (filtros) | 200 |
| GET | `/loans/details` | Préstamos con datos de usuario y dispositivo (join) | 200 |
| GET | `/loans/{loan_id}` | Consultar préstamo por ID | 200 |
| POST | `/loans` | Crear préstamo (valida disponibilidad) | 201 |
| PATCH | `/loans/{loan_id}/return` | Devolver dispositivo | 200 |

**Query parameters (GET /loans):**

| Parámetro | Ejemplo | Descripción |
|-----------|---------|-------------|
| `status` | `?status=active` | Filtrar por estado |
| `user_email` | `?user_email=aprendiz@sena.edu.co` | Filtrar por correo del usuario |
| `device_type` | `?device_type=laptop` | Filtrar por tipo de dispositivo |

---

## Reglas de negocio — préstamos

### POST /loans

1. Validar que el **usuario exista** → 404 si no.
2. Validar que el **dispositivo exista** → 404 si no.
3. Validar que el dispositivo esté **disponible** (`is_available=True`) → 409 si no.
4. Crear el préstamo con `status=active`.
5. Cambiar `is_available` del dispositivo a `False`.

### PATCH /loans/{loan_id}/return

1. Validar que el **préstamo exista** → 404 si no.
2. Validar que no esté ya **devuelto** → 409 si `status=returned`.
3. Marcar préstamo como `returned` y asignar `return_date`.
4. Cambiar `is_available` del dispositivo a `True`.

---

## Ejemplo de respuesta con join (LoanDetailResponse)

```json
{
  "loan_id": 1,
  "status": "active",
  "loan_date": "2026-06-23T10:00:00",
  "return_date": null,
  "user": {
    "id": 1,
    "name": "Ana Pérez",
    "email": "ana@sena.edu.co"
  },
  "device": {
    "id": 3,
    "name": "Laptop Lenovo ThinkPad",
    "serial_number": "LEN-2024-001",
    "device_type": "laptop"
  }
}
```

---

## Códigos de estado HTTP

| Situación | Código |
|-----------|--------|
| Consulta / actualización / devolución exitosa | 200 OK |
| Usuario, dispositivo o préstamo creado | 201 Created |
| Eliminación exitosa | 204 No Content |
| Recurso no encontrado (usuario, dispositivo, préstamo) | 404 Not Found |
| Número de serie duplicado, filtros inválidos | 400 Bad Request |
| Dispositivo no disponible, préstamo ya devuelto | 409 Conflict |
| Validación Pydantic | 422 Unprocessable Entity |

---

## Configuración de Alembic

Archivos clave:

| Archivo | Propósito |
|---------|-----------|
| `alembic.ini` | URL de conexión a la base de datos |
| `alembic/env.py` | Importa `Base.metadata` y modelos de `app/models/` |
| `alembic/versions/*.py` | Scripts de migración generados |

Comandos de evidencia:

```bash
alembic init alembic
alembic revision --autogenerate -m "create devices and loans tables"
alembic upgrade head
alembic history
```

---

## Pruebas funcionales mínimas

| # | Escenario | Resultado esperado |
|---|-----------|-------------------|
| 1 | Ejecutar migraciones con Alembic | Tablas `users`, `devices`, `loans` creadas |
| 2 | Crear usuario (POST `/users`) | 201 Created |
| 3 | Crear dispositivo (POST `/devices`) | 201 Created |
| 4 | Crear préstamo (POST `/loans`) | 201; dispositivo `is_available=false` |
| 5 | Prestar dispositivo no disponible | 409 Conflict |
| 6 | Listar préstamos con join (GET `/loans/details`) | 200 con user + device |
| 7 | Filtrar préstamos por estado (`?status=active`) | 200 filtrado |
| 8 | Filtrar por tipo de dispositivo (`?device_type=laptop`) | 200 filtrado |
| 9 | Consultar préstamos de un usuario (`GET /users/{id}/loans`) | 200 |
| 10 | Devolver dispositivo (`PATCH /loans/{id}/return`) | 200; status=returned |
| 11 | Verificar dispositivo disponible de nuevo | GET device → `is_available=true` |
| 12 | Historial de préstamos del dispositivo (`GET /devices/{id}/loans`) | 200 |

---

## Evolución EV09 → EV10

| EV09 | EV10 |
|------|------|
| Solo recurso `/users` | Recursos `/users`, `/devices`, `/loans` |
| Tabla creada con `create_all()` | Migraciones versionadas con **Alembic** |
| Sin relaciones entre modelos | `User` ↔ `Loan` ↔ `Device` con FK y `relationship()` |
| Consultas simples sobre una tabla | Consultas con **joins** y filtros avanzados |
| Versión 3.0.0 | Versión **4.0.0** |

---

## Evidencias de aprendizaje

Capturas en la carpeta **`imagenes/ev10/`**.

### Alembic — migraciones

`alembic init` ya estaba configurado; la captura muestra que la carpeta `alembic/` existe.

![Alembic init](imagenes/ev10/40-alembic-init.png)

Generación automática de la migración:

![Alembic revision autogenerate](imagenes/ev10/41-alembic-revision.png)

Aplicación de la migración:

![Alembic upgrade head](imagenes/ev10/42-alembic-upgrade.png)

Historial de migraciones:

![Alembic history](imagenes/ev10/42b-alembic-history.png)

### Swagger UI — documentación OpenAPI v4.0.0

Tag **Users**:

![Swagger Users](imagenes/ev10/44-swagger-users.png)

Tag **Devices**:

![Swagger Devices](imagenes/ev10/44-swagger-devices.png)

Tag **Loans**:

![Swagger Loans](imagenes/ev10/44-swagger-loans.png)

Schemas Pydantic (Device, Loan, User):

![Swagger Schemas 1](imagenes/ev10/44-swagger-schemas-1.png)

![Swagger Schemas 2](imagenes/ev10/44-swagger-schemas-2.png)

### Pruebas funcionales en Swagger

**POST /users** — Crear usuario:

![POST /users](imagenes/ev10/45-crear-usuario.png)

**POST /devices** — Crear dispositivo:

![POST /devices](imagenes/ev10/46-crear-dispositivo.png)

**POST /loans** — Crear préstamo:

![POST /loans](imagenes/ev10/47-crear-prestamo.png)

### Resumen de evidencias EV10

| # | Archivo | Estado |
|---|---------|--------|
| 40 | `40-alembic-init.png` | ✅ |
| 41 | `41-alembic-revision.png` | ✅ |
| 42 | `42-alembic-upgrade.png` | ✅ |
| 42b | `42b-alembic-history.png` | ✅ |
| 44 | Swagger (users, devices, loans, schemas) | ✅ |
| 45 | `45-crear-usuario.png` | ✅ |
| 46 | `46-crear-dispositivo.png` | ✅ |
| 47 | `47-crear-prestamo.png` | ✅ |

### EV09 y anteriores — referencia

Ver capturas `01`–`34` en `imagenes/` (documentación de actividades previas).

---

## Reflexión final

Esta actividad permitió comprender cómo **evolucionar** una API REST desde un CRUD con una sola tabla hacia un sistema con **relaciones**, **integridad referencial** y **consultas más potentes**.

- **Alembic** permite versionar cambios estructurales de la BD de forma controlada, sin perder datos ni recrear tablas manualmente.
- Las **relaciones SQLAlchemy** (`ForeignKey`, `relationship`, `back_populates`) modelan la realidad del negocio: un usuario puede tener muchos préstamos y un dispositivo puede aparecer en varios registros históricos.
- Las **consultas con joins** combinan información de varias tablas en una sola respuesta, evitando múltiples peticiones al cliente.
- Los **filtros avanzados** (`where`, `like`, `and_`, `or_`) hacen la API flexible para búsquedas reales.
- Separar **reglas de negocio** (disponibilidad del dispositivo, estado del préstamo) en la capa de servicios mantiene la API consistente y predecible.

El modelado relacional en APIs REST es fundamental para sistemas backend profesionales donde los datos están interconectados y deben consultarse de forma eficiente y segura.

---

## Rama de trabajo

```text
feature/GA1-EV10-alembic-relaciones
```

Rama de entrega para unificar con `main` (según guía de la actividad):

```text
device_systems_alembic_relaciones
```

**Material de apoyo:** [Guía de aprendizaje – Material de apoyo](https://educated-show-144.notion.site/Guia-de-aprendizaje-Material-de-apoyo-2414671e02a180eebe92d827e2f7c8d1)
