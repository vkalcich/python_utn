"""usuarios: password_hash

Revision ID: d4e5f6a7b8c9
Revises: c3d4e5f6a7b8
Create Date: 2026-12-06 20:00:00.000000

Si hubiera usuarios cargados quedan con hash vacío (no pueden loguearse hasta
que se les asigne una contraseña).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd4e5f6a7b8c9'
down_revision: Union[str, Sequence[str], None] = 'c3d4e5f6a7b8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('usuarios', sa.Column('password_hash', sa.String(), nullable=False, server_default=''))
    op.alter_column('usuarios', 'password_hash', server_default=None)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('usuarios', 'password_hash')
