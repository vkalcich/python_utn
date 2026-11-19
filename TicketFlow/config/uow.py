from traceback import TracebackException
from typing import Protocol, Self

from repository.EventoRepository import EventoRepository


class AbstractUnitOfWork(Protocol):
    eventoRepository: EventoRepository

    async def __aenter__(self) -> Self: ...
    async def __aexit__(self, exc_type:type[BaseException], exc_val: BaseException | None,
                        exc_tb: TracebackException) -> None: ...
    async def commit(self)-> None: ...
    async def rollback(self) -> None: ...