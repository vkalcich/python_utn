import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from config.database import Base
from models.SectorModel import SectorModel


class EventoModel(Base):
    __tablename__ = "eventos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False, default="")
    categoria: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    fecha: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, index=True)
    organizador_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True, index=True)
    banner: Mapped[str | None] = mapped_column(nullable=True)

    # selectin: los sectores se cargan junto con el evento (necesario en modo async)
    sectores: Mapped[list[SectorModel]] = relationship(
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
        order_by=SectorModel.id,
    )
