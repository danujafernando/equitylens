
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from equitylens.dependencies.database import get_db
from equitylens.models.company import Company
from equitylens.models.market import Market
from equitylens.schemas.company import (
    CompanyCreate,
    CompanyResponse,
    CompanyUpdate,
)

router = APIRouter()


@router.post(
    "/",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_company(
    payload: CompanyCreate,
    db: Session = Depends(get_db),
):
    market = db.get(Market, payload.market_id)

    if market is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market not found.",
        )

    company = Company(
        market_id=payload.market_id,
        symbol=payload.symbol.strip().upper(),
        name=payload.name.strip(),
    )

    db.add(company)

    try:
        db.commit()
        db.refresh(company)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A company with this symbol already exists in this market.",
        )

    return company


@router.get("/", response_model=list[CompanyResponse])
def list_companies(
    market_id: int | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(Company).order_by(Company.name)

    if market_id is not None:
        statement = statement.where(
            Company.market_id == market_id
        )

    statement = statement.offset(skip).limit(limit)

    return db.scalars(statement).all()


@router.get("/{company_id}", response_model=CompanyResponse)
def get_company(
    company_id: int,
    db: Session = Depends(get_db),
):
    company = db.get(Company, company_id)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found.",
        )

    return company


@router.patch("/{company_id}", response_model=CompanyResponse)
def update_company(
    company_id: int,
    payload: CompanyUpdate,
    db: Session = Depends(get_db),
):
    company = db.get(Company, company_id)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found.",
        )

    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update.",
        )

    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Update fields cannot be null.",
        )

    if "symbol" in updates:
        updates["symbol"] = updates["symbol"].strip().upper()

    if "name" in updates:
        updates["name"] = updates["name"].strip()

    for field, value in updates.items():
        setattr(company, field, value)

    try:
        db.commit()
        db.refresh(company)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A company with this symbol already exists in this market.",
        )

    return company
