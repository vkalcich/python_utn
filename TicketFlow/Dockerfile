# syntax=docker/dockerfile:1

# ---------- Etapa 1: instalar dependencias con uv ----------
FROM python:3.14-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.12.23 /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Primero solo las dependencias: esta capa queda en caché mientras no cambie uv.lock
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

# ---------- Etapa 2: imagen final, sin uv ni caché de compilación ----------
FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

# Usuario sin privilegios para correr la API
RUN useradd --create-home --uid 1000 app

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY --chown=app:app . .
RUN mkdir -p uploads/banners && chown -R app:app uploads

USER app
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=4).status == 200 else 1)"

# Gunicorn administra los procesos; cada worker corre Uvicorn (ASGI).
# Con RUN_MIGRATIONS=true aplica las migraciones antes de arrancar (Render, plan free:
# no tiene pre-deploy). En docker compose no hace falta: lo hace el servicio "migrate".
# Si la migración falla, el contenedor no arranca.
CMD ["sh", "-c", "if [ \"$RUN_MIGRATIONS\" = \"true\" ]; then alembic upgrade head || exit 1; fi; exec gunicorn main:app -c gunicorn.conf.py"]
