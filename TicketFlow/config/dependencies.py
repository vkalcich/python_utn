from typing import Annotated

from fastapi import Depends

from config.SqlAlchemyUnitOfWork import SqlAlchemyUnitOfWork
from config.database import async_session_maker
from config.uow import AbstractUnitOfWork
from service.EventoService import EventoService


def get_uow() -> AbstractUnitOfWork:
    return SqlAlchemyUnitOfWork(async_session_maker)

def getEventoService(uow: Annotated[AbstractUnitOfWork, Depends(get_uow)]) -> EventoService:
    return EventoService(uow)

eventoServiceDep = Annotated[EventoService, Depends(getEventoService)]
UowDep = Annotated[AbstractUnitOfWork, Depends(get_uow)]