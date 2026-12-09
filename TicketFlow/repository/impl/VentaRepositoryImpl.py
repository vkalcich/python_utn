from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from entities.Venta import Venta
from mappers.VentaMapper import VentaMapper
from models.VentaModel import VentaModel


class VentaRepositoryImpl:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, venta: Venta) -> Venta:
        model = VentaMapper.toModel(venta)
        self.session.add(model)
        await self.session.flush()
        return VentaMapper.toEntity(model)

    async def findByUsuario(self, usuarioId: int) -> list[Venta]:
        result = await self.session.execute(
            select(VentaModel).where(VentaModel.usuario_id == usuarioId).order_by(VentaModel.fecha)
        )
        return [VentaMapper.toEntity(model) for model in result.scalars().all()]

    async def findByEvento(self, eventoId: int) -> list[Venta]:
        result = await self.session.execute(
            select(VentaModel).where(VentaModel.evento_id == eventoId).order_by(VentaModel.fecha)
        )
        return [VentaMapper.toEntity(model) for model in result.scalars().all()]
