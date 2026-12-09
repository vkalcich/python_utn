from traceback import TracebackException
from typing import Protocol, Self

from repository.EventoRepository import EventoRepository
from repository.SectorRepository import SectorRepository
from repository.UsuarioRepository import UsuarioRepository
from repository.VentaRepository import VentaRepository


class AbstractUnitOfWork(Protocol):
    eventoRepository: EventoRepository
    sectorRepository: SectorRepository
    usuarioRepository: UsuarioRepository
    ventaRepository: VentaRepository

    async def __aenter__(self) -> Self: ...
    async def __aexit__(self, exc_type: type[BaseException], exc_val: BaseException | None,
                        exc_tb: TracebackException) -> None: ...
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...
    async def ping(self) -> bool: ...
