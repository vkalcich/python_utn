"""Configuración de Gunicorn para producción.

Gunicorn administra los procesos (reinicia los que se caen, apagado ordenado)
y cada worker es un Uvicorn que atiende requests async.
Todo se puede ajustar con variables de entorno.
"""
import multiprocessing
import os

bind = f"0.0.0.0:{os.getenv('PORT', '8000')}"
worker_class = "uvicorn_worker.UvicornWorker"

# Por defecto (2 x CPU) + 1, con tope en 8 para no agotar las conexiones de Postgres
workers = int(os.getenv("WEB_CONCURRENCY", min(multiprocessing.cpu_count() * 2 + 1, 8)))

timeout = int(os.getenv("GUNICORN_TIMEOUT", "60"))
graceful_timeout = 30
keepalive = 5

# Reciclar workers cada tanto evita que una pérdida de memoria crezca sin límite
max_requests = 1000
max_requests_jitter = 100

accesslog = "-"
errorlog = "-"
loglevel = os.getenv("LOG_LEVEL", "info")
