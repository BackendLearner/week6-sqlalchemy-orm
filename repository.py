
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Contract, Payout


class ContractRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, contract_id: int) -> Contract | None:
        """Get a contract using its ID."""

        return self.session.get(Contract, contract_id)

    def list_by_asset(self, asset_id: int) -> list[Contract]:
        """Get all contracts belonging to an asset."""

        stmt = select(Contract).where(
            Contract.asset_id == asset_id
        )

        return self.session.scalars(stmt).all()

    def add_payout(self, payout: Payout) -> Payout:
        """Add a new payout to the database."""

        self.session.add(payout)
        self.session.flush()

        return payout
