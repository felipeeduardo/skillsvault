from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.main import app
from app.modules import health

client = TestClient(app)


def test_ready_with_postgres() -> None:
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_database_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail() -> None:
        raise OperationalError(None, None, Exception("sensitive"))

    monkeypatch.setattr(health, "check_database", fail)
    assert client.get("/api/v1/health/live").json() == {"status": "ok"}
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 503
    assert response.json()["code"] == "not_ready"
    assert UUID(response.json()["request_id"])
    assert "sensitive" not in response.text
