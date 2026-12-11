
"""add composite index to payouts

Revision ID: 9f446084f5e0
Revises: 32bf0b59cf9e
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = '9f446084f5e0'
down_revision: Union[str, Sequence[str], None] = '32bf0b59cf9e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create a composite index on payouts."""

    # First, create the composite index.
    op.create_index(
        "ix_payouts_contract_id_payout_date",
        "payouts",
        ["contract_id", "payout_date"],
        unique=False,
    )

    # Then check whether the replacement index exists.
    existing_indexes = {
        index["name"]
        for index in sa.inspect(op.get_bind()).get_indexes("payouts")
    }

    # Remove the replacement index if it exists.
    if "ix_payouts_contract_id" in existing_indexes:
        op.drop_index(
            "ix_payouts_contract_id",
            table_name="payouts",
        )

def downgrade() -> None:
    """Remove the composite index from payouts."""

    # First, create an index for the foreign key.
    op.create_index(
        'ix_payouts_contract_id',
        'payouts',
        ['contract_id'],
        unique=False,
    )

    # Now, safely remove the composite index.
    op.drop_index(
        'ix_payouts_contract_id_payout_date',
        table_name='payouts',
    )