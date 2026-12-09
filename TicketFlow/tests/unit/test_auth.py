"""Tests de autenticación: login, emisión y validación de tokens JWT."""
from datetime import datetime, timezone

import jwt
import pytest

from dto.UsuarioDTO import UsuarioCreateDto
from enums.RolEnum import Rol
from exceptions.DomainException import NoAutenticadoException
from security.TokenService import TokenService


@pytest.fixture
async def registrado(usuarioService):
    return await usuarioService.crearUsuario(
        UsuarioCreateDto(nombre="Ana", apellido="Pérez", email="ana@mail.com", password="claveSegura123",
                         rol=Rol.CLIENTE)
    )


async def test_login_correcto_devuelve_un_token_del_usuario(authService, tokenService, registrado):
    token = await authService.login("ana@mail.com", "claveSegura123")

    assert tokenService.obtenerUsuarioId(token) == registrado.id
    usuario = await authService.usuarioDelToken(token)
    assert usuario.email == "ana@mail.com"


async def test_login_con_password_incorrecta(authService, registrado):
    with pytest.raises(NoAutenticadoException, match="Email o contraseña incorrectos"):
        await authService.login("ana@mail.com", "otraClave")


async def test_login_con_email_inexistente_da_el_mismo_error(authService, registrado):
    # Mismo mensaje: no se revela si el email está registrado
    with pytest.raises(NoAutenticadoException, match="Email o contraseña incorrectos"):
        await authService.login("nadie@mail.com", "claveSegura123")


def test_token_vencido(tokenService, cliente):
    vencido = TokenService(tokenService.secret, tokenService.algoritmo, expiraMinutos=-1).generar(cliente)

    with pytest.raises(NoAutenticadoException, match="vencido"):
        tokenService.obtenerUsuarioId(vencido)


def test_token_firmado_con_otra_clave_es_invalido(tokenService, cliente):
    falso = TokenService("otra-clave-secreta-de-un-atacante-0123456789", "HS256", 60).generar(cliente)

    with pytest.raises(NoAutenticadoException, match="inválido"):
        tokenService.obtenerUsuarioId(falso)


def test_token_sin_vencimiento_es_invalido(tokenService):
    sinExp = jwt.encode({"sub": "1", "iat": datetime.now(timezone.utc)}, tokenService.secret, algorithm="HS256")

    with pytest.raises(NoAutenticadoException):
        tokenService.obtenerUsuarioId(sinExp)


async def test_token_de_usuario_eliminado(authService, tokenService, uow, registrado):
    token = tokenService.generar(registrado)
    await uow.usuarioRepository.delete(registrado.id)

    with pytest.raises(NoAutenticadoException, match="ya no existe"):
        await authService.usuarioDelToken(token)
