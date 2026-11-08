from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from equitylens.dependencies.database import get_db
from equitylens.models.company import Company
from equitylens.models.financial_period import FinancialPeriod
from equitylens.schemas.financial_period import (
    FinancialPeriodCreate,
    FinancialPeriodResponse,
    FinancialPeriodUpdate,
)

router = APIRouter()


@router.post(
    "/companies/{company_id}/periods",
    response_model=FinancialPeriodResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_financial_period(
    company_id: int,
    payload: FinancialPeriodCreate,
    db: Session = Depends(get_db),
):
    company = db.get(Company, company_id)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found.",
        )

    financial_period = FinancialPeriod(
        company_id=company_id,
        **payload.model_dump(),
    )

    db.add(financial_period)

    try:
        db.commit()
        db.refresh(financial_period)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This financial period already exists.",
        )

    return financial_period


@router.get(
    "/companies/{company_id}/periods",
    response_model=list[FinancialPeriodResponse],
)
def list_financial_periods(
    company_id: int,
    period_type: str | None = Query(
        default=None,
        pattern="^(quarterly|annual|interim)$",
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    company = db.get(Company, company_id)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found.",
        )

    statement = select(FinancialPeriod).where(
        FinancialPeriod.company_id == company_id
    )

    if period_type is not None:
        statement = statement.where(
            FinancialPeriod.period_type == period_type
        )

    statement = (
        statement
        .order_by(FinancialPeriod.end_date.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()


@router.get(
    "/periods/{period_id}",
    response_model=FinancialPeriodResponse,
)
def get_financial_period(
    period_id: int,
    db: Session = Depends(get_db),
):
    financial_period = db.get(FinancialPeriod, period_id)

    if financial_period is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial period not found.",
        )

    return financial_period


@router.patch(
    "/periods/{period_id}",
    response_model=FinancialPeriodResponse,
)
def update_financial_period(
    period_id: int,
    payload: FinancialPeriodUpdate,
    db: Session = Depends(get_db),
):
    financial_period = db.get(FinancialPeriod, period_id)

    if financial_period is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial period not found.",
        )

    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update.",
        )

    # Only filing_date is allowed to be explicitly null.
    for field, value in updates.items():
        if value is None and field != "filing_date":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"{field} cannot be null.",
            )

    new_start_date = updates.get(
        "start_date", financial_period.start_date
    )
    new_end_date = updates.get(
        "end_date", financial_period.end_date
    )

    if new_end_date < new_start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="End date cannot be before start date.",
        )

    for field, value in updates.items():
        setattr(financial_period, field, value)

    try:
        db.commit()
        db.refresh(financial_period)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This financial period already exists.",
        )

    return financial_period
