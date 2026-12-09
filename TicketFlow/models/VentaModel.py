import datetime

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from config.database import Base


class VentaModel(Base):
    __tablename__ = "ventas"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False, index=True)
    evento_id: Mapped[int] = mapped_column(ForeignKey("eventos.id"), nullable=False, index=True)
    sector_id: Mapped[int] = mapped_column(ForeignKey("sectores.id"), nullable=False, index=True)
    cantidad: Mapped[int] = mapped_column(nullable=False)
    precio_unitario: Mapped[int] = mapped_column(nullable=False)
    fecha: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
