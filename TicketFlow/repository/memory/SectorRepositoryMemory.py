from copy import deepcopy

from entities.Sector import Sector
from repository.memory.MemoryStore import MemoryStore


class SectorRepositoryMemory:
    """Los sectores viven dentro de cada evento del store."""

    def __init__(self, store: MemoryStore):
        self.store = store

    def _buscar(self, sectorId: int) -> Sector | None:
        for evento in self.store.eventos.values():
            for sector in evento.sectores:
                if sector.id == sectorId:
                    return sector
        return None

    async def save(self, sector: Sector) -> Sector:
        nuevo = deepcopy(sector)
        nuevo.id = self.store.nextId("sectores")
        self.store.eventos[nuevo.eventoId].sectores.append(nuevo)
        return deepcopy(nuevo)

    async def update(self, sector: Sector) -> Sector:
        guardado = self._buscar(sector.id)
        guardado.nombre = sector.nombre
        guardado.precio = sector.precio
        guardado.capacidad = sector.capacidad
        guardado.stock = sector.stock
        return deepcopy(guardado)

    async def delete(self, sectorId: int) -> None:
        for evento in self.store.eventos.values():
            evento.sectores = [s for s in evento.sectores if s.id != sectorId]

    async def descontarStock(self, eventoId: int, sectorId: int, cantidad: int) -> bool:
        # Sin 'await' entre la verificación y el descuento: en asyncio esto es atómico.
        sector = self._buscar(sectorId)
        if sector is None or sector.eventoId != eventoId or sector.stock < cantidad:
            return False
        sector.stock -= cantidad
        return True
