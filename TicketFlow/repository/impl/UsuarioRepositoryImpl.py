from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from entities.Usuario import Usuario
from mappers.UsuarioMapper import UsuarioMapper
from models.UsuarioModel import UsuarioModel


class UsuarioRepositoryImpl:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def findAll(self) -> list[Usuario]:
        result = await self.session.execute(select(UsuarioModel).order_by(UsuarioModel.id))
        return [UsuarioMapper.toEntity(model) for model in result.scalars().all()]

    async def getById(self, usuarioId: int) -> Usuario | None:
        model = await self.session.get(UsuarioModel, usuarioId)
        return UsuarioMapper.toEntity(model) if model else None

    async def getByEmail(self, email: str) -> Usuario | None:
        result = await self.session.execute(select(UsuarioModel).where(UsuarioModel.email == email))
        model = result.scalar_one_or_none()
        return UsuarioMapper.toEntity(model) if model else None

    async def save(self, usuario: Usuario) -> Usuario:
        model = UsuarioMapper.toModel(usuario)
        self.session.add(model)
        await self.session.flush()
        return UsuarioMapper.toEntity(model)

    async def update(self, usuario: Usuario) -> Usuario:
        model = await self.session.merge(UsuarioMapper.toModel(usuario))
        await self.session.flush()
        return UsuarioMapper.toEntity(model)

    async def delete(self, usuarioId: int) -> None:
        await self.session.execute(delete(UsuarioModel).where(UsuarioModel.id == usuarioId))
