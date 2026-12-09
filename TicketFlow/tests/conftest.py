import os

# La configuración se valida al importar la app: los tests usan valores propios,
# independientes del .env y del entorno de quien los corre. Va antes de cualquier import de la app.
os.environ["STORAGE"] = "memoria"
os.environ["JWT_SECRET"] = "secreto-solo-para-tests-no-usar-en-produccion-0123456789"
os.environ.pop("DATABASE_URL", None)

from datetime import datetime, timedelta

import pytest

from config.InMemoryUnitOfWork import InMemoryUnitOfWork
from entities.Evento import Evento
from entities.Sector import Sector
from entities.Usuario import Usuario
from enums.CategoriaEnum import Categoria
from enums.RolEnum import Rol
from repository.memory.MemoryStore import MemoryStore
from security.PasswordHasher import PasswordHasher
from security.TokenService import TokenService
from service.AuthService import AuthService
from service.EventoService import EventoService
from service.UsuarioService import UsuarioService
from storage.BannerStorage import MemoryBannerStorage

BANNER_MAX_BYTES = 1024  # límite chico para poder testear archivos "grandes"


@pytest.fixture
def uow() -> InMemoryUnitOfWork:
    """Unit of Work en memoria, nueva para cada test."""
    return InMemoryUnitOfWork(MemoryStore())


@pytest.fixture
def bannerStorage() -> MemoryBannerStorage:
    return MemoryBannerStorage()


@pytest.fixture
def eventoService(uow, bannerStorage) -> EventoService:
    return EventoService(uow, bannerStorage, BANNER_MAX_BYTES)


@pytest.fixture(scope="session")
def hasher() -> PasswordHasher:
    return PasswordHasher()


@pytest.fixture
def tokenService() -> TokenService:
    return TokenService("secreto-de-test-con-largo-suficiente-para-hs256", "HS256", 60)


@pytest.fixture
def usuarioService(uow, hasher) -> UsuarioService:
    return UsuarioService(uow, hasher)


@pytest.fixture
def authService(uow, hasher, tokenService) -> AuthService:
    return AuthService(uow, hasher, tokenService)


@pytest.fixture
def fechaFutura() -> datetime:
    return datetime.now() + timedelta(days=30)


@pytest.fixture
async def cliente(uow) -> Usuario:
    return await uow.usuarioRepository.save(
        Usuario(nombre="Ana", apellido="Pérez", email="ana@mail.com", rol=Rol.CLIENTE)
    )


@pytest.fixture
async def organizador(uow) -> Usuario:
    return await uow.usuarioRepository.save(
        Usuario(nombre="Juan", apellido="Gómez", email="juan@mail.com", rol=Rol.ORGANIZADOR)
    )


@pytest.fixture
async def otroOrganizador(uow) -> Usuario:
    return await uow.usuarioRepository.save(
        Usuario(nombre="Laura", apellido="Díaz", email="laura@mail.com", rol=Rol.ORGANIZADOR)
    )


@pytest.fixture
async def evento(uow, organizador, fechaFutura) -> Evento:
    """Evento con dos sectores: Campo (5 entradas a $1000) y VIP (2 entradas a $5000)."""
    return await uow.eventoRepository.save(
        Evento.crear(
            nombre="Soda Stereo",
            descripcion="Show en vivo",
            categoria=Categoria.MUSICA,
            fecha=fechaFutura,
            organizadorId=organizador.id,
            sectores=[
                Sector.crear(nombre="Campo", precio=1000, capacidad=5),
                Sector.crear(nombre="VIP", precio=5000, capacidad=2),
            ],
        )
    )


@pytest.fixture
def campo(evento) -> Sector:
    return evento.sectores[0]


@pytest.fixture
def vip(evento) -> Sector:
    return evento.sectores[1]
