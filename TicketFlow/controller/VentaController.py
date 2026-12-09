from fastapi import APIRouter, status

from config.dependencies import ClienteDep, ventaServiceDep
from dto.VentaDTO import VentaDto, VentaResponseDto
from mappers.VentaMapper import VentaMapper

router = APIRouter(prefix="/api/v1/ventas", tags=["Ventas"])


@router.post("/", status_code=status.HTTP_201_CREATED, summary="Comprar entradas (cliente)")
async def comprarEntradas(ventaDto: VentaDto, cliente: ClienteDep, ventaService: ventaServiceDep) -> VentaResponseDto:
    venta = await ventaService.vender(ventaDto, cliente)
    return VentaMapper.toResponseDto(venta)
