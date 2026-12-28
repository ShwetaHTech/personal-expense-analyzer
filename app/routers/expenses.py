from fastapi import APIRouter

router = APIRouter(
    prefix="/api/v1/expenses",
    tags=["Expenses"]
)


@router.get("/test")
def test_expenses_router():
    return {
        "message": "Expenses router is working"
    }