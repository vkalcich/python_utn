from pathlib import Path
from typing import Protocol


class BannerStorage(Protocol):
    """Dónde se guardan físicamente las imágenes. Hoy en disco; mañana podría ser S3."""
    def guardar(self, nombreArchivo: str, contenido: bytes) -> None: ...
    def eliminar(self, nombreArchivo: str) -> None: ...


class LocalBannerStorage:
    def __init__(self, directorio: Path):
        self.directorio = directorio
        self.directorio.mkdir(parents=True, exist_ok=True)

    def guardar(self, nombreArchivo: str, contenido: bytes) -> None:
        (self.directorio / nombreArchivo).write_bytes(contenido)

    def eliminar(self, nombreArchivo: str) -> None:
        (self.directorio / nombreArchivo).unlink(missing_ok=True)


class MemoryBannerStorage:
    """Para tests: guarda los archivos en un diccionario."""
    def __init__(self):
        self.archivos: dict[str, bytes] = {}

    def guardar(self, nombreArchivo: str, contenido: bytes) -> None:
        self.archivos[nombreArchivo] = contenido

    def eliminar(self, nombreArchivo: str) -> None:
        self.archivos.pop(nombreArchivo, None)
