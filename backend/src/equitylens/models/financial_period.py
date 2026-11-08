from datetime import date

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from equitylens.core.database import Base


class FinancialPeriod(Base):
    __tablename__ = "financial_periods"

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "period_type",
            "start_date",
            "end_date",
            name="uq_company_financial_period",
        ),
        CheckConstraint(
            "end_date >= start_date",
            name="ck_financial_period_dates",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id"),
        index=True,
    )

    period_type: Mapped[str] = mapped_column(String(20))
    fiscal_year: Mapped[str] = mapped_column(String(20))
    period_label: Mapped[str] = mapped_column(String(50))

    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    filing_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    company: Mapped["Company"] = relationship(  # noqa: F821
        back_populates="financial_periods"
    )

    documents: Mapped[list["Document"]] = relationship(  # noqa: F821
        back_populates="financial_period",
        cascade="all, delete-orphan",
    )
