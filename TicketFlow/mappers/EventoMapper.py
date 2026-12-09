from config.settings import BANNERS_URL
from dto.EventoDTO import EventoResponseDto
from entities.Evento import Evento
from enums.CategoriaEnum import Categoria
from mappers.SectorMapper import SectorMapper
from models.EventoModel import EventoModel


class EventoMapper:

    @staticmethod
    def toModel(evento: Evento) -> EventoModel:
        return EventoModel(
            id=evento.id,
            nombre=evento.nombre,
            descripcion=evento.descripcion,
            categoria=evento.categoria.value,
            fecha=evento.fecha,
            organizador_id=evento.organizadorId,
            banner=evento.banner,
            sectores=[SectorMapper.toModel(s) for s in evento.sectores]
        )

    @staticmethod
    def toEntity(model: EventoModel) -> Evento:
        return Evento(
            id=model.id,
            nombre=model.nombre,
            descripcion=model.descripcion,
            categoria=Categoria(model.categoria),
            fecha=model.fecha,
            organizadorId=model.organizador_id,
            banner=model.banner,
            sectores=[SectorMapper.toEntity(s) for s in model.sectores]
        )

    @staticmethod
    def toResponseDto(evento: Evento) -> EventoResponseDto:
        return EventoResponseDto(
            id=evento.id,
            nombre=evento.nombre,
            descripcion=evento.descripcion,
            categoria=evento.categoria,
            fecha=evento.fecha,
            id_organizador=evento.organizadorId,
            banner_url=f"{BANNERS_URL}/{evento.banner}" if evento.banner else None,
            capacidad=evento.capacidad,
            stock=evento.stock,
            precio_desde=evento.precioDesde,
            agotado=evento.agotado,
            estado=evento.estado,
            sectores=[SectorMapper.toResponseDto(s) for s in evento.sectores]
        )
