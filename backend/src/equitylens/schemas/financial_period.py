from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class FinancialPeriodCreate(BaseModel):
    period_type: str = Field(pattern="^(quarterly|annual|interim)$")
    fiscal_year: str = Field(min_length=4, max_length=20)
    period_label: str = Field(min_length=1, max_length=50)
    start_date: date
    end_date: date
    filing_date: date | None = None


class FinancialPeriodResponse(FinancialPeriodCreate):
    id: int
    company_id: int

    model_config = ConfigDict(from_attributes=True)
