from dto.UsuarioDTO import UsuarioResponseDto
from entities.Usuario import Usuario
from enums.RolEnum import Rol
from models.UsuarioModel import UsuarioModel


class UsuarioMapper:

    @staticmethod
    def toModel(usuario: Usuario) -> UsuarioModel:
        return UsuarioModel(
            id=usuario.id,
            nombre=usuario.nombre,
            apellido=usuario.apellido,
            email=usuario.email,
            rol=usuario.rol.value,
            password_hash=usuario.passwordHash
        )

    @staticmethod
    def toEntity(model: UsuarioModel) -> Usuario:
        return Usuario(
            id=model.id,
            nombre=model.nombre,
            apellido=model.apellido,
            email=model.email,
            rol=Rol(model.rol),
            passwordHash=model.password_hash
        )

    @staticmethod
    def toResponseDto(usuario: Usuario) -> UsuarioResponseDto:
        return UsuarioResponseDto(
            id=usuario.id,
            nombre=usuario.nombre,
            apellido=usuario.apellido,
            email=usuario.email,
            rol=usuario.rol
        )
