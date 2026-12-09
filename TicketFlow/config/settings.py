"""Configuración de la aplicación.

Se toma de las variables de entorno y, si no están, del archivo .env (las variables
del entorno real tienen prioridad: así funcionan Docker, Render y CI).
Todo se valida al arrancar: si falta algo obligatorio o un valor es inválido, la
aplicación no levanta (fail fast). No hay secretos con valores por defecto.
"""
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BANNERS_URL = "/static/banners"
JWT_ALGORITHM = "HS256"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",          # el .env también tiene variables de docker compose
        populate_by_name=True,   # permite Settings(jwtSecret=...) en los tests
        hide_input_in_errors=True,  # si falla la validación, no imprime los valores (DATABASE_URL tiene la contraseña)
    )

    # Dónde se guardan los datos: "postgres" o "memoria"
    storage: Literal["postgres", "memoria"] = Field("postgres", alias="STORAGE")

    # Obligatoria si storage=postgres. Acepta el formato de Render (postgresql://...).
    databaseUrl: str | None = Field(None, alias="DATABASE_URL")

    # Obligatorio. SecretStr: no aparece en logs ni en repr(settings).
    # Mínimo 32 caracteres (256 bits) para HS256.
    # Generar con: python -c "import secrets; print(secrets.token_urlsafe(64))"
    jwtSecret: SecretStr = Field(alias="JWT_SECRET", min_length=32)
    jwtExpireMinutes: int = Field(60, alias="JWT_EXPIRE_MINUTES", gt=0)

    # Banners (imágenes promocionales)
    bannersDir: Path = Field(Path("uploads/banners"), alias="BANNERS_DIR")
    bannerMaxBytes: int = Field(2 * 1024 * 1024, alias="BANNER_MAX_BYTES", gt=0)  # 2 MB

    @field_validator("storage", mode="before")
    @classmethod
    def normalizarStorage(cls, valor: str) -> str:
        return valor.lower() if isinstance(valor, str) else valor

    @field_validator("databaseUrl")
    @classmethod
    def normalizarUrlAsyncpg(cls, valor: str | None) -> str | None:
        """Render y otros proveedores entregan postgres:// o postgresql://;
        SQLAlchemy async necesita el driver asyncpg explícito."""
        if valor is None:
            return None
        for prefijo in ("postgres://", "postgresql://"):
            if valor.startswith(prefijo):
                return "postgresql+asyncpg://" + valor.removeprefix(prefijo)
        return valor

    @model_validator(mode="after")
    def validarBase(self) -> Self:
        if self.storage == "postgres" and not self.databaseUrl:
            raise ValueError("DATABASE_URL es obligatoria cuando STORAGE=postgres")
        return self


settings = Settings()  # se valida una sola vez, al importar
