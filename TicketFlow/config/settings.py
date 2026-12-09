import os
from pathlib import Path

# Dónde se guardan los datos: "postgres" (por defecto desde la Parte 2) o "memoria"
STORAGE = os.getenv("STORAGE", "postgres").lower()

# Banners (imágenes promocionales)
BANNERS_DIR = Path(os.getenv("BANNERS_DIR", "uploads/banners"))
BANNERS_URL = "/static/banners"
BANNER_MAX_BYTES = int(os.getenv("BANNER_MAX_BYTES", 2 * 1024 * 1024))  # 2 MB

# JWT
# En producción JWT_SECRET se define SIEMPRE por variable de entorno (generar con: python -c "import secrets; print(secrets.token_urlsafe(64))")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-cambiar-en-produccion-0123456789abcdef")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", 60))
