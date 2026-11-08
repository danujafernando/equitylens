from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from equitylens.core.database import Base


class Company(Base):
    __tablename__ = "companies"

    __table_args__ = (
        UniqueConstraint(
            "market_id",
            "symbol",
            name="uq_company_market_symbol",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    market_id: Mapped[int] = mapped_column(
        ForeignKey("markets.id"),
        index=True,
    )
    symbol: Mapped[str] = mapped_column(String(30))
    name: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(default=True)

    market: Mapped["Market"] = relationship(  # noqa: F821
        back_populates="companies",
    )

    financial_periods: Mapped[list["FinancialPeriod"]] = relationship(  # noqa: F821
        back_populates="company",
        cascade="all, delete-orphan",
    )

    documents: Mapped[list["Document"]] = relationship(  # noqa: F821
        back_populates="company",
        cascade="all, delete-orphan",
    )
