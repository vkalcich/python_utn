from dataclasses import dataclass
from datetime import datetime

from dto.EventoDTO import EventoDto


@dataclass
class Evento:
    nombre: str
    capacidad: int #tiene que ser mayor a 0
    stock: int #controlarlo al comprar
    precio: int
    fecha: datetime # >= hoy
    id: int | None = None

    @staticmethod
    def toDto(evento: Evento) -> EventoDto:
        return EventoDto(
            id = evento.id,
            nombre = evento.nombre,
            capacidad = evento.capacidad,
            stock = evento.stock,
            precio = evento.precio,
            fecha = evento.fecha
        )

    @staticmethod
    def toEntity(dto: EventoDto) -> Evento:
        return Evento(
            id = dto.id,
            nombre = dto.nombre,
            capacidad=dto.capacidad,
            stock=dto.stock,
            precio=dto.precio,
            fecha=dto.fecha
        )
