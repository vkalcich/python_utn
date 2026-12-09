from typing import Annotated

from fastapi import APIRouter, File, Query, UploadFile, status

from config.dependencies import OrganizadorDep, eventoServiceDep, ventaServiceDep
from config.settings import settings
from dto.BusquedaDTO import BusquedaEventosDto, PaginaDto
from dto.EventoDTO import EventoCreateDto, EventoResponseDto, EventoUpdateDto
from dto.SectorDTO import SectorCreateDto, SectorResponseDto, SectorUpdateDto
from dto.VentaDTO import HistorialVentasEventoDto
from mappers.EventoMapper import EventoMapper
from mappers.PaginaMapper import PaginaMapper
from mappers.SectorMapper import SectorMapper
from mappers.VentaMapper import VentaMapper

router = APIRouter(prefix="/api/v1/eventos", tags=["Eventos"])


# ---------- búsqueda y consulta ----------

@router.get("/", summary="Buscar eventos disponibles")
async def buscarEventos(filtros: Annotated[BusquedaEventosDto, Query()],
                        eventoService: eventoServiceDep) -> PaginaDto[EventoResponseDto]:
    """Eventos futuros, con filtros por categoría y rango de fechas, ordenados por fecha
    o por precio (el sector más barato) y paginados."""
    pagina = await eventoService.buscarEventos(filtros)
    return PaginaMapper.toDto(pagina, EventoMapper.toResponseDto)


@router.get("/{eventoId}", summary="Obtener un evento")
async def getEvento(eventoId: int, eventoService: eventoServiceDep) -> EventoResponseDto:
    evento = await eventoService.getEvento(eventoId)
    return EventoMapper.toResponseDto(evento)


@router.get("/{eventoId}/ventas", summary="Historial de ventas del evento (organizador)")
async def historialVentas(eventoId: int, ventaService: ventaServiceDep,
                          organizador: OrganizadorDep) -> HistorialVentasEventoDto:
    historial = await ventaService.historialEvento(eventoId, organizador)
    return VentaMapper.toHistorialEventoDto(historial)


# ---------- alta, modificación y baja ----------

@router.post("/", status_code=status.HTTP_201_CREATED, summary="Crear un evento")
async def crearEvento(eventoDto: EventoCreateDto, eventoService: eventoServiceDep,
                      organizador: OrganizadorDep) -> EventoResponseDto:
    """Con `sectores` (cada uno con su precio y capacidad) o, en forma simple, con
    `precio` y `capacidad`, que crea un único sector "General"."""
    evento = await eventoService.crearEvento(eventoDto, organizador)
    return EventoMapper.toResponseDto(evento)


@router.put("/{eventoId}", summary="Modificar los datos generales de un evento")
async def actualizarEvento(eventoId: int, eventoDto: EventoUpdateDto,
                           eventoService: eventoServiceDep, organizador: OrganizadorDep) -> EventoResponseDto:
    evento = await eventoService.actualizarEvento(eventoId, eventoDto, organizador)
    return EventoMapper.toResponseDto(evento)


@router.delete("/{eventoId}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar un evento sin ventas")
async def eliminarEvento(eventoId: int, eventoService: eventoServiceDep, organizador: OrganizadorDep) -> None:
    await eventoService.eliminarEvento(eventoId, organizador)


# ---------- banner ----------

@router.put(
    "/{eventoId}/banner",
    summary="Subir o reemplazar el banner",
    description=f"Formatos: JPG, PNG o WEBP. Tamaño máximo: {settings.bannerMaxBytes // (1024 * 1024)} MB.",
)
async def subirBanner(eventoId: int, archivo: Annotated[UploadFile, File()],
                      eventoService: eventoServiceDep, organizador: OrganizadorDep) -> EventoResponseDto:
    # Se lee como máximo un byte más del límite: alcanza para saber si se pasó
    # sin cargar en memoria un archivo enorme.
    contenido = await archivo.read(settings.bannerMaxBytes + 1)
    evento = await eventoService.subirBanner(eventoId, contenido, archivo.content_type, organizador)
    return EventoMapper.toResponseDto(evento)


@router.delete("/{eventoId}/banner", status_code=status.HTTP_204_NO_CONTENT, summary="Quitar el banner")
async def eliminarBanner(eventoId: int, eventoService: eventoServiceDep, organizador: OrganizadorDep) -> None:
    await eventoService.eliminarBanner(eventoId, organizador)


# ---------- sectores ----------

@router.post("/{eventoId}/sectores", status_code=status.HTTP_201_CREATED, summary="Agregar un sector")
async def agregarSector(eventoId: int, sectorDto: SectorCreateDto,
                        eventoService: eventoServiceDep, organizador: OrganizadorDep) -> SectorResponseDto:
    sector = await eventoService.agregarSector(eventoId, sectorDto, organizador)
    return SectorMapper.toResponseDto(sector)


@router.put("/{eventoId}/sectores/{sectorId}", summary="Modificar precio, capacidad o nombre de un sector")
async def actualizarSector(eventoId: int, sectorId: int, sectorDto: SectorUpdateDto,
                           eventoService: eventoServiceDep, organizador: OrganizadorDep) -> SectorResponseDto:
    sector = await eventoService.actualizarSector(eventoId, sectorId, sectorDto, organizador)
    return SectorMapper.toResponseDto(sector)


@router.delete("/{eventoId}/sectores/{sectorId}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Eliminar un sector sin ventas")
async def eliminarSector(eventoId: int, sectorId: int, eventoService: eventoServiceDep,
                         organizador: OrganizadorDep) -> None:
    await eventoService.eliminarSector(eventoId, sectorId, organizador)
