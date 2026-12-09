from traceback import TracebackException
from typing import Self

from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from repository.EventoRepository import EventoRepository
from repository.SectorRepository import SectorRepository
from repository.UsuarioRepository import UsuarioRepository
from repository.VentaRepository import VentaRepository
from repository.impl.EventoRepositoryImpl import EventoRepositoryImpl
from repository.impl.SectorRepositoryImpl import SectorRepositoryImpl
from repository.impl.UsuarioRepositoryImpl import UsuarioRepositoryImpl
from repository.impl.VentaRepositoryImpl import VentaRepositoryImpl


class SqlAlchemyUnitOfWork:
    eventoRepository: EventoRepository
    sectorRepository: SectorRepository
    usuarioRepository: UsuarioRepository
    ventaRepository: VentaRepository

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def __aenter__(self) -> Self:
        self.session = self.session_factory()
        self.eventoRepository = EventoRepositoryImpl(self.session)
        self.sectorRepository = SectorRepositoryImpl(self.session)
        self.usuarioRepository = UsuarioRepositoryImpl(self.session)
        self.ventaRepository = VentaRepositoryImpl(self.session)
        return self

    async def __aexit__(self, exc_type: type[BaseException], exc_val: BaseException | None,
                        exc_tb: TracebackException) -> None:
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

        await self.session.close()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()

    async def ping(self) -> bool:
        try:
            async with self.session_factory() as session:
                await session.execute(text("SELECT 1"))
            return True
        except Exception:
            return False
