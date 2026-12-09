# TicketFlow API

Plataforma de creación de eventos y venta de entradas. Hecha con FastAPI, SQLAlchemy (async), PostgreSQL, Alembic y autenticación JWT.

- **Documentación interactiva (Swagger):** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **Health check:** `GET /api/v1/health`

---

## 1. Despliegue con Docker Compose (recomendado)

### Requisitos
- Docker 24 o más nuevo, con Docker Compose v2 (`docker compose version`).

### Servicios

| Servicio  | Imagen                 | Qué hace                                                                 | Puerto publicado |
|-----------|------------------------|--------------------------------------------------------------------------|------------------|
| `db`      | `postgres:17-alpine`   | Base de datos. Guarda los datos en el volumen `db-data`.                 | ninguno (solo red interna) |
| `cache`   | `redis:7-alpine`       | Caché. Sin persistencia, máximo 128 MB, descarta lo menos usado (LRU).   | ninguno |
| `migrate` | `ticketflow-api`       | Corre `alembic upgrade head` una vez y termina.                          | — |
| `api`     | `ticketflow-api`       | La API: Gunicorn con workers Uvicorn.                                    | `8000` (`API_PORT`) |

El orden de arranque lo maneja Compose con *healthchecks*:

```
db (healthy) ──► migrate (terminó OK) ──► api
cache (healthy) ──────────────────────────┘
```

Si una migración falla, la API no arranca. Así nunca corre contra un esquema viejo.

### Pasos

```bash
cd TicketFlow

# 1. Configuración
cp .env.example .env
#    Editar .env: completar POSTGRES_PASSWORD y JWT_SECRET.
#    Para generar el secreto:
python -c "import secrets; print(secrets.token_urlsafe(64))"

# 2. Construir y levantar (espera hasta que todo esté healthy)
docker compose up -d --build --wait

# 3. Verificar
curl http://localhost:8000/api/v1/health
# {"status":"ok","storage":"postgres","database":"ok"}
```

Si falta `JWT_SECRET` o `POSTGRES_PASSWORD`, Compose no arranca y avisa qué variable falta.

### Operación

| Acción | Comando |
|---|---|
| Ver logs de la API | `docker compose logs -f api` |
| Estado de los servicios | `docker compose ps -a` |
| Actualizar después de cambiar el código | `docker compose up -d --build --wait` (también corre las migraciones nuevas) |
| Correr las migraciones a mano | `docker compose run --rm migrate` |
| Consola SQL | `docker compose exec db psql -U ticketflow ticketflow` |
| Backup de la base | `docker compose exec db pg_dump -U ticketflow ticketflow > backup.sql` |
| Restaurar un backup | `docker compose exec -T db psql -U ticketflow ticketflow < backup.sql` |
| Apagar (conserva los datos) | `docker compose down` |
| Apagar y **borrar los datos** | `docker compose down -v` |

### Variables de entorno

| Variable | Default | Descripción |
|---|---|---|
| `POSTGRES_USER` | `ticketflow` | Usuario de Postgres. |
| `POSTGRES_PASSWORD` | **obligatoria** | Clave de Postgres. Evitar `@ : / ?`, porque va dentro de la URL de conexión. |
| `POSTGRES_DB` | `ticketflow` | Nombre de la base. |
| `JWT_SECRET` | **obligatoria** | Clave con la que se firman los tokens. Si cambia, todos los tokens emitidos dejan de valer. |
| `JWT_EXPIRE_MINUTES` | `60` | Vida del token. |
| `API_PORT` | `8000` | Puerto del host donde se publica la API. |
| `WEB_CONCURRENCY` | `4` | Cantidad de workers de Gunicorn. |
| `BANNER_MAX_BYTES` | `2097152` (2 MB) | Tamaño máximo de un banner. |
| `LOG_LEVEL` | `info` | Nivel de log de Gunicorn. |

### Decisiones de la imagen y el servidor

- **Gunicorn + Uvicorn.** Gunicorn es el administrador de procesos: levanta N workers, reinicia el que se cae y apaga en orden con `SIGTERM`. Cada worker es un Uvicorn (`uvicorn_worker.UvicornWorker`) que atiende las requests async. La configuración está en `gunicorn.conf.py`.
- **Cantidad de workers.** Por defecto es `2 × CPU + 1`, con tope en 8. Cada worker tiene su propio pool de conexiones a Postgres (hasta 15), así que conviene mantener `workers × 15` por debajo de `max_connections` de Postgres (100 por defecto).
- **La concurrencia entre workers es segura.** El control de stock no depende de la memoria del proceso: lo resuelve un `UPDATE ... WHERE stock >= n` atómico en la base. Por eso se pueden sumar workers o réplicas sin riesgo de sobreventa.
- **Imagen *multi-stage*.** En la primera etapa `uv` instala las dependencias exactas de `uv.lock`. La imagen final solo lleva Python y el `.venv`, sin `uv` ni herramientas de compilación (unos 280 MB).
- **Usuario sin privilegios.** El contenedor corre como el usuario `app` (uid 1000), no como root.
- **Healthcheck.** La imagen consulta `/api/v1/health`, que también prueba la conexión a la base. Si la base se cae, la API pasa a `unhealthy`.
- **Banners.** Se guardan en el volumen `banners`, así que sobreviven a reinicios y redeploys, y todos los workers ven los mismos archivos. Con varias máquinas habría que moverlos a un almacenamiento de objetos (S3 o similar), implementando otra versión de `BannerStorage`.
- **Ningún puerto publicado para la base ni la caché.** Solo la API las alcanza, por la red interna de Compose.
- **Redis** ya está levantado y su URL se le pasa a la API (`REDIS_URL`), pero **la API todavía no lo usa**. Queda listo para cuando se agregue la caché de búsquedas.

### Producción: puntos a revisar
- Poner un proxy inverso (Nginx, Traefik o el balanceador del proveedor) delante de la API, para terminar HTTPS. Los tokens JWT viajan en un header y no deben circular sin cifrar.
- Guardar `.env` fuera del repositorio. Ya está ignorado por git.
- Programar backups periódicos con `pg_dump` del volumen `db-data`.

---

## 2. Desarrollo local (sin Docker para la API)

Requisitos: [uv](https://docs.astral.sh/uv/) y un Postgres accesible.

```bash
cd TicketFlow
uv sync                                   # instala dependencias, incluidas las de dev

# Conexión a la base (default: postgresql+asyncpg://root:admin@localhost/ticketflow)
export DATABASE_URL="postgresql+asyncpg://usuario:clave@localhost/ticketflow"

uv run alembic upgrade head               # crea o actualiza las tablas
uv run fastapi dev main.py                # servidor con recarga automática en :8000
```

Para probar sin base de datos, con los datos en memoria:

```bash
STORAGE=memoria uv run fastapi dev main.py
```

> En Windows, Gunicorn no funciona porque requiere Unix. Localmente se usa `fastapi dev` o `uvicorn main:app`, y Gunicorn queda para el contenedor.

---

## 3. Tests

```bash
uv run pytest            # todos los tests
uv run pytest tests/unit
uv run pytest tests/integration
```

- **Unitarios** (`tests/unit`): cubren el dominio (entidades) y los servicios, usando repositorios en memoria. No necesitan base ni Docker.
- **De integración** (`tests/integration/test_auth_api.py`): prueban la capa de controllers con `TestClient`. Recorren la app real por HTTP (routing, validación, JWT, permisos por rol, manejo de errores) con la persistencia en memoria.

---

## 4. Uso rápido de la API

1. Registrarse: `POST /api/v1/usuarios/` con `nombre`, `apellido`, `email`, `password` y `rol` (`Organizador` o `Cliente`).
2. Iniciar sesión: `POST /api/v1/auth/login` (formulario con `username` = email y `password`). Devuelve un `access_token`.
3. Mandar el token en cada request protegida: `Authorization: Bearer <token>`.
   En Swagger se hace con el botón **Authorize**: se carga el email y la contraseña, y Swagger pide el token solo.

| Quién | Puede |
|---|---|
| Cualquiera | health, registrarse, login, buscar y ver eventos, ver los eventos de un organizador |
| Usuario logueado | ver usuarios, modificar o borrar su propio usuario |
| Organizador | ABM de sus eventos, banners, sectores, historial de ventas de sus eventos |
| Cliente | comprar entradas, ver su historial (`GET /api/v1/usuarios/me/entradas`) |
