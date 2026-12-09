from collections.abc import Callable

from dto.BusquedaDTO import PaginaDto
from entities.Busqueda import Pagina


class PaginaMapper:

    @staticmethod
    def toDto[T, D](pagina: Pagina[T], mapearItem: Callable[[T], D]) -> PaginaDto[D]:
        return PaginaDto[D](
            items=[mapearItem(i) for i in pagina.items],
            total=pagina.total,
            pagina=pagina.pagina,
            tamanio=pagina.tamanio,
            paginas=pagina.paginas
        )
