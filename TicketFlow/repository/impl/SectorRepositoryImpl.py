from sqlalchemy import delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from entities.Sector import Sector
from mappers.SectorMapper import SectorMapper
from models.SectorModel import SectorModel


class SectorRepositoryImpl:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, sector: Sector) -> Sector:
        model = SectorMapper.toModel(sector)
        self.session.add(model)
        await self.session.flush()
        return SectorMapper.toEntity(model)

    async def update(self, sector: Sector) -> Sector:
        model = await self.session.get(SectorModel, sector.id)
        model.nombre = sector.nombre
        model.precio = sector.precio
        model.capacidad = sector.capacidad
        model.stock = sector.stock
        await self.session.flush()
        return SectorMapper.toEntity(model)

    async def delete(self, sectorId: int) -> None:
        await self.session.execute(delete(SectorModel).where(SectorModel.id == sectorId))

    async def descontarStock(self, eventoId: int, sectorId: int, cantidad: int) -> bool:
        # Un único UPDATE condicional: Postgres bloquea la fila mientras lo ejecuta,
        # así que dos compras simultáneas nunca pueden dejar el stock negativo.
        stmt = (
            update(SectorModel)
            .where(
                SectorModel.id == sectorId,
                SectorModel.evento_id == eventoId,
                SectorModel.stock >= cantidad,
            )
            .values(stock=SectorModel.stock - cantidad)
            .returning(SectorModel.id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
