from fastapi import FastAPI

app = FastAPI(
    title="EquityLens API",
    description="AI-powered equity research and financial analysis platform",
    version="0.1.0",
)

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