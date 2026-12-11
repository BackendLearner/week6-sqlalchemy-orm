
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.orm import Session

from database import engine
from models import Contract, Payout
from repository import ContractRepository


@pytest.fixture
def session():
    with Session(engine) as db_session:
        yield db_session

        # Roll back changes after each test
        db_session.rollback()


def test_get_by_id(session):
    repo = ContractRepository(session)

    contract = repo.get_by_id(1)

    assert contract is not None
    assert contract.contract_id == 1


def test_get_by_id_not_found(session):
    repo = ContractRepository(session)

    contract = repo.get_by_id(9999)

    assert contract is None


def test_list_by_asset(session):
    repo = ContractRepository(session)

    contracts = repo.list_by_asset(1)

    assert len(contracts) > 0

    for contract in contracts:
        assert contract.asset_id == 1


def test_list_by_asset_no_contracts(session):
    repo = ContractRepository(session)

    contracts = repo.list_by_asset(9999)

    assert contracts == []


def test_add_payout(session):
    repo = ContractRepository(session)

    payout = Payout(
        contract_id=1,
        payout_date=date(2026, 12, 9),
        amount=Decimal("123.45")
    )

    result = repo.add_payout(payout)

    assert result.payout_id is not None
    assert result.contract_id == 1
    assert result.amount == Decimal("123.45")

    # Confirm the payout exists in the current session
    saved_payout = session.get(Payout, result.payout_id)

    assert saved_payout is not None
    assert saved_payout.amount == Decimal("123.45")
