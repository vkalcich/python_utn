from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from config.database import Base


class SectorModel(Base):
    __tablename__ = "sectores"
    __table_args__ = (
        UniqueConstraint("evento_id", "nombre", name="uq_sectores_evento_nombre"),
        # Red de seguridad a nivel base: el stock nunca puede quedar negativo
        CheckConstraint("stock >= 0", name="ck_sectores_stock_no_negativo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    evento_id: Mapped[int] = mapped_column(ForeignKey("eventos.id", ondelete="CASCADE"), nullable=False, index=True)
    nombre: Mapped[str] = mapped_column(nullable=False)
    precio: Mapped[int] = mapped_column(nullable=False)
    capacidad: Mapped[int] = mapped_column(nullable=False)
    stock: Mapped[int] = mapped_column(nullable=False)
