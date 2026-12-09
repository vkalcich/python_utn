from dto.VentaDTO import EntradaAdquiridaDto, HistorialVentasEventoDto, VentaResponseDto, VentasPorSectorDto
from entities.Historial import EntradaAdquirida, HistorialVentasEvento
from entities.Venta import Venta
from models.VentaModel import VentaModel


class VentaMapper:

    @staticmethod
    def toModel(venta: Venta) -> VentaModel:
        return VentaModel(
            id=venta.id,
            usuario_id=venta.usuarioId,
            evento_id=venta.eventoId,
            sector_id=venta.sectorId,
            cantidad=venta.cantidad,
            precio_unitario=venta.precioUnitario,
            fecha=venta.fecha
        )

    @staticmethod
    def toEntity(model: VentaModel) -> Venta:
        return Venta(
            id=model.id,
            usuarioId=model.usuario_id,
            eventoId=model.evento_id,
            sectorId=model.sector_id,
            cantidad=model.cantidad,
            precioUnitario=model.precio_unitario,
            fecha=model.fecha
        )

    @staticmethod
    def toResponseDto(venta: Venta) -> VentaResponseDto:
        return VentaResponseDto(
            id=venta.id,
            id_usuario=venta.usuarioId,
            id_evento=venta.eventoId,
            id_sector=venta.sectorId,
            cantidad_entradas=venta.cantidad,
            precio_unitario=venta.precioUnitario,
            total=venta.total,
            fecha=venta.fecha
        )

    @staticmethod
    def toEntradaAdquiridaDto(entrada: EntradaAdquirida) -> EntradaAdquiridaDto:
        return EntradaAdquiridaDto(
            **VentaMapper.toResponseDto(entrada.venta).model_dump(),
            evento=entrada.evento,
            fecha_evento=entrada.fechaEvento,
            sector=entrada.sector
        )

    @staticmethod
    def toHistorialEventoDto(historial: HistorialVentasEvento) -> HistorialVentasEventoDto:
        return HistorialVentasEventoDto(
            id_evento=historial.eventoId,
            evento=historial.evento,
            entradas_vendidas=historial.entradasVendidas,
            recaudacion_total=historial.recaudacionTotal,
            por_sector=[
                VentasPorSectorDto(
                    id_sector=s.sectorId,
                    sector=s.sector,
                    entradas_vendidas=s.entradasVendidas,
                    recaudacion=s.recaudacion
                )
                for s in historial.porSector
            ],
            ventas=[VentaMapper.toResponseDto(v) for v in historial.ventas]
        )
