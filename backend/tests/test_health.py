from fastapi.testclient import TestClient

from app.main import app, get_allowed_origins

client = TestClient(app)


def test_health_endpoint_returns_service_status() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "merokrishi-api",
        "version": "0.1.0",
    }


def test_api_docs_and_openapi_are_available() -> None:
    assert client.get("/api/v1/docs").status_code == 200
    assert client.get("/api/v1/openapi.json").status_code == 200


def test_cors_allows_configured_frontend_origin() -> None:
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-credentials" not in response.headers


def test_cors_rejects_unconfigured_origin() -> None:
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_cors_rejects_methods_not_used_by_current_api() -> None:
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400


def test_cors_origins_can_be_configured(monkeypatch) -> None:
    monkeypatch.setenv(
        "AGROSATHI_CORS_ORIGINS",
        " https://example.com/,https://app.example.com,https://example.com/ ,* ",
    )

    assert get_allowed_origins() == [
        "https://example.com",
        "https://app.example.com",
    ]


def test_empty_cors_configuration_disables_cross_origin_access(monkeypatch) -> None:
    monkeypatch.setenv("AGROSATHI_CORS_ORIGINS", " , ")

    assert get_allowed_origins() == []


def test_new_merokrishi_cors_setting_takes_precedence(monkeypatch) -> None:
    monkeypatch.setenv("AGROSATHI_CORS_ORIGINS", "https://legacy.example")
    monkeypatch.setenv("MEROKRISHI_CORS_ORIGINS", "https://new.example")

    assert get_allowed_origins() == ["https://new.example"]
