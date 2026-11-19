from entities.Evento import Evento
from models.EventoModel import EventoModel

class EventoMapper:

    @staticmethod
    def toModel(evento: Evento) -> EventoModel:
        return EventoModel(
            id = evento.id,
            nombre = evento.nombre,
            capacidad = evento.capacidad,
            stock = evento.stock,
            precio = evento.precio,
            fecha = evento.fecha
        )

    @staticmethod
    def toEntity(model: EventoModel) -> Evento:
        return Evento(
            id=model.id,
            nombre=model.nombre,
            capacidad=model.capacidad,
            stock=model.stock,
            precio=model.precio,
            fecha=model.fecha
        )