from dataclasses import replace

from entities.Usuario import Usuario
from repository.memory.MemoryStore import MemoryStore


class UsuarioRepositoryMemory:
    def __init__(self, store: MemoryStore):
        self.store = store

    async def findAll(self) -> list[Usuario]:
        return [replace(u) for u in self.store.usuarios.values()]

    async def getById(self, usuarioId: int) -> Usuario | None:
        usuario = self.store.usuarios.get(usuarioId)
        return replace(usuario) if usuario else None

    async def getByEmail(self, email: str) -> Usuario | None:
        for usuario in self.store.usuarios.values():
            if usuario.email == email:
                return replace(usuario)
        return None

    async def save(self, usuario: Usuario) -> Usuario:
        nuevo = replace(usuario, id=self.store.nextId("usuarios"))
        self.store.usuarios[nuevo.id] = nuevo
        return replace(nuevo)

    async def update(self, usuario: Usuario) -> Usuario:
        self.store.usuarios[usuario.id] = replace(usuario)
        return replace(usuario)

    async def delete(self, usuarioId: int) -> None:
        self.store.usuarios.pop(usuarioId, None)
