from config.uow import AbstractUnitOfWork
from dto.EventoDTO import EventoDto

from entities.Evento import Evento

class EventoService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow

    async def getEventos(self) -> list(Evento):
        print("EventoService - getEventos")
        async with self.uow:
            eventos = await self.uow.eventoRepository.findAll()
            return eventos

    async def crearEvento(self, evento: EventoDto):
        async with self.uow:
            print("EventoService - crearEvento")
            print(evento)
            entity: Evento = Evento.toEntity(evento)
            await self.uow.eventoRepository.save(entity)
