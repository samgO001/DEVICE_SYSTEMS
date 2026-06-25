# Evidencias EV11 – Seguridad y Autenticación

Capturas de pantalla de la actividad **GA1-EV11 – FastAPI Seguridad**.

## Archivos incluidos

| Archivo | Descripción |
|---------|-------------|
| `01-estructura-proyecto.png` | Estructura del proyecto en VS Code (`auth/`, `middlewares/`, migración Alembic) |
| `02-swagger-auth-users.png` | Swagger v3.0.0 — tags **Auth** y **Users** con botón Authorize |
| `03-swagger-devices-loans.png` | Swagger — tags **Devices** y **Loans** con rutas protegidas |
| `04-swagger-rutas-protegidas.png` | Detalle PATCH/DELETE con candado OAuth2 y validación Pydantic |
| `05-swagger-oauth2-authorize.png` | Modal OAuth2PasswordBearer con token URL `/auth/login` |

## Evidencias adicionales sugeridas

1. `06-alembic-migration.png` — Migración Alembic aplicada (`upgrade head`).
2. `07-auth-register.png` — Registro de usuario exitoso.
3. `08-auth-login-token.png` — Login correcto con JWT generado.
4. `09-auth-me.png` — Consulta de `/auth/me` con token.
5. `10-sin-token-401.png` — Acceso a ruta protegida sin token.
6. `11-sin-permisos-403.png` — Eliminación de dispositivo con rol no permitido.
7. `12-middleware-headers.png` — Cabeceras `X-App-Name`, `X-Process-Time`, `X-Request-ID`.
8. `13-rate-limiting-429.png` — Error 429 por rate limiting en `/auth/login`.
