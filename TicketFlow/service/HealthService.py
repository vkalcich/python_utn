from config.uow import AbstractUnitOfWork


class HealthService:
    def __init__(self, uow: AbstractUnitOfWork, storage: str):
        self.uow = uow
        self.storage = storage

    async def check(self) -> dict:
        baseOk = await self.uow.ping()
        return {
            "status": "ok" if baseOk else "error",
            "storage": self.storage,
            "database": "ok" if baseOk else "sin conexión",
        }
