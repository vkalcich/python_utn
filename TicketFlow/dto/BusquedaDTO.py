from datetime import date
from typing import Annotated, Self

from pydantic import BaseModel, Field, model_validator

from entities.Busqueda import Direccion, OrdenEventos
from enums.CategoriaEnum import Categoria


class BusquedaEventosDto(BaseModel):
    """Parámetros de búsqueda (query string) de GET /eventos."""
    categoria: Categoria | None = None
    fecha_desde: Annotated[date | None, Field(description="Inclusive (AAAA-MM-DD)")] = None
    fecha_hasta: Annotated[date | None, Field(description="Inclusive (AAAA-MM-DD)")] = None
    orden: Annotated[OrdenEventos, Field(description="'precio' ordena por el sector más barato")] = OrdenEventos.FECHA
    direccion: Direccion = Direccion.ASC
    pagina: Annotated[int, Field(ge=1)] = 1
    tamanio: Annotated[int, Field(ge=1, le=100)] = 10

    @model_validator(mode="after")
    def validarRango(self) -> Self:
        if self.fecha_desde and self.fecha_hasta and self.fecha_desde > self.fecha_hasta:
            raise ValueError("'fecha_desde' no puede ser posterior a 'fecha_hasta'")
        return self


class PaginaDto[T](BaseModel):
    items: list[T]
    total: int
    pagina: int
    tamanio: int
    paginas: int
