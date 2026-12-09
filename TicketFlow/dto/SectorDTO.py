from typing import Annotated

from pydantic import BaseModel, Field


class SectorCreateDto(BaseModel):
    nombre: Annotated[str, Field(min_length=1, max_length=50)]
    precio: Annotated[int, Field(ge=0)]
    capacidad: Annotated[int, Field(gt=0)]


class SectorUpdateDto(SectorCreateDto):
    """Para PUT: se envían todos los campos editables."""


class SectorResponseDto(BaseModel):
    id: int
    nombre: str
    precio: int
    capacidad: int
    stock: int
    agotado: bool
