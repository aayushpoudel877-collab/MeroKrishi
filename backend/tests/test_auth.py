"""Authentication, token and authorization API tests."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import decode_access_token, hash_password, verify_password
from app.db.base import Base
from app.db.models import User
from app.db.session import get_db
from app.main import app


@pytest.fixture()
def auth_client(monkeypatch) -> Generator[tuple[TestClient, Session], None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    session = test_session_factory()

    def override_get_db() -> Generator[Session, None, None]:
        yield session

    monkeypatch.setenv("MEROKRISHI_JWT_SECRET", "test-secret-with-more-than-thirty-two-bytes")
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, session
    finally:
        app.dependency_overrides.clear()
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


def register_user(client: TestClient, email: str = "farmer@example.com") -> dict:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "  Test   Farmer  ",
            "email": email,
            "password": "a-secure-test-password",
        },
    )
    assert response.status_code == 201
    return response.json()


def login_user(client: TestClient, email: str = "farmer@example.com") -> str:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "a-secure-test-password"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def test_password_hashing_does_not_store_plaintext() -> None:
    password = "a-secure-test-password"
    password_hash = hash_password(password)

    assert password_hash != password
    assert password_hash.startswith("$argon2")
    assert verify_password(password, password_hash)
    assert not verify_password("incorrect-password", password_hash)


def test_registration_creates_farmer_and_never_returns_password_hash(auth_client) -> None:
    client, _session = auth_client

    user = register_user(client)

    assert user["full_name"] == "Test Farmer"
    assert user["email"] == "farmer@example.com"
    assert user["role"] == "farmer"
    assert "password" not in user
    assert "password_hash" not in user


def test_public_registration_cannot_assign_admin_role(auth_client) -> None:
    client, _session = auth_client
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test Farmer",
            "email": "role@example.com",
            "password": "a-secure-test-password",
            "role": "admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "farmer"


def test_registration_normalizes_email_and_rejects_duplicates(auth_client) -> None:
    client, _session = auth_client
    register_user(client)

    duplicate = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Another Farmer",
            "email": "FARMER@example.com",
            "password": "another-secure-password",
        },
    )

    assert duplicate.status_code == 409


def test_registration_rejects_short_password(auth_client) -> None:
    client, _session = auth_client
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test Farmer",
            "email": "short@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_login_returns_signed_expiring_bearer_token(auth_client) -> None:
    client, _session = auth_client
    register_user(client)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "FARMER@example.com", "password": "a-secure-test-password"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 1800
    assert decode_access_token(body["access_token"])["sub"] == "1"


def test_login_rejects_wrong_password_without_disclosing_account_state(auth_client) -> None:
    client, _session = auth_client
    register_user(client)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "farmer@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_rejects_unknown_account_with_same_generic_error(auth_client) -> None:
    client, _session = auth_client
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "unknown@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_current_user_endpoint_requires_valid_bearer_token(auth_client) -> None:
    client, _session = auth_client
    register_user(client)

    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    ).status_code == 401


def test_current_user_endpoint_returns_only_safe_profile_fields(auth_client) -> None:
    client, _session = auth_client
    register_user(client)
    token = login_user(client)

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "farmer@example.com"
    assert "password_hash" not in response.json()


def test_inactive_account_cannot_login_or_use_existing_token(auth_client) -> None:
    client, session = auth_client
    register_user(client)
    token = login_user(client)
    user = session.query(User).filter_by(email="farmer@example.com").one()
    user.is_active = False
    session.commit()

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "farmer@example.com", "password": "a-secure-test-password"},
    )
    profile_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert login_response.status_code == 401
    assert profile_response.status_code == 401


def test_farmer_is_forbidden_from_administrator_route(auth_client) -> None:
    client, _session = auth_client
    register_user(client)
    token = login_user(client)

    response = client.get(
        "/api/v1/admin/access-check",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_administrator_can_access_administrator_route(auth_client) -> None:
    client, session = auth_client
    register_user(client)
    user = session.query(User).filter_by(email="farmer@example.com").one()
    user.role = "admin"
    session.commit()
    token = login_user(client)

    response = client.get(
        "/api/v1/admin/access-check",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "access": "admin"}


def test_jwt_secret_must_be_at_least_32_bytes(monkeypatch) -> None:
    monkeypatch.setenv("MEROKRISHI_JWT_SECRET", "too-short")
    with pytest.raises(RuntimeError, match="at least 32 bytes"):
        from app.core.security import get_jwt_secret

        get_jwt_secret()


def test_jwt_secret_is_required(monkeypatch) -> None:
    monkeypatch.delenv("MEROKRISHI_JWT_SECRET", raising=False)
    from app.core.security import get_jwt_secret

    with pytest.raises(RuntimeError, match="must be configured"):
        get_jwt_secret()


def test_logout_revokes_only_the_presented_token(auth_client) -> None:
    client, _session = auth_client
    register_user(client)
    first = {"Authorization": f"Bearer {login_user(client)}"}
    second = {"Authorization": f"Bearer {login_user(client)}"}

    assert client.post("/api/v1/auth/logout", headers=first).status_code == 204
    assert client.get("/api/v1/auth/me", headers=first).status_code == 401
    assert client.get("/api/v1/auth/me", headers=second).status_code == 200
