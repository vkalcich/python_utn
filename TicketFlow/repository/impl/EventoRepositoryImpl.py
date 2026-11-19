from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from entities.Evento import Evento
from mappers.EventoMapper import EventoMapper
from models.EventoModel import EventoModel

class EventoRepositoryImpl:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def findAll(self) -> list[Evento]:
        print("findAll")
        # eventos : list[Evento] = []
        # evento = Evento(
        #     1,
        #     "Soda Stereo",
        #     20,
        #     20,
        #     100,
        #     datetime(2026, 12, 1, 22, 0, 0)
        # )
        # eventos.append(evento)
        # evento2 = Evento(
        #     2,
        #     "Jesse y Joy",
        #     15,
        #     15,
        #     75,
        #     datetime(2026, 12, 10, 22, 0, 0)
        # )
        # eventos.append(evento2)
        query = select(EventoModel)
        result = await self.session.execute(query)
        return [EventoMapper.toEntity(model) for model in result.scalars().all()]
        #return eventos

    async def getById(self, eventoId: int) -> Evento:
        print(f"getById {eventoId}")
        query = select(EventoModel).where(EventoModel.id == eventoId)
        result = await self.session.execute(query)
        evento_model = result.scalar()
        if evento_model:
            return EventoMapper.toEntity(evento_model)
        raise ValueError("No se encontró el evento")

    async def save(self, evento: Evento) -> None:
        print("save")
        print(f"save {evento}")
        model = EventoMapper().toModel(evento)
        self.session.add(model)
        await self.session.flush()
