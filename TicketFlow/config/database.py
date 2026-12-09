from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from config.settings import settings

DATABASE_URL = settings.databaseUrl

# En modo memoria (STORAGE=memoria) no hay base: no se crea el engine.
engine: AsyncEngine | None = None
async_session_maker: async_sessionmaker[AsyncSession] | None = None

if DATABASE_URL:
    engine = create_async_engine(
        DATABASE_URL,
        echo=False,
        # Antes de usar una conexión del pool verifica que siga viva: Render y otros
        # proveedores cortan las conexiones inactivas y sin esto la request fallaría.
        pool_pre_ping=True,
        # Renueva las conexiones cada 30 minutos aunque parezcan sanas.
        pool_recycle=1800,
    )
    async_session_maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass
