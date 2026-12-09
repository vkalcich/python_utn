"""Configuración: validación al arrancar y adaptación de la URL de Render."""
import pytest
from pydantic import ValidationError

from config.settings import Settings

SECRETO = "x" * 32


def crear(**valores) -> Settings:
    # _env_file=None: que el .env de quien corre los tests no influya
    return Settings(_env_file=None, **valores)


@pytest.mark.parametrize("url", [
    "postgres://u:p@host:5432/db",
    "postgresql://u:p@host:5432/db",
    "postgresql+asyncpg://u:p@host:5432/db",
])
def test_url_de_render_se_adapta_a_asyncpg(url):
    s = crear(STORAGE="postgres", DATABASE_URL=url, JWT_SECRET=SECRETO)
    assert s.databaseUrl == "postgresql+asyncpg://u:p@host:5432/db"


def test_postgres_sin_database_url_no_arranca(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValidationError, match="DATABASE_URL"):
        crear(STORAGE="postgres", JWT_SECRET=SECRETO)


def test_sin_jwt_secret_no_arranca(monkeypatch):
    monkeypatch.delenv("JWT_SECRET", raising=False)
    with pytest.raises(ValidationError, match="JWT_SECRET"):
        crear(STORAGE="memoria")


def test_jwt_secret_corto_no_arranca():
    with pytest.raises(ValidationError, match="at least 32"):
        crear(STORAGE="memoria", JWT_SECRET="corto")


def test_el_secreto_no_se_muestra():
    s = crear(STORAGE="memoria", JWT_SECRET=SECRETO)
    assert SECRETO not in repr(s)
    assert s.jwtSecret.get_secret_value() == SECRETO


def test_el_error_no_muestra_la_contrasenia_de_la_base(monkeypatch):
    monkeypatch.delenv("JWT_SECRET", raising=False)
    with pytest.raises(ValidationError) as error:
        crear(STORAGE="postgres", DATABASE_URL="postgresql://u:claveSecreta@host/db")
    assert "claveSecreta" not in str(error.value)
