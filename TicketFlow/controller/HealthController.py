from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from config.dependencies import healthServiceDep

router = APIRouter(prefix="/api/v1", tags=["Health"])


@router.get("/health")
async def healthCheck(healthService: healthServiceDep) -> JSONResponse:
    resultado = await healthService.check()
    codigo = status.HTTP_200_OK if resultado["status"] == "ok" else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=codigo, content=resultado)
