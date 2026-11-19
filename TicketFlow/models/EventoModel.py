from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column
from config.database import Base

import datetime

class EventoModel(Base):
    __tablename__ = "eventos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(nullable=False)
    capacidad: Mapped[int] = mapped_column(nullable=False)
    stock: Mapped[int] = mapped_column(nullable=False)
    precio: Mapped[int] = mapped_column(nullable=False)
    fecha: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, default=datetime.datetime.now)