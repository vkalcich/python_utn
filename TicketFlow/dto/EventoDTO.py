from datetime import datetime
from typing import Annotated, Self

from pydantic import BaseModel, Field, field_validator, model_validator

from dto.SectorDTO import SectorCreateDto, SectorResponseDto
from enums.CategoriaEnum import Categoria

SECTOR_POR_DEFECTO = "General"


class EventoBaseDto(BaseModel):
    nombre: Annotated[str, Field(min_length=3, max_length=200, description="Título del evento")]
    descripcion: Annotated[str, Field(max_length=5000)] = ""
    categoria: Categoria
    fecha: Annotated[datetime, Field(description="Fecha y hora del evento")]

    @field_validator("fecha")
    @classmethod
    def normalizarFecha(cls, fecha: datetime) -> datetime:
        # La base guarda fechas sin zona horaria: si viene con zona, la pasamos a hora local.
        if fecha.tzinfo is not None:
            fecha = fecha.astimezone().replace(tzinfo=None)
        return fecha


class EventoCreateDto(EventoBaseDto):
    """Se puede crear de dos formas:
    - con 'sectores': cada uno con su nombre, precio y capacidad.
    - con 'precio' y 'capacidad': se crea un único sector "General" (forma simple).
    El organizador es el usuario autenticado."""
    sectores: list[SectorCreateDto] | None = None
    precio: Annotated[int, Field(ge=0)] | None = None
    capacidad: Annotated[int, Field(gt=0)] | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "nombre": "Soda Stereo - Gira Me Verás Volver",
                    "descripcion": "Show en vivo",
                    "categoria": "musica",
                    "fecha": "2027-03-01T21:00:00",
                    "sectores": [
                        {"nombre": "Campo", "precio": 30000, "capacidad": 5000},
                        {"nombre": "Platea", "precio": 60000, "capacidad": 1000},
                    ],
                },
                {
                    "nombre": "Conferencia de Python",
                    "categoria": "conferencia",
                    "fecha": "2027-05-10T09:00:00",
                    "precio": 0,
                    "capacidad": 200,
                },
            ]
        }
    }

    @model_validator(mode="after")
    def resolverSectores(self) -> Self:
        if self.sectores:
            if self.precio is not None or self.capacidad is not None:
                raise ValueError("Enviá 'sectores' o 'precio' y 'capacidad', no ambos")
        else:
            if self.precio is None or self.capacidad is None:
                raise ValueError("Si no se envían sectores, 'precio' y 'capacidad' son obligatorios")
            self.sectores = [
                SectorCreateDto(nombre=SECTOR_POR_DEFECTO, precio=self.precio, capacidad=self.capacidad)
            ]
        return self


class EventoUpdateDto(EventoBaseDto):
    """Para PUT: datos generales. Los sectores se modifican en /eventos/{id}/sectores."""


class EventoResponseDto(BaseModel):
    id: int
    nombre: str
    descripcion: str
    categoria: Categoria
    fecha: datetime
    id_organizador: int | None
    banner_url: str | None
    capacidad: int
    stock: int
    precio_desde: int
    agotado: bool
    estado: Annotated[str, Field(description="'disponible' o 'agotado'")]
    sectores: list[SectorResponseDto]
