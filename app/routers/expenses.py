
import tempfile
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from app.services.summary_service import get_expense_summary
from app.services.expense_api_service import process_uploaded_csv
from app.services.history_service import get_processing_history

from app.services.report_service import generate_expense_report

from app.services.history_service import (
    get_processing_history,
    get_history_details
)

router = APIRouter(
    prefix="/api/v1/expenses",
    tags=["Expenses"]
)

MAX_UPLOAD_SIZE = 5 * 1024 * 1024  # 5 MB


@router.get("/test")
def test_expenses_router():
    return {
        "message": "Expenses router is working"
    }


@router.post("/upload")
async def upload_expenses(
    person_name: str = Form(...),
    file: UploadFile = File(...)
):
    filename = Path(file.filename or "").name

    if not filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    if Path(filename).suffix.lower() not in {".csv", ".txt"}:
        raise HTTPException(
            status_code=400,
            detail="Only CSV and TXT files are supported."
        )

    content = await file.read(MAX_UPLOAD_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit."
        )

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_file = Path(temp_dir) / filename
            temp_file.write_bytes(content)

            result = process_uploaded_csv(
                temp_file,
                person_name
            )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the uploaded file."
        ) from error

    finally:
        await file.close()


@router.get("/summary")
def expense_summary(
    person_name: str = None,
    month: str = None
):
    if person_name is not None:
        person_name = person_name.strip()

        if not person_name:
            raise HTTPException(
                status_code=400,
                detail="Person name cannot be empty."
            )

    if month is not None:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Month must be in YYYY-MM format."
            )

    return get_expense_summary(
        person_name=person_name,
        month=month
    )


@router.get("/history")
def expense_history(
    person_name: str = None,
    status: str = None,
    limit: int = 20,
    offset: int = 0
):
    if person_name is not None:
        person_name = person_name.strip()
        if not person_name:
            raise HTTPException(
                status_code=400,
                detail="Person name cannot be empty."
            )

    if status is not None:
        status = status.strip().upper()
        allowed_statuses = {
            "COMPLETED", "PARTIAL", "FAILED",
            "DUPLICATE", "PROCESSING"
        }

        if status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid status value."
            )

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100."
        )

    if offset < 0:
        raise HTTPException(
            status_code=400,
            detail="Offset cannot be negative."
        )

    return get_processing_history(
        person_name=person_name,
        status=status,
        limit=limit,
        offset=offset
    )

#  for individual history details
@router.get("/history/{history_id}")
def individual_history_details(history_id: int):
    if history_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="History ID must be a positive integer."
        )

    result = get_history_details(history_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="History record not found."
        )

    return result

 #for generating expense reports
@router.get("/reports")
def expense_reports(
    person_name: str = None,
    start_date: str = None,
    end_date: str = None,
    limit: int = 100,
    offset: int = 0
):
    if person_name is not None:
        person_name = person_name.strip()

        if not person_name:
            raise HTTPException(
                status_code=400,
                detail="Person name cannot be empty."
            )

    if start_date is not None:
        try:
            datetime.strptime(start_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Start date must be in YYYY-MM-DD format."
            )

    if end_date is not None:
        try:
            datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="End date must be in YYYY-MM-DD format."
            )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date."
        )

    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 500."
        )

    if offset < 0:
        raise HTTPException(
            status_code=400,
            detail="Offset cannot be negative."
        )

    return generate_expense_report(
        person_name=person_name,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset
    )
