from dto.SectorDTO import SectorResponseDto
from entities.Sector import Sector
from models.SectorModel import SectorModel


class SectorMapper:

    @staticmethod
    def toModel(sector: Sector) -> SectorModel:
        return SectorModel(
            id=sector.id,
            evento_id=sector.eventoId,
            nombre=sector.nombre,
            precio=sector.precio,
            capacidad=sector.capacidad,
            stock=sector.stock
        )

    @staticmethod
    def toEntity(model: SectorModel) -> Sector:
        return Sector(
            id=model.id,
            eventoId=model.evento_id,
            nombre=model.nombre,
            precio=model.precio,
            capacidad=model.capacidad,
            stock=model.stock
        )

    @staticmethod
    def toResponseDto(sector: Sector) -> SectorResponseDto:
        return SectorResponseDto(
            id=sector.id,
            nombre=sector.nombre,
            precio=sector.precio,
            capacidad=sector.capacidad,
            stock=sector.stock,
            agotado=sector.agotado
        )
