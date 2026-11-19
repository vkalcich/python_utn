from traceback import TracebackException
from typing import Self

from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from repository.EventoRepository import EventoRepository
from repository.impl.EventoRepositoryImpl import EventoRepositoryImpl


class SqlAlchemyUnitOfWork:
    eventoRepository: EventoRepository

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def __aenter__(self) -> Self:
        self.session = self.session_factory()
        self.eventoRepository = EventoRepositoryImpl(self.session)
        return self

    async def __aexit__(self, exc_type: type[BaseException], exc_val: BaseException | None,
                        exc_tb: TracebackException) -> None:
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

        await self.session.close()

    async def commit(self)-> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()