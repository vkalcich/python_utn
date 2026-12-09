from dataclasses import replace

from entities.Venta import Venta
from repository.memory.MemoryStore import MemoryStore


class VentaRepositoryMemory:
    def __init__(self, store: MemoryStore):
        self.store = store

    async def save(self, venta: Venta) -> Venta:
        nueva = replace(venta, id=self.store.nextId("ventas"))
        self.store.ventas[nueva.id] = nueva
        return replace(nueva)

    async def findByUsuario(self, usuarioId: int) -> list[Venta]:
        return [replace(v) for v in self.store.ventas.values() if v.usuarioId == usuarioId]

    async def findByEvento(self, eventoId: int) -> list[Venta]:
        return [replace(v) for v in self.store.ventas.values() if v.eventoId == eventoId]
