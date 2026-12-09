from datetime import datetime, time, timedelta
from uuid import uuid4

from config.uow import AbstractUnitOfWork
from dto.BusquedaDTO import BusquedaEventosDto
from dto.EventoDTO import EventoCreateDto, EventoUpdateDto
from dto.SectorDTO import SectorCreateDto, SectorUpdateDto
from entities.Busqueda import FiltroEventos, Pagina
from entities.Evento import Evento
from entities.Sector import Sector
from entities.Usuario import Usuario
from exceptions.DomainException import ConflictoException, PermisoException, RecursoNoEncontradoException
from service.ImagenValidator import validarImagen
from storage.BannerStorage import BannerStorage


class EventoService:
    def __init__(self, uow: AbstractUnitOfWork, bannerStorage: BannerStorage, bannerMaxBytes: int):
        self.uow = uow
        self.bannerStorage = bannerStorage
        self.bannerMaxBytes = bannerMaxBytes

    # ---------- consultas ----------

    async def buscarEventos(self, dto: BusquedaEventosDto) -> Pagina[Evento]:
        filtro = FiltroEventos(
            categoria=dto.categoria,
            # El rango se recibe con fechas inclusivas y se convierte a [desde 00:00, hasta+1 00:00)
            fechaDesde=datetime.combine(dto.fecha_desde, time.min) if dto.fecha_desde else None,
            fechaHasta=datetime.combine(dto.fecha_hasta + timedelta(days=1), time.min) if dto.fecha_hasta else None,
            orden=dto.orden,
            direccion=dto.direccion,
            pagina=dto.pagina,
            tamanio=dto.tamanio,
        )
        async with self.uow:
            return await self.uow.eventoRepository.buscar(filtro)

    async def eventosDeOrganizador(self, organizadorId: int, pagina: int, tamanio: int) -> Pagina[Evento]:
        """Todos los eventos del organizador, incluidos los que ya pasaron."""
        async with self.uow:
            if await self.uow.usuarioRepository.getById(organizadorId) is None:
                raise RecursoNoEncontradoException(f"No se encontró el usuario {organizadorId}")
            filtro = FiltroEventos(organizadorId=organizadorId, incluirPasados=True, pagina=pagina, tamanio=tamanio)
            return await self.uow.eventoRepository.buscar(filtro)

    async def getEvento(self, eventoId: int) -> Evento:
        async with self.uow:
            return await self._buscar(eventoId)

    # ---------- alta, modificación y baja ----------

    async def crearEvento(self, dto: EventoCreateDto, organizador: Usuario) -> Evento:
        if not organizador.esOrganizador:
            raise PermisoException("Solo los usuarios con rol Organizador pueden crear eventos")
        sectores = [Sector.crear(nombre=s.nombre, precio=s.precio, capacidad=s.capacidad) for s in dto.sectores]
        evento = Evento.crear(
            nombre=dto.nombre,
            descripcion=dto.descripcion,
            categoria=dto.categoria,
            fecha=dto.fecha,
            organizadorId=organizador.id,
            sectores=sectores,
        )
        async with self.uow:
            return await self.uow.eventoRepository.save(evento)

    async def actualizarEvento(self, eventoId: int, dto: EventoUpdateDto, actor: Usuario) -> Evento:
        async with self.uow:
            evento = await self._buscarPropio(eventoId, actor)
            evento.actualizar(nombre=dto.nombre, fecha=dto.fecha, descripcion=dto.descripcion,
                              categoria=dto.categoria)
            return await self.uow.eventoRepository.update(evento)

    async def eliminarEvento(self, eventoId: int, actor: Usuario) -> None:
        async with self.uow:
            evento = await self._buscarPropio(eventoId, actor)
            if evento.entradasVendidas > 0:
                raise ConflictoException(
                    f"No se puede eliminar el evento: ya tiene {evento.entradasVendidas} entradas vendidas"
                )
            await self.uow.eventoRepository.delete(eventoId)
        if evento.banner:
            self.bannerStorage.eliminar(evento.banner)

    # ---------- banner ----------

    async def subirBanner(self, eventoId: int, contenido: bytes, contentType: str | None,
                          actor: Usuario) -> Evento:
        extension = validarImagen(contenido, contentType, self.bannerMaxBytes)
        async with self.uow:
            evento = await self._buscarPropio(eventoId, actor)
            anterior = evento.banner
            # Nombre propio (no el del cliente): evita colisiones y nombres maliciosos tipo "../../x"
            evento.banner = f"evento_{eventoId}_{uuid4().hex[:12]}.{extension}"
            self.bannerStorage.guardar(evento.banner, contenido)
            try:
                actualizado = await self.uow.eventoRepository.update(evento)
            except Exception:
                self.bannerStorage.eliminar(evento.banner)
                raise
        if anterior:
            self.bannerStorage.eliminar(anterior)
        return actualizado

    async def eliminarBanner(self, eventoId: int, actor: Usuario) -> None:
        async with self.uow:
            evento = await self._buscarPropio(eventoId, actor)
            anterior = evento.banner
            if anterior is None:
                return
            evento.banner = None
            await self.uow.eventoRepository.update(evento)
        self.bannerStorage.eliminar(anterior)

    # ---------- sectores ----------

    async def agregarSector(self, eventoId: int, dto: SectorCreateDto, actor: Usuario) -> Sector:
        async with self.uow:
            evento = await self._buscarPropio(eventoId, actor)
            sector = Sector.crear(nombre=dto.nombre, precio=dto.precio, capacidad=dto.capacidad)
            evento.agregarSector(sector)  # valida nombre repetido y asigna eventoId
            return await self.uow.sectorRepository.save(sector)

    async def actualizarSector(self, eventoId: int, sectorId: int, dto: SectorUpdateDto,
                               actor: Usuario) -> Sector:
        async with self.uow:
            evento = await self._buscarPropio(eventoId, actor)
            sector = evento.actualizarSector(sectorId, nombre=dto.nombre, precio=dto.precio, capacidad=dto.capacidad)
            return await self.uow.sectorRepository.update(sector)

    async def eliminarSector(self, eventoId: int, sectorId: int, actor: Usuario) -> None:
        async with self.uow:
            evento = await self._buscarPropio(eventoId, actor)
            evento.quitarSector(sectorId)  # valida ventas y que no sea el último
            await self.uow.sectorRepository.delete(sectorId)

    async def _buscar(self, eventoId: int) -> Evento:
        """Debe llamarse dentro de un 'async with self.uow'."""
        evento = await self.uow.eventoRepository.getById(eventoId)
        if evento is None:
            raise RecursoNoEncontradoException(f"No se encontró el evento {eventoId}")
        return evento

    async def _buscarPropio(self, eventoId: int, actor: Usuario) -> Evento:
        """Como _buscar, pero además exige que el actor sea el organizador del evento."""
        evento = await self._buscar(eventoId)
        verificarDuenio(evento, actor)
        return evento


def verificarDuenio(evento: Evento, actor: Usuario) -> None:
    if not actor.esOrganizador or evento.organizadorId != actor.id:
        raise PermisoException("Solo el organizador del evento puede realizar esta operación")
