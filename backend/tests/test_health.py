import pytest
from sqlalchemy.exc import OperationalError

from app.database import get_db
from app.main import app


class WorkingSession:
    def execute(self, statement):
        return None


class BrokenSession:
    def execute(self, statement):
        raise OperationalError("SELECT 1", {}, Exception("secret-host refused"))


def test_healthy(client):
    app.dependency_overrides[get_db] = WorkingSession

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_database_down_returns_503_without_details(client):
    app.dependency_overrides[get_db] = BrokenSession

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "unavailable"}


@pytest.mark.parametrize("origin", ["http://localhost:5173", "http://example.test"])
def test_cors_allows_configured_origins(client, origin):
    app.dependency_overrides[get_db] = WorkingSession

    response = client.get("/api/health", headers={"Origin": origin})

    assert response.headers["access-control-allow-origin"] == origin


def test_cors_ignores_other_origins(client):
    app.dependency_overrides[get_db] = WorkingSession

    response = client.get("/api/health", headers={"Origin": "http://evil.test"})

    assert "access-control-allow-origin" not in response.headers
