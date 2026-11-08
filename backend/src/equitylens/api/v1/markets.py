
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from equitylens.dependencies.database import get_db
from equitylens.models.market import Market
from equitylens.schemas.market import MarketCreate, MarketResponse

router = APIRouter()


@router.post(
    "",
    response_model=MarketResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_market(
    payload: MarketCreate,
    db: Session = Depends(get_db),
):
    market = Market(
        code=payload.code.strip().upper(),
        name=payload.name.strip(),
        country_code=payload.country_code.strip().upper(),
        currency_code=payload.currency_code.strip().upper(),
        timezone=payload.timezone.strip(),
    )

    db.add(market)

    try:
        db.commit()
        db.refresh(market)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A market with this code already exists.",
        )

    return market


@router.get("", response_model=list[MarketResponse])
def list_markets(db: Session = Depends(get_db)):
    statement = select(Market).order_by(Market.name)
    return db.scalars(statement).all()


@router.get("/{market_id}", response_model=MarketResponse)
def get_market(
    market_id: int,
    db: Session = Depends(get_db),
):
    market = db.get(Market, market_id)

    if market is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Market not found.",
        )

    return market
