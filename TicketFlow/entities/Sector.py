from dataclasses import dataclass

from exceptions.DomainException import ValidacionException


@dataclass
class Sector:
    """Ubicación dentro de un evento (Campo, Platea, VIP...) con su propio precio y stock."""
    nombre: str
    precio: int
    capacidad: int
    stock: int
    eventoId: int | None = None
    id: int | None = None

    @staticmethod
    def _validar(nombre: str, precio: int, capacidad: int) -> None:
        if not nombre or not nombre.strip():
            raise ValidacionException("El sector debe tener nombre")
        if capacidad <= 0:
            raise ValidacionException(f"La capacidad del sector '{nombre}' debe ser mayor a cero")
        if precio < 0:
            raise ValidacionException(f"El precio del sector '{nombre}' no puede ser negativo")

    @classmethod
    def crear(cls, nombre: str, precio: int, capacidad: int) -> Sector:
        """Crea un sector nuevo; el stock inicial es igual a la capacidad."""
        nombre = nombre.strip() if nombre else nombre
        cls._validar(nombre, precio, capacidad)
        return cls(nombre=nombre, precio=precio, capacidad=capacidad, stock=capacidad)

    @property
    def entradasVendidas(self) -> int:
        return self.capacidad - self.stock

    @property
    def agotado(self) -> bool:
        return self.stock == 0

    def tieneStock(self, cantidad: int) -> bool:
        return self.stock >= cantidad

    def actualizar(self, nombre: str, precio: int, capacidad: int) -> None:
        """La capacidad no puede quedar por debajo de lo vendido; el stock se recalcula.
        Cambiar el precio no afecta ventas anteriores (cada venta guarda su precio)."""
        nombre = nombre.strip() if nombre else nombre
        self._validar(nombre, precio, capacidad)
        vendidas = self.entradasVendidas
        if capacidad < vendidas:
            raise ValidacionException(
                f"La capacidad del sector '{self.nombre}' no puede ser menor a las {vendidas} entradas ya vendidas"
            )
        self.nombre = nombre
        self.precio = precio
        self.capacidad = capacidad
        self.stock = capacidad - vendidas
