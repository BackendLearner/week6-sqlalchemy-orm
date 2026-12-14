
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    TIMESTAMP,
    ForeignKey,
    PrimaryKeyConstraint,
    UniqueConstraint,
    CheckConstraint,
    DECIMAL,
    Date,
    text,
    Index,
    Boolean
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


class Base(DeclarativeBase):
    pass


# Companies
class Company(Base):
    __tablename__ = "companies"

    __table_args__ = (
        PrimaryKeyConstraint("company_id", name="pk_companies"),
        UniqueConstraint("company_name", name="uq_company_name"),
        UniqueConstraint("email", name="uq_company_email"),
    )

    company_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    company_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    is_active: Mapped[bool] = mapped_column(
    Boolean,
    server_default=text("true"),
    nullable=False,
    )

    portfolios: Mapped[list["Portfolio"]] = relationship(
        back_populates="company",
    )


# Portfolios
class Portfolio(Base):
    __tablename__ = "portfolios"

    __table_args__ = (
        PrimaryKeyConstraint("portfolio_id", name="pk_portfolios"),
        UniqueConstraint(
            "company_id",
            "portfolio_name",
            name="uq_company_portfolio",
        ),
    )

    portfolio_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    company_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "companies.company_id",
            name="fk_portfolio_company",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    portfolio_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    company: Mapped["Company"] = relationship(
        back_populates="portfolios",
    )

    assets: Mapped[list["Asset"]] = relationship(
        back_populates="portfolio",
    )


# Assets
class Asset(Base):
    __tablename__ = "assets"

    __table_args__ = (
        PrimaryKeyConstraint("asset_id", name="pk_assets"),
        CheckConstraint(
            "asset_value >= 0",
            name="chk_asset_value",
        ),
    )

    asset_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    portfolio_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "portfolios.portfolio_id",
            name="fk_asset_portfolio",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    asset_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    asset_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    city: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    asset_value: Mapped[Decimal] = mapped_column(
        DECIMAL(15, 2),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    portfolio: Mapped["Portfolio"] = relationship(
        back_populates="assets",
    )

    contracts: Mapped[list["Contract"]] = relationship(
        back_populates="asset",
    )


# Contracts
class Contract(Base):
    __tablename__ = "contracts"

    __table_args__ = (
        PrimaryKeyConstraint("contract_id", name="pk_contracts"),
        CheckConstraint(
            "end_date > start_date",
            name="chk_contract_dates",
        ),
        CheckConstraint(
            "premium >= 0",
            name="chk_contract_premium",
        ),
        CheckConstraint(
            "status IN ('active', 'expired', 'cancelled')",
            name="chk_contract_status",
        ),
    )

    contract_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    asset_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "assets.asset_id",
            name="fk_contract_asset",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    premium: Mapped[Decimal] = mapped_column(
        DECIMAL(15, 2),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'active'"),
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    updated_at: Mapped[datetime] = mapped_column(
    TIMESTAMP,
    server_default=text("CURRENT_TIMESTAMP"),
    nullable=False,
    )

    asset: Mapped["Asset"] = relationship(
        back_populates="contracts",
    )

    payouts: Mapped[list["Payout"]] = relationship(
        back_populates="contract",
    )


# Payouts
class Payout(Base):
    __tablename__ = "payouts"

    __table_args__ = (
        PrimaryKeyConstraint("payout_id", name="pk_payouts"),
        CheckConstraint("amount >= 0", name="chk_payout_amount"),
        Index(
            "ix_payouts_contract_id_payout_date",
            "contract_id",
            "payout_date",
        ),
    )

    payout_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    contract_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "contracts.contract_id",
            name="fk_payout_contract",
            ondelete="RESTRICT",
            onupdate="CASCADE",
        ),
        nullable=False,
    )

    payout_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    amount: Mapped[Decimal] = mapped_column(
        DECIMAL(15, 2),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP"),
    )

    contract: Mapped["Contract"] = relationship(
        back_populates="payouts",
    )
