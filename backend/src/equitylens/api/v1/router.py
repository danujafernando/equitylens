from fastapi import APIRouter

from equitylens.api.v1 import (
    companies,
    financial_periods,
    markets,
    documents
)

api_router = APIRouter()

api_router.include_router(
    markets.router,
    prefix="/markets",
    tags=["Markets"],
)

api_router.include_router(
    companies.router,
    prefix="/companies",
    tags=["Companies"],
)

api_router.include_router(
    financial_periods.router,
    tags=["Financial Periods"],
)

api_router.include_router(documents.router)