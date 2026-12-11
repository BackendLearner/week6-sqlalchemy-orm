
from sqlalchemy import select, event
from sqlalchemy.orm import Session, selectinload

from database import engine
from models import Contract


# Keep track of SELECT queries
query_count = {"count": 0}


def count_queries(conn,cursor,statement,parameters,context, executemany,):
    if statement.lstrip().upper().startswith("SELECT"):
        query_count["count"] += 1


# Listen for SQL queries executed by SQLAlchemy
event.listen(engine, "before_cursor_execute", count_queries)


# 1. Without eager loading
query_count["count"] = 0

with Session(engine) as session:

    print("\n--- Without eager loading ---")

    stmt = select(Contract)
    contracts = session.scalars(stmt).all() 

    total_payouts = 0

    for contract in contracts:
        total_payouts += len(contract.payouts)

    print("Contracts loaded:", len(contracts))
    print("Payouts loaded:", total_payouts)
    print("Total SELECT queries:", query_count["count"])


# 2. With selectinload
query_count["count"] = 0

with Session(engine) as session:

    print("\n--- With selectinload ---")

    stmt = select(Contract).options(
        selectinload(Contract.payouts)
    )

    contracts = session.scalars(stmt).all()

    total_payouts = 0

    for contract in contracts:
        total_payouts += len(contract.payouts)

    print("Contracts loaded:", len(contracts))
    print("Payouts loaded:", total_payouts)
    print("Total SELECT queries:", query_count["count"])
