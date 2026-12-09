from copy import deepcopy
from datetime import datetime

from entities.Busqueda import Direccion, FiltroEventos, OrdenEventos, Pagina
from entities.Evento import Evento
from repository.memory.MemoryStore import MemoryStore


class EventoRepositoryMemory:
    """Se guardan y devuelven copias profundas (el evento contiene la lista de sectores)
    para que nadie modifique el 'storage' por referencia."""

    def __init__(self, store: MemoryStore):
        self.store = store

    def _cumple(self, evento: Evento, filtro: FiltroEventos) -> bool:
        return (
            (filtro.categoria is None or evento.categoria == filtro.categoria)
            and (filtro.fechaDesde is None or evento.fecha >= filtro.fechaDesde)
            and (filtro.fechaHasta is None or evento.fecha < filtro.fechaHasta)
            and (filtro.organizadorId is None or evento.organizadorId == filtro.organizadorId)
            and (filtro.incluirPasados or evento.fecha > datetime.now())
        )

    async def buscar(self, filtro: FiltroEventos) -> Pagina[Evento]:
        encontrados = [e for e in self.store.eventos.values() if self._cumple(e, filtro)]
        clave = (lambda e: e.precioDesde) if filtro.orden == OrdenEventos.PRECIO else (lambda e: e.fecha)
        # Desempate por id ascendente en ambos sentidos, igual que en SQL
        encontrados.sort(key=lambda e: e.id)
        encontrados.sort(key=clave, reverse=filtro.direccion == Direccion.DESC)
        items = encontrados[filtro.offset:filtro.offset + filtro.tamanio]
        return Pagina(items=[deepcopy(e) for e in items], total=len(encontrados),
                      pagina=filtro.pagina, tamanio=filtro.tamanio)

    async def getById(self, eventoId: int) -> Evento | None:
        evento = self.store.eventos.get(eventoId)
        return deepcopy(evento) if evento else None

    async def getByIds(self, eventoIds: set[int]) -> list[Evento]:
        return [deepcopy(self.store.eventos[i]) for i in eventoIds if i in self.store.eventos]

    async def save(self, evento: Evento) -> Evento:
        nuevo = deepcopy(evento)
        nuevo.id = self.store.nextId("eventos")
        for sector in nuevo.sectores:
            sector.id = self.store.nextId("sectores")
            sector.eventoId = nuevo.id
        self.store.eventos[nuevo.id] = nuevo
        return deepcopy(nuevo)

    async def update(self, evento: Evento) -> Evento:
        guardado = self.store.eventos[evento.id]
        guardado.nombre = evento.nombre
        guardado.descripcion = evento.descripcion
        guardado.categoria = evento.categoria
        guardado.fecha = evento.fecha
        guardado.banner = evento.banner
        return deepcopy(guardado)

    async def delete(self, eventoId: int) -> None:
        self.store.eventos.pop(eventoId, None)
