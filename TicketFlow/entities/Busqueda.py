from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from math import ceil

from enums.CategoriaEnum import Categoria


class OrdenEventos(StrEnum):
    FECHA = "fecha"
    PRECIO = "precio"  # precio_desde: el sector más barato


class Direccion(StrEnum):
    ASC = "asc"
    DESC = "desc"


@dataclass
class FiltroEventos:
    """Criterios de búsqueda de eventos. El rango de fechas es [fechaDesde, fechaHasta)."""
    categoria: Categoria | None = None
    fechaDesde: datetime | None = None
    fechaHasta: datetime | None = None
    organizadorId: int | None = None
    incluirPasados: bool = False
    orden: OrdenEventos = OrdenEventos.FECHA
    direccion: Direccion = Direccion.ASC
    pagina: int = 1
    tamanio: int = 10

    @property
    def offset(self) -> int:
        return (self.pagina - 1) * self.tamanio


@dataclass
class Pagina[T]:
    items: list[T]
    total: int
    pagina: int
    tamanio: int

    @property
    def paginas(self) -> int:
        return ceil(self.total / self.tamanio) if self.total else 0
