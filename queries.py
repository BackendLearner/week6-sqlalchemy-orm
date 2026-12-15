
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models import Company, Portfolio, Asset, Contract, Payout
from database import engine


with Session(engine) as session:

    # Query 1: Get all companies
    stmt = select(Company)

    companies = session.scalars(stmt).all()

    for company in companies:
        print(company.company_name, company.email)

    # Query 2: Get a company by name
    stmt = select(Company).where(
        Company.company_name == "ABC Insurance"
    )

    company = session.scalars(stmt).first()

    print(company.company_name if company else "Company not found")

    # Query 3: Get all assets sorted by highest value
    stmt = select(Asset).order_by(
        Asset.asset_value.desc()
    )

    assets = session.scalars(stmt).all()

    for asset in assets:
        print(asset.asset_name, asset.asset_value)

    # Query 4: Get the top 5 most valuable assets
    stmt = (
        select(Asset)
        .order_by(Asset.asset_value.desc())
        .limit(5)
    )

    assets = session.scalars(stmt).all()

    for asset in assets:
        print(asset.asset_name, asset.asset_value)

    # Query 5: Get portfolios with their company names
    stmt = (
        select(
            Portfolio.portfolio_name,
            Company.company_name
        )
        .join(
            Company,
            Portfolio.company_id == Company.company_id
        )
    )

    results = session.execute(stmt).all()

    for portfolio_name, company_name in results:
        print(portfolio_name, company_name)

    # Query 6: Get all portfolios and their assets
    stmt = (
        select(
            Portfolio.portfolio_name,
            Asset.asset_name,
            Asset.city
        )
        .outerjoin(
            Asset,
            Portfolio.portfolio_id == Asset.portfolio_id
        )
    )

    results = session.execute(stmt).all()

    for row in results:
        print(row)

    # Query 7: Get contracts with their asset names
    stmt = (
        select(
            Asset.asset_name,
            Asset.city,
            Contract.contract_id,
            Contract.premium,
            Contract.status
        )
        .join(
            Contract,
            Asset.asset_id == Contract.asset_id
        )
    )

    results = session.execute(stmt).all()

    for row in results:
        print(row)

    # Query 8: Get all contracts with their payout details
    stmt = (
        select(
            Contract.contract_id,
            Contract.status,
            Contract.premium,
            Payout.payout_id,
            Payout.amount
        )
        .outerjoin(
            Payout,
            Contract.contract_id == Payout.contract_id
        )
        .limit(10)
    )

    results = session.execute(stmt).all()

    for row in results:
        print(row)

    # Query 9: Count assets in each city
    stmt = (
        select(
            Asset.city,
            func.count(Asset.asset_id).label("total_assets")
        )
        .group_by(Asset.city)
    )

    results = session.execute(stmt).all()

    for row in results:
        print(row)

    # Query 10: Total asset value in each city
    stmt = (
        select(
            Asset.city,
            func.sum(Asset.asset_value).label("total_asset_value")
        )
        .group_by(Asset.city)
    )

    results = session.execute(stmt).all()

    for row in results:
        print(row)
