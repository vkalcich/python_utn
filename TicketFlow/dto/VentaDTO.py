from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field


class VentaDto(BaseModel):
    """El comprador es el usuario autenticado."""
    id_evento: Annotated[int, Field(gt=0)]
    id_sector: Annotated[int, Field(gt=0)]
    cantidad_entradas: Annotated[int, Field(gt=0, lt=6)]


class VentaResponseDto(BaseModel):
    id: int
    id_usuario: int
    id_evento: int
    id_sector: int
    cantidad_entradas: int
    precio_unitario: int
    total: int
    fecha: datetime


class EntradaAdquiridaDto(VentaResponseDto):
    """Historial del cliente: la venta con los datos del evento y del sector."""
    evento: str
    fecha_evento: datetime
    sector: str


class VentasPorSectorDto(BaseModel):
    id_sector: int
    sector: str
    entradas_vendidas: int
    recaudacion: int


class HistorialVentasEventoDto(BaseModel):
    id_evento: int
    evento: str
    entradas_vendidas: int
    recaudacion_total: int
    por_sector: list[VentasPorSectorDto]
    ventas: list[VentaResponseDto]
