"""agregar sectores: precio, capacidad y stock pasan del evento a cada sector

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-12-06 15:00:00.000000

Migración de datos: cada evento existente recibe un sector "General" con su
precio, capacidad y stock actuales, y las ventas existentes se asocian a ese sector.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b2c3d4e5f6a7'
down_revision: Union[str, Sequence[str], None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('sectores',
    sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
    sa.Column('evento_id', sa.Integer(), nullable=False),
    sa.Column('nombre', sa.String(), nullable=False),
    sa.Column('precio', sa.Integer(), nullable=False),
    sa.Column('capacidad', sa.Integer(), nullable=False),
    sa.Column('stock', sa.Integer(), nullable=False),
    sa.CheckConstraint('stock >= 0', name='ck_sectores_stock_no_negativo'),
    sa.ForeignKeyConstraint(['evento_id'], ['eventos.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('evento_id', 'nombre', name='uq_sectores_evento_nombre')
    )
    op.create_index(op.f('ix_sectores_evento_id'), 'sectores', ['evento_id'], unique=False)

    # Datos existentes: un sector "General" por evento
    op.execute(
        "INSERT INTO sectores (evento_id, nombre, precio, capacidad, stock) "
        "SELECT id, 'General', precio, capacidad, stock FROM eventos"
    )

    # Ventas: nueva columna sector_id, se completa con el sector General de su evento
    op.add_column('ventas', sa.Column('sector_id', sa.Integer(), nullable=True))
    op.execute(
        "UPDATE ventas SET sector_id = sectores.id "
        "FROM sectores WHERE sectores.evento_id = ventas.evento_id"
    )
    op.alter_column('ventas', 'sector_id', nullable=False)
    op.create_foreign_key('fk_ventas_sector_id', 'ventas', 'sectores', ['sector_id'], ['id'])
    op.create_index(op.f('ix_ventas_sector_id'), 'ventas', ['sector_id'], unique=False)

    op.drop_column('eventos', 'precio')
    op.drop_column('eventos', 'capacidad')
    op.drop_column('eventos', 'stock')


def downgrade() -> None:
    """Downgrade schema: vuelve a un precio/capacidad/stock por evento
    (precio = el más bajo de sus sectores; capacidad y stock = la suma)."""
    op.add_column('eventos', sa.Column('precio', sa.Integer(), nullable=True))
    op.add_column('eventos', sa.Column('capacidad', sa.Integer(), nullable=True))
    op.add_column('eventos', sa.Column('stock', sa.Integer(), nullable=True))
    op.execute(
        "UPDATE eventos SET "
        "precio = s.precio, capacidad = s.capacidad, stock = s.stock "
        "FROM (SELECT evento_id, MIN(precio) AS precio, SUM(capacidad) AS capacidad, SUM(stock) AS stock "
        "      FROM sectores GROUP BY evento_id) AS s "
        "WHERE s.evento_id = eventos.id"
    )
    op.alter_column('eventos', 'precio', nullable=False)
    op.alter_column('eventos', 'capacidad', nullable=False)
    op.alter_column('eventos', 'stock', nullable=False)

    op.drop_index(op.f('ix_ventas_sector_id'), table_name='ventas')
    op.drop_constraint('fk_ventas_sector_id', 'ventas', type_='foreignkey')
    op.drop_column('ventas', 'sector_id')

    op.drop_index(op.f('ix_sectores_evento_id'), table_name='sectores')
    op.drop_table('sectores')
