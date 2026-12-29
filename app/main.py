
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import expenses
from database import initialize_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables when the API starts.
    initialize_database()
    yield


app = FastAPI(
    title="Personal Expense Analyzer API",
    description="REST API for uploading and analyzing personal expense transactions.",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Personal Expense Analyzer API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


app.include_router(expenses.router)
