from dataclasses import dataclass
from datetime import datetime

from entities.Venta import Venta


@dataclass
class EntradaAdquirida:
    """Una compra del cliente con los datos del evento y del sector para mostrarla."""
    venta: Venta
    evento: str
    fechaEvento: datetime
    sector: str


@dataclass
class VentasPorSector:
    sectorId: int
    sector: str
    entradasVendidas: int
    recaudacion: int


@dataclass
class HistorialVentasEvento:
    eventoId: int
    evento: str
    ventas: list[Venta]
    porSector: list[VentasPorSector]

    @property
    def entradasVendidas(self) -> int:
        return sum(v.cantidad for v in self.ventas)

    @property
    def recaudacionTotal(self) -> int:
        return sum(v.total for v in self.ventas)
