from fastapi import FastAPI
from app.routers import expenses

app = FastAPI(
    title="Personal Expense Analyzer API",
    description="REST API for uploading and analyzing personal expense transactions.",
    version="1.0.0"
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