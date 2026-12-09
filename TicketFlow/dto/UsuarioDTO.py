from typing import Annotated

from pydantic import BaseModel, EmailStr, Field

from enums.RolEnum import Rol


class UsuarioUpdateDto(BaseModel):
    """Datos que el usuario puede modificar de su perfil (el rol no se cambia)."""
    nombre: Annotated[str, Field(min_length=2)]
    apellido: Annotated[str, Field(min_length=2)]
    email: EmailStr


class UsuarioCreateDto(UsuarioUpdateDto):
    """Registro: al registrarse se define si es Organizador o Cliente."""
    password: Annotated[str, Field(min_length=8, max_length=128)]
    rol: Rol

    model_config = {
        "json_schema_extra": {
            "examples": [{"nombre": "Ana", "apellido": "Pérez", "email": "ana@mail.com",
                          "password": "unaClaveSegura", "rol": "Cliente"}]
        }
    }


class UsuarioResponseDto(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: str
    rol: Rol
