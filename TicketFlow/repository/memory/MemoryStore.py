from dataclasses import dataclass, field

from entities.Evento import Evento
from entities.Usuario import Usuario
from entities.Venta import Venta


@dataclass
class MemoryStore:
    """'Base de datos' en memoria: diccionarios por id más contadores para generar ids."""
    eventos: dict[int, Evento] = field(default_factory=dict)
    usuarios: dict[int, Usuario] = field(default_factory=dict)
    ventas: dict[int, Venta] = field(default_factory=dict)
    _secuencias: dict[str, int] = field(default_factory=dict)

    def nextId(self, tabla: str) -> int:
        self._secuencias[tabla] = self._secuencias.get(tabla, 0) + 1
        return self._secuencias[tabla]
