from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from config.settings import BANNERS_URL, settings
from controller import AuthController, EventoController, HealthController, UsuarioController, VentaController
from exceptions.DomainException import (
    ArchivoDemasiadoGrandeException,
    ConflictoException,
    DomainException,
    FormatoNoSoportadoException,
    NoAutenticadoException,
    PermisoException,
    RecursoNoEncontradoException,
    SinStockException,
    ValidacionException,
)

app = FastAPI(
    title="TicketFlow API",
    version="0.3.0",
    description="Plataforma de creación de eventos y venta de entradas.",
    openapi_tags=[
        {"name": "Health", "description": "Estado del sistema"},
        {"name": "Auth", "description": "Login con JWT. En Swagger: botón *Authorize* (username = email)"},
        {"name": "Usuarios", "description": "Organizadores y clientes, con su historial"},
        {"name": "Eventos", "description": "Búsqueda, ABM, banners, sectores e historial de ventas"},
        {"name": "Ventas", "description": "Compra de entradas"},
    ],
)

app.include_router(HealthController.router)
app.include_router(AuthController.router)
app.include_router(UsuarioController.router)
app.include_router(EventoController.router)
app.include_router(VentaController.router)

# Imágenes de los banners
settings.bannersDir.mkdir(parents=True, exist_ok=True)
app.mount(BANNERS_URL, StaticFiles(directory=settings.bannersDir), name="banners")

# Traducción de excepciones de negocio a códigos HTTP
_STATUS_POR_EXCEPCION = {
    NoAutenticadoException: status.HTTP_401_UNAUTHORIZED,
    RecursoNoEncontradoException: status.HTTP_404_NOT_FOUND,
    ValidacionException: status.HTTP_422_UNPROCESSABLE_CONTENT,
    ConflictoException: status.HTTP_409_CONFLICT,
    SinStockException: status.HTTP_409_CONFLICT,
    PermisoException: status.HTTP_403_FORBIDDEN,
    ArchivoDemasiadoGrandeException: status.HTTP_413_CONTENT_TOO_LARGE,
    FormatoNoSoportadoException: status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
}


@app.exception_handler(DomainException)
async def domainExceptionHandler(request: Request, exc: DomainException) -> JSONResponse:
    codigo = _STATUS_POR_EXCEPCION.get(type(exc), status.HTTP_400_BAD_REQUEST)
    # El estándar pide indicar el esquema de autenticación en los 401
    headers = {"WWW-Authenticate": "Bearer"} if codigo == status.HTTP_401_UNAUTHORIZED else None
    return JSONResponse(status_code=codigo, content={"detail": exc.mensaje}, headers=headers)


@app.get("/", include_in_schema=False)
def index():
    return {"message": "TicketFlow API - documentación en /docs"}
