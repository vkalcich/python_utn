from dataclasses import dataclass, field
from datetime import datetime

from entities.Sector import Sector
from enums.CategoriaEnum import Categoria
from exceptions.DomainException import (
    ConflictoException,
    RecursoNoEncontradoException,
    ValidacionException,
)


@dataclass
class Evento:
    nombre: str
    fecha: datetime
    descripcion: str = ""
    categoria: Categoria = Categoria.OTRO
    organizadorId: int | None = None  # None solo en eventos cargados antes de existir organizadores
    banner: str | None = None  # nombre del archivo de la imagen promocional
    sectores: list[Sector] = field(default_factory=list)
    id: int | None = None

    # ---------- creación y modificación ----------

    @staticmethod
    def _validarFecha(fecha: datetime) -> None:
        if fecha <= datetime.now():
            raise ValidacionException("La fecha del evento no puede estar en el pasado")

    @classmethod
    def crear(cls, nombre: str, fecha: datetime, sectores: list[Sector], organizadorId: int,
              descripcion: str = "", categoria: Categoria = Categoria.OTRO) -> Evento:
        cls._validarFecha(fecha)
        if not sectores:
            raise ValidacionException("El evento debe tener al menos un sector")
        evento = cls(nombre=nombre, fecha=fecha, descripcion=descripcion,
                     categoria=categoria, organizadorId=organizadorId)
        for sector in sectores:
            evento.agregarSector(sector)
        return evento

    def actualizar(self, nombre: str, fecha: datetime, descripcion: str, categoria: Categoria) -> None:
        """Datos generales del evento. Precios y capacidades se modifican por sector."""
        self._validarFecha(fecha)
        self.nombre = nombre
        self.fecha = fecha
        self.descripcion = descripcion
        self.categoria = categoria

    # ---------- sectores ----------

    def getSector(self, sectorId: int) -> Sector:
        for sector in self.sectores:
            if sector.id == sectorId:
                return sector
        raise RecursoNoEncontradoException(f"El evento {self.id} no tiene el sector {sectorId}")

    def _validarNombreUnico(self, nombre: str, excluirId: int | None = None) -> None:
        for sector in self.sectores:
            if sector.nombre.lower() == nombre.strip().lower() and (excluirId is None or sector.id != excluirId):
                raise ConflictoException(f"El evento ya tiene un sector llamado '{sector.nombre}'")

    def agregarSector(self, sector: Sector) -> None:
        self._validarNombreUnico(sector.nombre)
        sector.eventoId = self.id
        self.sectores.append(sector)

    def actualizarSector(self, sectorId: int, nombre: str, precio: int, capacidad: int) -> Sector:
        sector = self.getSector(sectorId)
        self._validarNombreUnico(nombre, excluirId=sectorId)
        sector.actualizar(nombre=nombre, precio=precio, capacidad=capacidad)
        return sector

    def quitarSector(self, sectorId: int) -> Sector:
        sector = self.getSector(sectorId)
        if sector.entradasVendidas > 0:
            raise ConflictoException(
                f"No se puede eliminar el sector '{sector.nombre}': ya tiene {sector.entradasVendidas} entradas vendidas"
            )
        if len(self.sectores) == 1:
            raise ConflictoException("El evento debe tener al menos un sector")
        self.sectores.remove(sector)
        return sector

    # ---------- datos calculados ----------

    @property
    def capacidad(self) -> int:
        return sum(s.capacidad for s in self.sectores)

    @property
    def stock(self) -> int:
        return sum(s.stock for s in self.sectores)

    @property
    def entradasVendidas(self) -> int:
        return sum(s.entradasVendidas for s in self.sectores)

    @property
    def agotado(self) -> bool:
        return all(s.agotado for s in self.sectores)

    @property
    def estado(self) -> str:
        return "agotado" if self.agotado else "disponible"

    @property
    def precioDesde(self) -> int:
        return min(s.precio for s in self.sectores)

    @property
    def yaPaso(self) -> bool:
        return self.fecha <= datetime.now()
