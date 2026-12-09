from traceback import TracebackException
from typing import Self

from repository.memory.EventoRepositoryMemory import EventoRepositoryMemory
from repository.memory.MemoryStore import MemoryStore
from repository.memory.SectorRepositoryMemory import SectorRepositoryMemory
from repository.memory.UsuarioRepositoryMemory import UsuarioRepositoryMemory
from repository.memory.VentaRepositoryMemory import VentaRepositoryMemory


class InMemoryUnitOfWork:
    """Unit of Work 'mock' que guarda todo en memoria (Parte 1 y tests unitarios).
    No hay transacciones reales: commit y rollback no hacen nada."""

    def __init__(self, store: MemoryStore) -> None:
        self.store = store
        self.eventoRepository = EventoRepositoryMemory(store)
        self.sectorRepository = SectorRepositoryMemory(store)
        self.usuarioRepository = UsuarioRepositoryMemory(store)
        self.ventaRepository = VentaRepositoryMemory(store)

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, exc_type: type[BaseException], exc_val: BaseException | None,
                        exc_tb: TracebackException) -> None:
        pass

    async def commit(self) -> None:
        pass

    async def rollback(self) -> None:
        pass

    async def ping(self) -> bool:
        return True
