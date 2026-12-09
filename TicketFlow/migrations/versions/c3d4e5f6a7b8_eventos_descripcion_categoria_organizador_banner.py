"""eventos: descripcion, categoria, organizador y banner

Revision ID: c3d4e5f6a7b8
Revises: b2c3d4e5f6a7
Create Date: 2026-12-06 18:00:00.000000

Los eventos existentes quedan con descripción vacía, categoría "otro" y sin organizador.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3d4e5f6a7b8'
down_revision: Union[str, Sequence[str], None] = 'b2c3d4e5f6a7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # server_default solo para completar las filas existentes; después se quita
    op.add_column('eventos', sa.Column('descripcion', sa.Text(), nullable=False, server_default=''))
    op.add_column('eventos', sa.Column('categoria', sa.String(length=20), nullable=False, server_default='otro'))
    op.alter_column('eventos', 'descripcion', server_default=None)
    op.alter_column('eventos', 'categoria', server_default=None)

    op.add_column('eventos', sa.Column('organizador_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_eventos_organizador_id', 'eventos', 'usuarios', ['organizador_id'], ['id'])
    op.add_column('eventos', sa.Column('banner', sa.String(), nullable=True))

    # Índices para los filtros y el orden de la búsqueda
    op.create_index(op.f('ix_eventos_categoria'), 'eventos', ['categoria'], unique=False)
    op.create_index(op.f('ix_eventos_fecha'), 'eventos', ['fecha'], unique=False)
    op.create_index(op.f('ix_eventos_organizador_id'), 'eventos', ['organizador_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_eventos_organizador_id'), table_name='eventos')
    op.drop_index(op.f('ix_eventos_fecha'), table_name='eventos')
    op.drop_index(op.f('ix_eventos_categoria'), table_name='eventos')
    op.drop_column('eventos', 'banner')
    op.drop_constraint('fk_eventos_organizador_id', 'eventos', type_='foreignkey')
    op.drop_column('eventos', 'organizador_id')
    op.drop_column('eventos', 'categoria')
    op.drop_column('eventos', 'descripcion')
