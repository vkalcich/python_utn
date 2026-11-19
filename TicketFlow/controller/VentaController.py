from fastapi import APIRouter, Depends

from dto.VentaDTO import VentaDto
from service.VentaService import VentaService

router = APIRouter(prefix="/api/v1")

def setVentaService():
    return VentaService()

@router.post("/ventas")
async def ventas(
    ventaDto: VentaDto,
    ventaService: VentaService = Depends(setVentaService)
    ):
    print("ventaController")
    ventaService.vender(ventaDto)
    return {"message": "Entradas"}