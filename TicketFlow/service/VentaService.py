from config.uow import AbstractUnitOfWork
from service.EventoService import verificarDuenio
from dto.VentaDTO import VentaDto
from entities.Usuario import Usuario
from entities.Historial import EntradaAdquirida, HistorialVentasEvento, VentasPorSector
from entities.Venta import Venta
from exceptions.DomainException import (
    PermisoException,
    RecursoNoEncontradoException,
    SinStockException,
    ValidacionException,
)


class VentaService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow

    async def vender(self, dto: VentaDto, cliente: Usuario) -> Venta:
        if not cliente.esCliente:
            raise PermisoException("Solo los usuarios con rol Cliente pueden comprar entradas")
        async with self.uow:
            evento = await self.uow.eventoRepository.getById(dto.id_evento)
            if evento is None:
                raise RecursoNoEncontradoException(f"No se encontró el evento {dto.id_evento}")
            if evento.yaPaso:
                raise ValidacionException("No se pueden comprar entradas para un evento que ya pasó")

            sector = evento.getSector(dto.id_sector)  # 404 si el sector no es de este evento

            # Chequeo rápido para rechazar de inmediato si no hay capacidad...
            if not sector.tieneStock(dto.cantidad_entradas):
                raise SinStockException(
                    f"No hay entradas suficientes en '{sector.nombre}': quedan {sector.stock}"
                )
            # ...y descuento atómico, que es lo que realmente evita la sobreventa
            # si dos compras llegan al mismo tiempo.
            if not await self.uow.sectorRepository.descontarStock(evento.id, sector.id, dto.cantidad_entradas):
                raise SinStockException(f"No hay entradas suficientes en '{sector.nombre}'")

            venta = Venta(
                usuarioId=cliente.id,
                eventoId=evento.id,
                sectorId=sector.id,
                cantidad=dto.cantidad_entradas,
                precioUnitario=sector.precio  # se congela el precio del momento de la compra
            )
            return await self.uow.ventaRepository.save(venta)

    async def historialCliente(self, usuarioId: int) -> list[EntradaAdquirida]:
        """Entradas adquiridas por el usuario, con los datos del evento y del sector."""
        async with self.uow:
            if await self.uow.usuarioRepository.getById(usuarioId) is None:
                raise RecursoNoEncontradoException(f"No se encontró el usuario {usuarioId}")
            ventas = await self.uow.ventaRepository.findByUsuario(usuarioId)
            # Una sola consulta para todos los eventos involucrados (evita N+1)
            eventos = {e.id: e for e in await self.uow.eventoRepository.getByIds({v.eventoId for v in ventas})}
        return [
            EntradaAdquirida(
                venta=v,
                evento=eventos[v.eventoId].nombre,
                fechaEvento=eventos[v.eventoId].fecha,
                sector=eventos[v.eventoId].getSector(v.sectorId).nombre,
            )
            for v in ventas
        ]

    async def historialEvento(self, eventoId: int, actor: Usuario) -> HistorialVentasEvento:
        """Ventas de un evento con el resumen por sector (incluye sectores sin ventas).
        Solo puede verlo el organizador del evento."""
        async with self.uow:
            evento = await self.uow.eventoRepository.getById(eventoId)
            if evento is None:
                raise RecursoNoEncontradoException(f"No se encontró el evento {eventoId}")
            verificarDuenio(evento, actor)
            ventas = await self.uow.ventaRepository.findByEvento(eventoId)
        porSector = [
            VentasPorSector(
                sectorId=s.id,
                sector=s.nombre,
                entradasVendidas=sum(v.cantidad for v in ventas if v.sectorId == s.id),
                recaudacion=sum(v.total for v in ventas if v.sectorId == s.id),
            )
            for s in evento.sectores
        ]
        return HistorialVentasEvento(eventoId=evento.id, evento=evento.nombre, ventas=ventas, porSector=porSector)
