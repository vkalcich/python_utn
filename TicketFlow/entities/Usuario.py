from dataclasses import dataclass, field

from enums.RolEnum import Rol


@dataclass
class Usuario:
    nombre: str
    apellido: str
    email: str
    rol: Rol
    passwordHash: str = field(default="", repr=False)  # repr=False: que no aparezca en logs
    id: int | None = None

    @property
    def esCliente(self) -> bool:
        return self.rol == Rol.CLIENTE

    @property
    def esOrganizador(self) -> bool:
        return self.rol == Rol.ORGANIZADOR
