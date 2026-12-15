
"""add is_active to companies

Revision ID: a35945ba558c
Revises: 9f446084f5e0
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = 'a35945ba558c'
down_revision: Union[str, Sequence[str], None] = '9f446084f5e0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add is_active column to companies."""

    op.add_column(
        'companies',
        sa.Column(
            'is_active',
            sa.Boolean(),
            server_default=sa.true(),
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Remove is_active column from companies."""

    op.drop_column('companies', 'is_active')
