
import io

VALID_CSV = """transaction_date,description,amount,transaction_type
2026-12-01,Salary,5000,Credit
2026-12-02,Food,100,Debit
"""


def upload_csv(client, filename="test.csv", content=VALID_CSV,
               person_name="TestUser"):
    return client.post(
        "/api/v1/expenses/upload",
        data={"person_name": person_name},
        files={
            "file": (
                filename,
                io.BytesIO(content.encode("utf-8")),
                "text/csv"
            )
        }
    )


def test_home_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_successful_csv_upload(client):
    response = upload_csv(client)
    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"
    assert response.json()["success_records"] == 2


def test_duplicate_csv_upload(client):
    first = upload_csv(client)
    second = upload_csv(client)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["status"] == "DUPLICATE"


def test_invalid_file_extension(client):
    response = upload_csv(
        client,
        filename="document.pdf"
    )
    assert response.status_code == 400


def test_summary_endpoint(client):
    upload_csv(client)

    response = client.get(
        "/api/v1/expenses/summary",
        params={"person_name": "TestUser", "month": "2026-12"}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_income"] == 5000
    assert data["total_expenses"] == 100
    assert data["balance"] == 4900
    assert data["total_transactions"] == 2


def test_invalid_summary_month(client):
    response = client.get(
        "/api/v1/expenses/summary",
        params={"month": "December"}
    )
    assert response.status_code == 400


def test_history_endpoint(client):
    upload_csv(client)

    response = client.get(
        "/api/v1/expenses/history",
        params={"person_name": "TestUser"}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_records"] == 1
    assert data["history"][0]["person_name"] == "TestUser"


def test_individual_history_details(client):
    upload_csv(client)

    history = client.get("/api/v1/expenses/history")
    history_id = history.json()["history"][0]["id"]

    response = client.get(
        f"/api/v1/expenses/history/{history_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == history_id


def test_history_not_found(client):
    response = client.get("/api/v1/expenses/history/9999")
    assert response.status_code == 404


def test_reports_endpoint(client):
    upload_csv(client)

    response = client.get(
        "/api/v1/expenses/reports",
        params={"person_name": "TestUser"}
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_income"] == 5000
    assert data["total_expenses"] == 100
    assert data["total_transactions"] == 2


def test_invalid_report_date(client):
    response = client.get(
        "/api/v1/expenses/reports",
        params={"start_date": "December"}
    )
    assert response.status_code == 400


def test_invalid_report_date_range(client):
    response = client.get(
        "/api/v1/expenses/reports",
        params={
            "start_date": "2026-12-31",
            "end_date": "2026-12-01"
        }
    )
    assert response.status_code == 400


def test_report_pagination_validation(client):
    response = client.get(
        "/api/v1/expenses/reports",
        params={"limit": 0}
    )
    assert response.status_code == 400
