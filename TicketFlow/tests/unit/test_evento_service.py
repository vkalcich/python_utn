"""Tests de la capa de servicios: eventos y sectores."""
import pytest

from dto.EventoDTO import EventoCreateDto, EventoUpdateDto
from dto.SectorDTO import SectorCreateDto, SectorUpdateDto
from dto.VentaDTO import VentaDto
from exceptions.DomainException import ConflictoException, PermisoException
from service.VentaService import VentaService


async def test_crear_evento_sin_sectores_crea_un_sector_general(eventoService, organizador, fechaFutura):
    dto = EventoCreateDto(nombre="Recital", categoria="musica", fecha=fechaFutura,
                          precio=1500, capacidad=200)

    evento = await eventoService.crearEvento(dto, organizador)

    assert len(evento.sectores) == 1
    assert evento.sectores[0].nombre == "General"
    assert evento.sectores[0].precio == 1500
    assert evento.capacidad == 200


async def test_crear_evento_con_varios_sectores(eventoService, organizador, fechaFutura):
    dto = EventoCreateDto(nombre="Recital", categoria="musica", fecha=fechaFutura, sectores=[
        SectorCreateDto(nombre="Campo", precio=1000, capacidad=300),
        SectorCreateDto(nombre="Platea", precio=2500, capacidad=100),
    ])

    evento = await eventoService.crearEvento(dto, organizador)

    assert [s.nombre for s in evento.sectores] == ["Campo", "Platea"]
    assert all(s.id is not None for s in evento.sectores)
    assert evento.capacidad == 400
    assert evento.precioDesde == 1000


def test_dto_rechaza_sectores_y_precio_a_la_vez(fechaFutura):
    with pytest.raises(ValueError, match="no ambos"):
        EventoCreateDto(nombre="Recital", categoria="musica", fecha=fechaFutura, precio=100, capacidad=10,
                        sectores=[SectorCreateDto(nombre="Campo", precio=1000, capacidad=300)])


async def test_agregar_sector_con_nombre_repetido(eventoService, organizador, evento):
    with pytest.raises(ConflictoException):
        await eventoService.agregarSector(evento.id, SectorCreateDto(nombre="vip", precio=1, capacidad=1), organizador)


async def test_agregar_y_modificar_sector(eventoService, organizador, evento, campo):
    service = eventoService

    nuevo = await service.agregarSector(evento.id, SectorCreateDto(nombre="Platea", precio=3000, capacidad=10), organizador)
    await service.actualizarSector(evento.id, campo.id, SectorUpdateDto(nombre="Campo", precio=1200, capacidad=8),
                                   organizador)

    actualizado = await service.getEvento(evento.id)
    assert actualizado.getSector(nuevo.id).precio == 3000
    assert actualizado.getSector(campo.id).precio == 1200
    assert actualizado.getSector(campo.id).stock == 8
    assert actualizado.capacidad == 8 + 2 + 10


async def test_no_se_puede_eliminar_sector_con_ventas(eventoService, uow, organizador, cliente, evento, campo):
    await VentaService(uow).vender(
        VentaDto(id_evento=evento.id, id_sector=campo.id, cantidad_entradas=1), cliente
    )

    with pytest.raises(ConflictoException, match="vendidas"):
        await eventoService.eliminarSector(evento.id, campo.id, organizador)


async def test_un_cliente_no_puede_crear_eventos(eventoService, cliente, fechaFutura):
    dto = EventoCreateDto(nombre="Recital", categoria="musica", fecha=fechaFutura,
                          precio=100, capacidad=10)

    with pytest.raises(PermisoException):
        await eventoService.crearEvento(dto, cliente)


async def test_otro_organizador_no_puede_modificar_ni_eliminar_el_evento(eventoService, otroOrganizador, evento):
    dto = EventoUpdateDto(nombre="Hackeado", categoria="otro", fecha=evento.fecha)

    with pytest.raises(PermisoException):
        await eventoService.actualizarEvento(evento.id, dto, otroOrganizador)
    with pytest.raises(PermisoException):
        await eventoService.eliminarEvento(evento.id, otroOrganizador)
    with pytest.raises(PermisoException):
        await eventoService.agregarSector(evento.id, SectorCreateDto(nombre="X", precio=1, capacidad=1), otroOrganizador)


async def test_el_organizador_modifica_su_evento(eventoService, organizador, evento):
    dto = EventoUpdateDto(nombre="Soda Stereo - Nueva fecha", categoria="musica", descripcion="otra", fecha=evento.fecha)

    actualizado = await eventoService.actualizarEvento(evento.id, dto, organizador)

    assert actualizado.nombre == "Soda Stereo - Nueva fecha"
