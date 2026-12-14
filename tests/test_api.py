import os
import pytest

os.environ["LIBRARY_DB"] = "test_library.db"

import app as library_app
import loans

KEY = {"X-API-Key": "kalvi-dev-key"}


@pytest.fixture
def client():
    library_app.init_db()
    return library_app.app.test_client()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_due_date_is_14_days_later():
    assert loans.due_date("2026-12-06") == "2026-12-20"