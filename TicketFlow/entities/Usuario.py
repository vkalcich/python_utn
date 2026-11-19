from dataclasses import dataclass
from enums import RolEnum


@dataclass
class Usuario:
    id: int
    nombre: str
    apellido: str
    email: str
    rol: RolEnum = RolEnum.CLIENTE | None
