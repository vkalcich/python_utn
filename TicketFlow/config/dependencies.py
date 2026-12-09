from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from config.InMemoryUnitOfWork import InMemoryUnitOfWork
from config.SqlAlchemyUnitOfWork import SqlAlchemyUnitOfWork
from config.database import async_session_maker
from config.settings import (
    BANNER_MAX_BYTES, BANNERS_DIR, JWT_ALGORITHM, JWT_EXPIRE_MINUTES, JWT_SECRET, STORAGE,
)
from config.uow import AbstractUnitOfWork
from entities.Usuario import Usuario
from exceptions.DomainException import NoAutenticadoException, PermisoException
from repository.memory.MemoryStore import MemoryStore
from security.PasswordHasher import PasswordHasher
from security.TokenService import TokenService
from service.AuthService import AuthService
from service.EventoService import EventoService
from service.HealthService import HealthService
from service.UsuarioService import UsuarioService
from service.VentaService import VentaService
from storage.BannerStorage import BannerStorage, LocalBannerStorage

# Singletons de la aplicación
_memoryStore = MemoryStore()  # solo se usa en modo memoria
_bannerStorage = LocalBannerStorage(BANNERS_DIR)
_hasher = PasswordHasher()
_tokenService = TokenService(JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRE_MINUTES)

# Lee el header "Authorization: Bearer <token>". auto_error=False para responder con nuestro propio 401.
_oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


# ---------- infraestructura ----------

def get_uow() -> AbstractUnitOfWork:
    if STORAGE == "memoria":
        return InMemoryUnitOfWork(_memoryStore)
    return SqlAlchemyUnitOfWork(async_session_maker)


def get_banner_storage() -> BannerStorage:
    return _bannerStorage


def get_token_service() -> TokenService:
    return _tokenService


UowDep = Annotated[AbstractUnitOfWork, Depends(get_uow)]
BannerStorageDep = Annotated[BannerStorage, Depends(get_banner_storage)]


# ---------- servicios ----------

def getEventoService(uow: UowDep, bannerStorage: BannerStorageDep) -> EventoService:
    return EventoService(uow, bannerStorage, BANNER_MAX_BYTES)


def getUsuarioService(uow: UowDep) -> UsuarioService:
    return UsuarioService(uow, _hasher)


def getVentaService(uow: UowDep) -> VentaService:
    return VentaService(uow)


def getHealthService(uow: UowDep) -> HealthService:
    return HealthService(uow, STORAGE)


def getAuthService(uow: UowDep, tokenService: Annotated[TokenService, Depends(get_token_service)]) -> AuthService:
    return AuthService(uow, _hasher, tokenService)


eventoServiceDep = Annotated[EventoService, Depends(getEventoService)]
usuarioServiceDep = Annotated[UsuarioService, Depends(getUsuarioService)]
ventaServiceDep = Annotated[VentaService, Depends(getVentaService)]
healthServiceDep = Annotated[HealthService, Depends(getHealthService)]
authServiceDep = Annotated[AuthService, Depends(getAuthService)]


# ---------- autenticación y roles ----------

async def getUsuarioActual(token: Annotated[str | None, Depends(_oauth2)], authService: authServiceDep) -> Usuario:
    if not token:
        raise NoAutenticadoException("Falta el token de acceso")
    return await authService.usuarioDelToken(token)


UsuarioActualDep = Annotated[Usuario, Depends(getUsuarioActual)]


def getOrganizador(usuario: UsuarioActualDep) -> Usuario:
    if not usuario.esOrganizador:
        raise PermisoException("Esta operación requiere rol Organizador")
    return usuario


def getCliente(usuario: UsuarioActualDep) -> Usuario:
    if not usuario.esCliente:
        raise PermisoException("Esta operación requiere rol Cliente")
    return usuario


OrganizadorDep = Annotated[Usuario, Depends(getOrganizador)]
ClienteDep = Annotated[Usuario, Depends(getCliente)]
