"""Tests de la capa de servicios: búsqueda con filtros, orden y paginación."""
from datetime import date, datetime, time, timedelta

import pytest

from dto.BusquedaDTO import BusquedaEventosDto
from entities.Evento import Evento
from entities.Sector import Sector
from enums.CategoriaEnum import Categoria

HOY = date.today()


def _dia(dias: int, hora: int = 21) -> datetime:
    return datetime.combine(HOY + timedelta(days=dias), time(hora))


@pytest.fixture
async def cartelera(uow, organizador) -> dict[str, Evento]:
    """Cinco eventos futuros y uno pasado, con distintas categorías, fechas y precios."""
    datos = [
        ("Rock",        Categoria.MUSICA,      _dia(10), 3000),
        ("Jazz",        Categoria.MUSICA,      _dia(20), 1000),
        ("Hamlet",      Categoria.TEATRO,      _dia(15), 2000),
        ("PyCon",       Categoria.CONFERENCIA, _dia(5),  0),
        ("Tango",       Categoria.MUSICA,      _dia(30), 5000),
        ("Ya pasó",     Categoria.MUSICA,      _dia(-3), 100),
    ]
    eventos = {}
    for nombre, categoria, fecha, precio in datos:
        # Se arma directo (sin Evento.crear) para poder cargar también un evento pasado
        evento = Evento(nombre=nombre, categoria=categoria, fecha=fecha, organizadorId=organizador.id,
                        sectores=[Sector(nombre="General", precio=precio, capacidad=10, stock=10),
                                  Sector(nombre="VIP", precio=precio + 10000, capacidad=5, stock=5)])
        eventos[nombre] = await uow.eventoRepository.save(evento)
    return eventos


def _nombres(pagina) -> list[str]:
    return [e.nombre for e in pagina.items]


async def test_sin_filtros_devuelve_solo_eventos_futuros_ordenados_por_fecha(eventoService, cartelera):
    pagina = await eventoService.buscarEventos(BusquedaEventosDto())

    assert _nombres(pagina) == ["PyCon", "Rock", "Hamlet", "Jazz", "Tango"]
    assert pagina.total == 5


async def test_filtro_por_categoria(eventoService, cartelera):
    pagina = await eventoService.buscarEventos(BusquedaEventosDto(categoria=Categoria.MUSICA))

    assert _nombres(pagina) == ["Rock", "Jazz", "Tango"]


async def test_filtro_por_rango_de_fechas_inclusivo(eventoService, cartelera):
    dto = BusquedaEventosDto(fecha_desde=HOY + timedelta(days=10), fecha_hasta=HOY + timedelta(days=20))

    pagina = await eventoService.buscarEventos(dto)

    assert _nombres(pagina) == ["Rock", "Hamlet", "Jazz"]  # el día 20 a las 21 hs entra


async def test_orden_por_precio_descendente_usa_el_sector_mas_barato(eventoService, cartelera):
    dto = BusquedaEventosDto(orden="precio", direccion="desc")

    pagina = await eventoService.buscarEventos(dto)

    assert _nombres(pagina) == ["Tango", "Rock", "Hamlet", "Jazz", "PyCon"]
    assert [e.precioDesde for e in pagina.items] == [5000, 3000, 2000, 1000, 0]


async def test_paginacion(eventoService, cartelera):
    pagina1 = await eventoService.buscarEventos(BusquedaEventosDto(tamanio=2, pagina=1))
    pagina3 = await eventoService.buscarEventos(BusquedaEventosDto(tamanio=2, pagina=3))

    assert _nombres(pagina1) == ["PyCon", "Rock"]
    assert _nombres(pagina3) == ["Tango"]
    assert pagina1.total == 5
    assert pagina1.paginas == 3


async def test_filtros_combinados(eventoService, cartelera):
    dto = BusquedaEventosDto(categoria=Categoria.MUSICA, fecha_hasta=HOY + timedelta(days=25),
                             orden="precio", direccion="asc")

    pagina = await eventoService.buscarEventos(dto)

    assert _nombres(pagina) == ["Jazz", "Rock"]


def test_rango_de_fechas_invertido_es_invalido():
    with pytest.raises(ValueError, match="fecha_desde"):
        BusquedaEventosDto(fecha_desde=HOY + timedelta(days=10), fecha_hasta=HOY)


async def test_eventos_de_organizador_incluye_pasados(eventoService, cartelera, organizador):
    pagina = await eventoService.eventosDeOrganizador(organizador.id, pagina=1, tamanio=50)

    assert pagina.total == 6
    assert "Ya pasó" in _nombres(pagina)
