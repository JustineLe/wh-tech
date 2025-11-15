"""create pool table

Revision ID: 52e8a79335b4
Revises: 
Create Date: 2025-11-15 17:44:17.178339

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '52e8a79335b4'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'pools',
        sa.Column('poolID', sa.Integer(), nullable=False),
        sa.Column('poolValues', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.PrimaryKeyConstraint('poolID'),
        sa.Index('ix_pools_poolID', 'poolID'),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('pools')

