from config.uow import AbstractUnitOfWork
from entities.Usuario import Usuario
from exceptions.DomainException import NoAutenticadoException
from security.PasswordHasher import PasswordHasher
from security.TokenService import TokenService


class AuthService:
    def __init__(self, uow: AbstractUnitOfWork, hasher: PasswordHasher, tokenService: TokenService):
        self.uow = uow
        self.hasher = hasher
        self.tokenService = tokenService

    async def login(self, email: str, password: str) -> str:
        async with self.uow:
            usuario = await self.uow.usuarioRepository.getByEmail(email)
        # Mismo mensaje si el email no existe o si la contraseña es incorrecta
        if not self.hasher.verificar(password, usuario.passwordHash if usuario else None):
            raise NoAutenticadoException("Email o contraseña incorrectos")
        return self.tokenService.generar(usuario)

    async def usuarioDelToken(self, token: str) -> Usuario:
        usuarioId = self.tokenService.obtenerUsuarioId(token)
        async with self.uow:
            # Se busca en la base (y no se confía solo en el token) por si el usuario fue eliminado
            usuario = await self.uow.usuarioRepository.getById(usuarioId)
        if usuario is None:
            raise NoAutenticadoException("El usuario del token ya no existe")
        return usuario
