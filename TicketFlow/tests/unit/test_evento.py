"""Tests de la capa de dominio: reglas de negocio de Evento y Sector."""
from datetime import datetime, timedelta

import pytest

from entities.Evento import Evento
from entities.Sector import Sector
from enums.CategoriaEnum import Categoria
from exceptions.DomainException import ConflictoException, ValidacionException


def _evento(fecha, *sectores: Sector) -> Evento:
    return Evento.crear(nombre="Recital", fecha=fecha, sectores=list(sectores), organizadorId=1)


# ---------- Sector ----------

def test_crear_sector_inicializa_stock_igual_a_capacidad():
    sector = Sector.crear(nombre="Campo", precio=500, capacidad=100)

    assert sector.stock == 100
    assert sector.entradasVendidas == 0
    assert not sector.agotado


@pytest.mark.parametrize("capacidad", [0, -10])
def test_no_se_puede_crear_sector_con_capacidad_cero_o_negativa(capacidad):
    with pytest.raises(ValidacionException, match="capacidad"):
        Sector.crear(nombre="Campo", precio=500, capacidad=capacidad)


def test_actualizar_sector_mantiene_las_entradas_vendidas():
    sector = Sector(nombre="Campo", precio=500, capacidad=10, stock=4)  # 6 vendidas

    sector.actualizar(nombre="Campo", precio=800, capacidad=20)

    assert sector.stock == 14
    assert sector.entradasVendidas == 6
    assert sector.precio == 800


def test_no_se_puede_bajar_capacidad_del_sector_por_debajo_de_lo_vendido():
    sector = Sector(nombre="Campo", precio=500, capacidad=10, stock=4)  # 6 vendidas

    with pytest.raises(ValidacionException, match="vendidas"):
        sector.actualizar(nombre="Campo", precio=500, capacidad=5)


# ---------- Evento ----------

def test_no_se_puede_crear_evento_con_fecha_en_el_pasado():
    ayer = datetime.now() - timedelta(days=1)

    with pytest.raises(ValidacionException, match="pasado"):
        _evento(ayer, Sector.crear(nombre="Campo", precio=500, capacidad=10))


def test_no_se_puede_crear_evento_sin_sectores(fechaFutura):
    with pytest.raises(ValidacionException, match="al menos un sector"):
        _evento(fechaFutura)


def test_no_se_permiten_sectores_con_el_mismo_nombre(fechaFutura):
    with pytest.raises(ConflictoException, match="Campo"):
        _evento(
            fechaFutura,
            Sector.crear(nombre="Campo", precio=500, capacidad=10),
            Sector.crear(nombre="campo", precio=900, capacidad=5),
        )


def test_capacidad_precio_y_estado_del_evento_se_calculan_desde_los_sectores(fechaFutura):
    evento = Evento(nombre="Recital", fecha=fechaFutura, sectores=[
        Sector(nombre="Campo", precio=1000, capacidad=100, stock=0, id=1),
        Sector(nombre="Platea", precio=3000, capacidad=50, stock=20, id=2),
    ])

    assert evento.capacidad == 150
    assert evento.stock == 20
    assert evento.entradasVendidas == 130
    assert evento.precioDesde == 1000
    assert not evento.agotado  # Campo agotado, pero queda Platea


def test_evento_agotado_cuando_todos_los_sectores_se_agotan(fechaFutura):
    evento = Evento(nombre="Recital", fecha=fechaFutura, sectores=[
        Sector(nombre="Campo", precio=1000, capacidad=100, stock=0, id=1),
        Sector(nombre="Platea", precio=3000, capacidad=50, stock=0, id=2),
    ])

    assert evento.agotado


def test_no_se_puede_quitar_un_sector_con_ventas(fechaFutura):
    evento = Evento(nombre="Recital", fecha=fechaFutura, sectores=[
        Sector(nombre="Campo", precio=1000, capacidad=100, stock=90, id=1),
        Sector(nombre="Platea", precio=3000, capacidad=50, stock=50, id=2),
    ])

    with pytest.raises(ConflictoException, match="vendidas"):
        evento.quitarSector(1)


def test_no_se_puede_quitar_el_ultimo_sector(fechaFutura):
    evento = Evento(nombre="Recital", fecha=fechaFutura, sectores=[
        Sector(nombre="Campo", precio=1000, capacidad=100, stock=100, id=1),
    ])

    with pytest.raises(ConflictoException, match="al menos un sector"):
        evento.quitarSector(1)


def test_crear_evento_guarda_categoria_descripcion_y_organizador(fechaFutura):
    evento = Evento.crear(nombre="Hamlet", descripcion="Obra clásica", categoria=Categoria.TEATRO,
                          fecha=fechaFutura, organizadorId=7,
                          sectores=[Sector.crear(nombre="Platea", precio=500, capacidad=10)])

    assert evento.categoria == Categoria.TEATRO
    assert evento.descripcion == "Obra clásica"
    assert evento.organizadorId == 7
    assert evento.estado == "disponible"


def test_estado_agotado(fechaFutura):
    evento = Evento(nombre="Recital", fecha=fechaFutura, sectores=[
        Sector(nombre="Campo", precio=1000, capacidad=10, stock=0, id=1),
    ])

    assert evento.estado == "agotado"
