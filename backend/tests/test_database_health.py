from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.db.session import get_db
from app.main import app

client = TestClient(app)


def test_readiness_endpoint_reports_database_connection():
    class FakeDatabase:
        def execute(self, _statement):
            return 1

    def override_get_db():
        yield FakeDatabase()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get("/api/v1/health/ready")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "database": "connected",
        "service": "merokrishi-api",
    }


def test_readiness_endpoint_returns_503_when_database_is_unavailable():
    def override_get_db():
        class UnavailableDatabase:
            def execute(self, _statement):
                raise OperationalError("SELECT 1", {}, RuntimeError("database offline"))

        yield UnavailableDatabase()

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = client.get("/api/v1/health/ready")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 503
    assert response.json()["detail"] == "Database is unavailable"
