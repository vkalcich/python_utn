from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from config.dependencies import UsuarioActualDep, authServiceDep
from config.settings import JWT_EXPIRE_MINUTES
from dto.AuthDTO import TokenDto
from dto.UsuarioDTO import UsuarioResponseDto
from mappers.UsuarioMapper import UsuarioMapper

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


@router.post("/login", summary="Iniciar sesión y obtener un token de acceso")
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], authService: authServiceDep) -> TokenDto:
    """Formulario OAuth2 estándar: en `username` va el **email**. Es lo que usa el botón
    *Authorize* de Swagger. El token se envía luego en el header `Authorization: Bearer <token>`."""
    token = await authService.login(form.username, form.password)
    return TokenDto(access_token=token, expires_in=JWT_EXPIRE_MINUTES * 60)


@router.get("/me", summary="Usuario autenticado")
async def me(usuario: UsuarioActualDep) -> UsuarioResponseDto:
    return UsuarioMapper.toResponseDto(usuario)
