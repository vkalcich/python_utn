from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Venta:
    """Una compra de entradas de un cliente para un sector de un evento.
    precioUnitario es el precio del sector al momento de la compra."""
    usuarioId: int
    eventoId: int
    sectorId: int
    cantidad: int
    precioUnitario: int
    fecha: datetime = field(default_factory=datetime.now)
    id: int | None = None

    @property
    def total(self) -> int:
        return self.cantidad * self.precioUnitario
