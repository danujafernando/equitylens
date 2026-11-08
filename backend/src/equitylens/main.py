from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from equitylens.api.router import api_router
from equitylens.core.database import engine

app = FastAPI(
    title="EquityLens API",
    description="AI-powered equity research and financial analysis platform",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {
        "application": "EquityLens",
        "message": "Welcome to EquityLens API",
        "version": "0.1.0",
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "EquityLens",
    }

@app.get("/health/database")
def database_health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {
        "status": "connected",
        "database": "PostgreSQL",
    }