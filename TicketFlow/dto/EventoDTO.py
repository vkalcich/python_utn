from datetime import date
from typing import Annotated

from pydantic import BaseModel, Field

class EventoDto(BaseModel):
    id: Annotated[int, Field(gt = 0)]
    nombre: Annotated[str, Field(min_length=3)]
    capacidad: Annotated[int, Field(gt = 0)]
    stock: Annotated[int, Field(gt = 0)]
    precio: Annotated[int, Field(gt = 0)]
    fecha: Annotated[date, Field(gt = date.today())]
