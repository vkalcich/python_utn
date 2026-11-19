from typing import Annotated

from pydantic import BaseModel, Field

class VentaDto(BaseModel):
    id_evento: Annotated[int, Field(gt = 0)]
    cantidad_entradas: Annotated[int, Field(gt = 0, lt = 6)]