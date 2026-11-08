from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class FinancialPeriodCreate(BaseModel):
    period_type: str = Field(
        pattern="^(quarterly|annual|interim)$"
    )
    fiscal_year: str = Field(min_length=4, max_length=20)
    period_label: str = Field(min_length=1, max_length=50)
    start_date: date
    end_date: date
    filing_date: date | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date.")

        return self


class FinancialPeriodUpdate(BaseModel):
    period_type: str | None = Field(
        default=None,
        pattern="^(quarterly|annual|interim)$",
    )
    fiscal_year: str | None = Field(
        default=None,
        min_length=4,
        max_length=20,
    )
    period_label: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )
    start_date: date | None = None
    end_date: date | None = None
    filing_date: date | None = None


class FinancialPeriodResponse(FinancialPeriodCreate):
    id: int
    company_id: int

    model_config = ConfigDict(from_attributes=True)
