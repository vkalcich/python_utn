class DomainException(Exception):
    """Base de todas las excepciones de negocio de TicketFlow."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


class ValidacionException(DomainException):
    """Una regla de negocio no se cumple (ej: fecha en el pasado)."""


class RecursoNoEncontradoException(DomainException):
    """El recurso pedido no existe."""


class SinStockException(DomainException):
    """No hay entradas suficientes para la compra solicitada."""


class ConflictoException(DomainException):
    """La operación choca con el estado actual (ej: email repetido, evento con ventas)."""


class PermisoException(DomainException):
    """El usuario no tiene el rol necesario para la operación."""


class ArchivoDemasiadoGrandeException(DomainException):
    """El archivo subido supera el tamaño máximo permitido."""


class FormatoNoSoportadoException(DomainException):
    """El archivo subido no tiene un formato permitido."""


class NoAutenticadoException(DomainException):
    """Credenciales inválidas, o token ausente, inválido o vencido."""
