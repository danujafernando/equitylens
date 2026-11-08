from fastapi import APIRouter

from equitylens.api.v1 import companies, markets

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