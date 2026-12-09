"""Tests de la capa de servicios: compra de entradas por sector."""
import asyncio

import pytest

from dto.VentaDTO import VentaDto
from exceptions.DomainException import PermisoException, RecursoNoEncontradoException, SinStockException
from service.VentaService import VentaService


def _compra(evento, sector, cantidad) -> VentaDto:
    return VentaDto(id_evento=evento.id, id_sector=sector.id, cantidad_entradas=cantidad)


async def _stock(uow, evento, sector) -> int:
    return (await uow.eventoRepository.getById(evento.id)).getSector(sector.id).stock


async def test_compra_usa_el_precio_del_sector_y_descuenta_solo_ese_sector(uow, cliente, evento, campo, vip):
    venta = await VentaService(uow).vender(_compra(evento, vip, 2), cliente)

    assert venta.sectorId == vip.id
    assert venta.precioUnitario == 5000
    assert venta.total == 10000
    assert await _stock(uow, evento, vip) == 0
    assert await _stock(uow, evento, campo) == 5  # el otro sector no se toca


async def test_cambiar_el_precio_no_afecta_ventas_anteriores(uow, cliente, evento, campo):
    venta = await VentaService(uow).vender(_compra(evento, campo, 1), cliente)
    campo.precio = 9999
    await uow.sectorRepository.update(campo)

    ventas = await uow.ventaRepository.findByUsuario(cliente.id)
    assert ventas[0].id == venta.id
    assert ventas[0].precioUnitario == 1000


async def test_sector_agotado_rechaza_la_compra_pero_otros_sectores_siguen_disponibles(uow, cliente, evento, campo, vip):
    service = VentaService(uow)
    await service.vender(_compra(evento, vip, 2), cliente)  # VIP agotado

    with pytest.raises(SinStockException, match="VIP"):
        await service.vender(_compra(evento, vip, 1), cliente)

    venta = await service.vender(_compra(evento, campo, 1), cliente)
    assert venta.id is not None


async def test_compra_sin_stock_suficiente_no_descuenta_nada(uow, cliente, evento, campo):
    service = VentaService(uow)
    await service.vender(_compra(evento, campo, 4), cliente)  # queda 1

    with pytest.raises(SinStockException):
        await service.vender(_compra(evento, campo, 2), cliente)

    assert await _stock(uow, evento, campo) == 1


async def test_compras_simultaneas_no_generan_sobreventa(uow, cliente, evento, campo):
    service = VentaService(uow)
    dto = _compra(evento, campo, 1)

    resultados = await asyncio.gather(*(service.vender(dto, cliente) for _ in range(10)), return_exceptions=True)

    exitosas = [r for r in resultados if not isinstance(r, Exception)]
    rechazadas = [r for r in resultados if isinstance(r, SinStockException)]
    assert len(exitosas) == campo.capacidad
    assert len(rechazadas) == 10 - campo.capacidad
    assert await _stock(uow, evento, campo) == 0


async def test_un_organizador_no_puede_comprar(uow, organizador, evento, campo):
    with pytest.raises(PermisoException):
        await VentaService(uow).vender(_compra(evento, campo, 1), organizador)


async def test_compra_de_evento_inexistente(uow, cliente):
    dto = VentaDto(id_evento=999, id_sector=1, cantidad_entradas=1)

    with pytest.raises(RecursoNoEncontradoException):
        await VentaService(uow).vender(dto, cliente)


async def test_compra_con_sector_de_otro_evento(uow, cliente, evento):
    dto = VentaDto(id_evento=evento.id, id_sector=999, cantidad_entradas=1)

    with pytest.raises(RecursoNoEncontradoException, match="sector"):
        await VentaService(uow).vender(dto, cliente)
