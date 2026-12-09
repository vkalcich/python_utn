from config.uow import AbstractUnitOfWork
from dto.UsuarioDTO import UsuarioCreateDto, UsuarioUpdateDto
from entities.Busqueda import FiltroEventos
from entities.Usuario import Usuario
from exceptions.DomainException import ConflictoException, PermisoException, RecursoNoEncontradoException
from security.PasswordHasher import PasswordHasher


class UsuarioService:
    def __init__(self, uow: AbstractUnitOfWork, hasher: PasswordHasher):
        self.uow = uow
        self.hasher = hasher

    async def getUsuarios(self) -> list[Usuario]:
        async with self.uow:
            return await self.uow.usuarioRepository.findAll()

    async def getUsuario(self, usuarioId: int) -> Usuario:
        async with self.uow:
            return await self._buscar(usuarioId)

    async def crearUsuario(self, dto: UsuarioCreateDto) -> Usuario:
        async with self.uow:
            if await self.uow.usuarioRepository.getByEmail(dto.email):
                raise ConflictoException(f"Ya existe un usuario con el email {dto.email}")
            usuario = Usuario(nombre=dto.nombre, apellido=dto.apellido, email=dto.email, rol=dto.rol,
                              passwordHash=self.hasher.hash(dto.password))
            return await self.uow.usuarioRepository.save(usuario)

    async def actualizarUsuario(self, usuarioId: int, dto: UsuarioUpdateDto, actor: Usuario) -> Usuario:
        self._verificarMismoUsuario(usuarioId, actor)
        async with self.uow:
            usuario = await self._buscar(usuarioId)
            otro = await self.uow.usuarioRepository.getByEmail(dto.email)
            if otro and otro.id != usuarioId:
                raise ConflictoException(f"Ya existe un usuario con el email {dto.email}")
            usuario.nombre = dto.nombre
            usuario.apellido = dto.apellido
            usuario.email = dto.email
            return await self.uow.usuarioRepository.update(usuario)

    async def eliminarUsuario(self, usuarioId: int, actor: Usuario) -> None:
        self._verificarMismoUsuario(usuarioId, actor)
        async with self.uow:
            await self._buscar(usuarioId)
            if await self.uow.ventaRepository.findByUsuario(usuarioId):
                raise ConflictoException("No se puede eliminar un usuario que tiene compras registradas")
            eventos = await self.uow.eventoRepository.buscar(
                FiltroEventos(organizadorId=usuarioId, incluirPasados=True, tamanio=1)
            )
            if eventos.total > 0:
                raise ConflictoException("No se puede eliminar un organizador que tiene eventos")
            await self.uow.usuarioRepository.delete(usuarioId)

    @staticmethod
    def _verificarMismoUsuario(usuarioId: int, actor: Usuario) -> None:
        if actor.id != usuarioId:
            raise PermisoException("Solo podés modificar o eliminar tu propio usuario")

    async def _buscar(self, usuarioId: int) -> Usuario:
        """Debe llamarse dentro de un 'async with self.uow'."""
        usuario = await self.uow.usuarioRepository.getById(usuarioId)
        if usuario is None:
            raise RecursoNoEncontradoException(f"No se encontró el usuario {usuarioId}")
        return usuario
