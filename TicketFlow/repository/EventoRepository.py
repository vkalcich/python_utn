from typing import Protocol

from entities.Busqueda import FiltroEventos, Pagina
from entities.Evento import Evento


class EventoRepository(Protocol):
    async def buscar(self, filtro: FiltroEventos) -> Pagina[Evento]:
        """Eventos que cumplen el filtro, ordenados y paginados."""
        ...

    async def getById(self, eventoId: int) -> Evento | None: ...
    async def getByIds(self, eventoIds: set[int]) -> list[Evento]: ...

    async def save(self, evento: Evento) -> Evento:
        """Guarda un evento nuevo junto con sus sectores."""
        ...

    async def update(self, evento: Evento) -> Evento:
        """Actualiza los datos generales (nombre, descripción, categoría, fecha, banner).
        Los sectores van por SectorRepository."""
        ...

    async def delete(self, eventoId: int) -> None: ...
