"""Tests de la subida de banners: validación de formato y tamaño."""
import pytest

from exceptions.DomainException import (
    ArchivoDemasiadoGrandeException, FormatoNoSoportadoException, PermisoException,
)
from tests.conftest import BANNER_MAX_BYTES

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 100
WEBP = b"RIFF\x00\x00\x00\x00WEBPVP8 " + b"\x00" * 100


@pytest.mark.parametrize("contenido, tipo, extension", [
    (PNG, "image/png", "png"), (JPG, "image/jpeg", "jpg"), (WEBP, "image/webp", "webp"),
])
async def test_subir_banner_valido(eventoService, organizador, bannerStorage, evento, contenido, tipo, extension):
    actualizado = await eventoService.subirBanner(evento.id, contenido, tipo, organizador)

    assert actualizado.banner.endswith(f".{extension}")
    assert bannerStorage.archivos[actualizado.banner] == contenido


async def test_formato_no_permitido(eventoService, organizador, evento):
    with pytest.raises(FormatoNoSoportadoException):
        await eventoService.subirBanner(evento.id, b"%PDF-1.7 no es una imagen", "application/pdf", organizador)


async def test_archivo_renombrado_no_engania_a_la_validacion(eventoService, organizador, evento):
    # Un PDF renombrado a .png que dice ser image/png
    with pytest.raises(FormatoNoSoportadoException):
        await eventoService.subirBanner(evento.id, b"%PDF-1.7 no es una imagen", "image/png", organizador)


async def test_tipo_declarado_distinto_al_contenido(eventoService, organizador, evento):
    with pytest.raises(FormatoNoSoportadoException, match="no coincide"):
        await eventoService.subirBanner(evento.id, JPG, "image/png", organizador)


async def test_archivo_demasiado_grande(eventoService, organizador, bannerStorage, evento):
    grande = b"\x89PNG\r\n\x1a\n" + b"\x00" * BANNER_MAX_BYTES

    with pytest.raises(ArchivoDemasiadoGrandeException):
        await eventoService.subirBanner(evento.id, grande, "image/png", organizador)
    assert bannerStorage.archivos == {}


async def test_reemplazar_banner_borra_el_anterior(eventoService, organizador, bannerStorage, evento):
    primero = await eventoService.subirBanner(evento.id, PNG, "image/png", organizador)
    segundo = await eventoService.subirBanner(evento.id, JPG, "image/jpeg", organizador)

    assert primero.banner not in bannerStorage.archivos
    assert list(bannerStorage.archivos) == [segundo.banner]


async def test_otro_organizador_no_puede_subir_el_banner(eventoService, otroOrganizador, evento):
    with pytest.raises(PermisoException):
        await eventoService.subirBanner(evento.id, PNG, "image/png", otroOrganizador)
