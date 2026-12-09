"""Tests de la capa de servicios: usuarios."""
import pytest

from dto.UsuarioDTO import UsuarioCreateDto, UsuarioUpdateDto
from enums.RolEnum import Rol
from exceptions.DomainException import ConflictoException, PermisoException


def _registro(email="ana@mail.com", rol=Rol.CLIENTE) -> UsuarioCreateDto:
    return UsuarioCreateDto(nombre="Ana", apellido="Pérez", email=email, password="claveSegura123", rol=rol)


async def test_crear_usuario_con_rol_guarda_la_password_hasheada(usuarioService, hasher):
    usuario = await usuarioService.crearUsuario(_registro(rol=Rol.ORGANIZADOR))

    assert usuario.id is not None
    assert usuario.esOrganizador
    assert usuario.passwordHash != "claveSegura123"
    assert hasher.verificar("claveSegura123", usuario.passwordHash)


async def test_no_se_permite_email_duplicado(usuarioService):
    await usuarioService.crearUsuario(_registro())

    with pytest.raises(ConflictoException):
        await usuarioService.crearUsuario(_registro())


def test_password_corta_es_invalida():
    with pytest.raises(ValueError):
        UsuarioCreateDto(nombre="Ana", apellido="Pérez", email="a@b.com", password="corta", rol=Rol.CLIENTE)


async def test_no_se_puede_modificar_ni_eliminar_otro_usuario(usuarioService, cliente, organizador):
    dto = UsuarioUpdateDto(nombre="Xx", apellido="Yy", email="x@mail.com")

    with pytest.raises(PermisoException):
        await usuarioService.actualizarUsuario(organizador.id, dto, cliente)
    with pytest.raises(PermisoException):
        await usuarioService.eliminarUsuario(organizador.id, cliente)


async def test_el_usuario_modifica_su_perfil(usuarioService, cliente):
    dto = UsuarioUpdateDto(nombre="Ana María", apellido="Pérez", email="anamaria@mail.com")

    actualizado = await usuarioService.actualizarUsuario(cliente.id, dto, cliente)

    assert actualizado.nombre == "Ana María"
    assert actualizado.rol == Rol.CLIENTE  # el rol no cambia


async def test_organizador_con_eventos_no_se_puede_eliminar(usuarioService, organizador, evento):
    with pytest.raises(ConflictoException, match="eventos"):
        await usuarioService.eliminarUsuario(organizador.id, organizador)
