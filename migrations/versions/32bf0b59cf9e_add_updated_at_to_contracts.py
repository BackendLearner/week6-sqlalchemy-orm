"""add updated_at to contracts

Revision ID: 32bf0b59cf9e
Revises: 2801ed822f94
Create Date: 2026-12-09 15:35:37.297036

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '32bf0b59cf9e'
down_revision: Union[str, Sequence[str], None] = '2801ed822f94'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add updated_at column to contracts."""

    op.add_column(
        'contracts',
        sa.Column(
            'updated_at',
            sa.TIMESTAMP(),
            server_default=sa.text('CURRENT_TIMESTAMP'),
            nullable=False,
        ),
    )

def downgrade() -> None:
    """Remove updated_at column from contracts."""

    op.drop_column('contracts', 'updated_at')