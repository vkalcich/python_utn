from typing import Annotated

from fastapi import APIRouter, Query, status

from config.dependencies import (
    ClienteDep, UsuarioActualDep, eventoServiceDep, usuarioServiceDep, ventaServiceDep,
)
from dto.BusquedaDTO import PaginaDto
from dto.EventoDTO import EventoResponseDto
from dto.UsuarioDTO import UsuarioCreateDto, UsuarioResponseDto, UsuarioUpdateDto
from dto.VentaDTO import EntradaAdquiridaDto
from mappers.EventoMapper import EventoMapper
from mappers.PaginaMapper import PaginaMapper
from mappers.UsuarioMapper import UsuarioMapper
from mappers.VentaMapper import VentaMapper

router = APIRouter(prefix="/api/v1/usuarios", tags=["Usuarios"])


@router.post("/", status_code=status.HTTP_201_CREATED, summary="Registrarse (público)")
async def crearUsuario(usuarioDto: UsuarioCreateDto, usuarioService: usuarioServiceDep) -> UsuarioResponseDto:
    usuario = await usuarioService.crearUsuario(usuarioDto)
    return UsuarioMapper.toResponseDto(usuario)


@router.get("/", summary="Listar usuarios (requiere login)")
async def getUsuarios(usuarioService: usuarioServiceDep, _: UsuarioActualDep) -> list[UsuarioResponseDto]:
    usuarios = await usuarioService.getUsuarios()
    return [UsuarioMapper.toResponseDto(u) for u in usuarios]


# /me va antes que /{usuarioId} para que no se confunda con un id
@router.get("/me/entradas", summary="Mis entradas adquiridas (cliente)")
async def misEntradas(cliente: ClienteDep, ventaService: ventaServiceDep) -> list[EntradaAdquiridaDto]:
    entradas = await ventaService.historialCliente(cliente.id)
    return [VentaMapper.toEntradaAdquiridaDto(e) for e in entradas]


@router.get("/{usuarioId}", summary="Obtener un usuario (requiere login)")
async def getUsuario(usuarioId: int, usuarioService: usuarioServiceDep, _: UsuarioActualDep) -> UsuarioResponseDto:
    usuario = await usuarioService.getUsuario(usuarioId)
    return UsuarioMapper.toResponseDto(usuario)


@router.put("/{usuarioId}", summary="Modificar mi usuario")
async def actualizarUsuario(usuarioId: int, usuarioDto: UsuarioUpdateDto, usuarioService: usuarioServiceDep,
                            actor: UsuarioActualDep) -> UsuarioResponseDto:
    usuario = await usuarioService.actualizarUsuario(usuarioId, usuarioDto, actor)
    return UsuarioMapper.toResponseDto(usuario)


@router.delete("/{usuarioId}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar mi usuario")
async def eliminarUsuario(usuarioId: int, usuarioService: usuarioServiceDep, actor: UsuarioActualDep) -> None:
    await usuarioService.eliminarUsuario(usuarioId, actor)


@router.get("/{usuarioId}/eventos", summary="Eventos de un organizador (público, incluye pasados)")
async def eventosDeOrganizador(usuarioId: int, eventoService: eventoServiceDep,
                               pagina: Annotated[int, Query(ge=1)] = 1,
                               tamanio: Annotated[int, Query(ge=1, le=100)] = 10) -> PaginaDto[EventoResponseDto]:
    resultado = await eventoService.eventosDeOrganizador(usuarioId, pagina, tamanio)
    return PaginaMapper.toDto(resultado, EventoMapper.toResponseDto)
