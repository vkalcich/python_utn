"""Tests de la capa de servicios: historial de ventas del evento y del cliente."""
import pytest

from dto.VentaDTO import VentaDto
from exceptions.DomainException import PermisoException
from service.VentaService import VentaService


async def _comprar(uow, cliente, evento, sector, cantidad):
    return await VentaService(uow).vender(
        VentaDto(id_evento=evento.id, id_sector=sector.id, cantidad_entradas=cantidad), cliente
    )


async def test_historial_de_ventas_del_evento_con_resumen_por_sector(uow, organizador, cliente, evento, campo, vip):
    await _comprar(uow, cliente, evento, campo, 3)
    await _comprar(uow, cliente, evento, vip, 1)
    await _comprar(uow, cliente, evento, campo, 1)

    historial = await VentaService(uow).historialEvento(evento.id, organizador)

    assert len(historial.ventas) == 3
    assert historial.entradasVendidas == 5
    assert historial.recaudacionTotal == 4 * 1000 + 1 * 5000
    resumen = {s.sector: (s.entradasVendidas, s.recaudacion) for s in historial.porSector}
    assert resumen == {"Campo": (4, 4000), "VIP": (1, 5000)}


async def test_historial_del_evento_sin_ventas_muestra_los_sectores_en_cero(uow, organizador, evento):
    historial = await VentaService(uow).historialEvento(evento.id, organizador)

    assert historial.entradasVendidas == 0
    assert [(s.sector, s.entradasVendidas) for s in historial.porSector] == [("Campo", 0), ("VIP", 0)]


async def test_historial_del_cliente_incluye_evento_y_sector(uow, cliente, evento, vip):
    await _comprar(uow, cliente, evento, vip, 2)

    entradas = await VentaService(uow).historialCliente(cliente.id)

    assert len(entradas) == 1
    assert entradas[0].evento == "Soda Stereo"
    assert entradas[0].sector == "VIP"
    assert entradas[0].fechaEvento == evento.fecha
    assert entradas[0].venta.total == 10000


async def test_otro_organizador_no_ve_el_historial_de_ventas(uow, otroOrganizador, evento):
    with pytest.raises(PermisoException):
        await VentaService(uow).historialEvento(evento.id, otroOrganizador)
