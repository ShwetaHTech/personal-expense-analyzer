
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def client(tmp_path, monkeypatch):
    import database

    test_database_dir = tmp_path / "test_database"
    test_database_path = test_database_dir / "test_expenses.db"

    monkeypatch.setattr(database, "DATABASE_DIR", test_database_dir)
    monkeypatch.setattr(database, "DATABASE_PATH", test_database_path)

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client
