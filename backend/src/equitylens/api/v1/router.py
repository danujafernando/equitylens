from fastapi import APIRouter

from equitylens.api.v1 import markets

api_router = APIRouter()

api_router.include_router(
    markets.router,
    prefix="/markets",
    tags=["Markets"],
)
