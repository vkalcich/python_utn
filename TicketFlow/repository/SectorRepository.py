from typing import Protocol

from entities.Sector import Sector


class SectorRepository(Protocol):
    async def save(self, sector: Sector) -> Sector: ...
    async def update(self, sector: Sector) -> Sector: ...
    async def delete(self, sectorId: int) -> None: ...

    async def descontarStock(self, eventoId: int, sectorId: int, cantidad: int) -> bool:
        """Descuenta stock del sector de forma atómica solo si alcanza.
        Devuelve False si no había stock suficiente (no descuenta nada)."""
        ...
