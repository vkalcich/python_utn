from fastapi import APIRouter, Depends

from dto.EventoDTO import EventoDto
from entities.Evento import Evento
from config.dependencies import eventoServiceDep

router = APIRouter(prefix="/api/v1/eventos")

@router.get("/")
async def getEventos(
    eventoService: eventoServiceDep
    ) -> list[Evento]:
    print("EventoController - getEventos")
    eventos = await eventoService.getEventos()
    return eventos

@router.post("/")
async def crearEvento(
    eventoDto: EventoDto,
    eventoService: eventoServiceDep
    ):
    print("eventos router")
    await eventoService.crearEvento(eventoDto)
    return {"message": "Eventos"}