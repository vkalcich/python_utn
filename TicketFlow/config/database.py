import os

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# Se toma de la variable de entorno DATABASE_URL; el valor por defecto es solo para desarrollo local.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://root:admin@localhost/ticketflow")

engine = create_async_engine(DATABASE_URL, echo=False)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass
