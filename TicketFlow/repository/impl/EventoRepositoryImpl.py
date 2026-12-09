from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from entities.Busqueda import Direccion, FiltroEventos, OrdenEventos, Pagina
from entities.Evento import Evento
from mappers.EventoMapper import EventoMapper
from models.EventoModel import EventoModel
from models.SectorModel import SectorModel


class EventoRepositoryImpl:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def buscar(self, filtro: FiltroEventos) -> Pagina[Evento]:
        condiciones = []
        if filtro.categoria:
            condiciones.append(EventoModel.categoria == filtro.categoria.value)
        if filtro.fechaDesde:
            condiciones.append(EventoModel.fecha >= filtro.fechaDesde)
        if filtro.fechaHasta:
            condiciones.append(EventoModel.fecha < filtro.fechaHasta)
        if filtro.organizadorId:
            condiciones.append(EventoModel.organizador_id == filtro.organizadorId)
        if not filtro.incluirPasados:
            condiciones.append(EventoModel.fecha > datetime.now())

        total = await self.session.scalar(
            select(func.count()).select_from(EventoModel).where(*condiciones)
        )

        # Precio "desde": el sector más barato de cada evento (subconsulta correlacionada)
        precioDesde = (
            select(func.min(SectorModel.precio))
            .where(SectorModel.evento_id == EventoModel.id)
            .correlate(EventoModel)
            .scalar_subquery()
        )
        columna = precioDesde if filtro.orden == OrdenEventos.PRECIO else EventoModel.fecha
        columna = columna.desc() if filtro.direccion == Direccion.DESC else columna.asc()

        query = (
            select(EventoModel)
            .where(*condiciones)
            .order_by(columna, EventoModel.id)  # id como desempate: orden estable entre páginas
            .offset(filtro.offset)
            .limit(filtro.tamanio)
        )
        result = await self.session.execute(query)
        items = [EventoMapper.toEntity(model) for model in result.scalars().all()]
        return Pagina(items=items, total=total, pagina=filtro.pagina, tamanio=filtro.tamanio)

    async def getById(self, eventoId: int) -> Evento | None:
        model = await self.session.get(EventoModel, eventoId)
        return EventoMapper.toEntity(model) if model else None

    async def getByIds(self, eventoIds: set[int]) -> list[Evento]:
        if not eventoIds:
            return []
        result = await self.session.execute(select(EventoModel).where(EventoModel.id.in_(eventoIds)))
        return [EventoMapper.toEntity(model) for model in result.scalars().all()]

    async def save(self, evento: Evento) -> Evento:
        model = EventoMapper.toModel(evento)
        self.session.add(model)  # los sectores se insertan en cascada
        await self.session.flush()  # asigna los ids generados por la base
        return EventoMapper.toEntity(model)

    async def update(self, evento: Evento) -> Evento:
        model = await self.session.get(EventoModel, evento.id)
        model.nombre = evento.nombre
        model.descripcion = evento.descripcion
        model.categoria = evento.categoria.value
        model.fecha = evento.fecha
        model.banner = evento.banner
        await self.session.flush()
        return EventoMapper.toEntity(model)

    async def delete(self, eventoId: int) -> None:
        # Los sectores se borran por el ON DELETE CASCADE de la base
        await self.session.execute(delete(EventoModel).where(EventoModel.id == eventoId))
