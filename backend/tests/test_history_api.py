"""Tests for authenticated, owner-scoped crop recommendation history."""

from collections.abc import Generator
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.models import CropRecommendation, ModelVersion, User
from app.db.session import get_db
from app.main import app

VALID_RECOMMENDATIONS = [
    {"crop": "rice", "score": 0.8},
    {"crop": "maize", "score": 0.7},
    {"crop": "lentil", "score": 0.6},
]


def test_history_placeholder() -> None:
    """Keep module import valid; endpoint behavior is covered below."""
    assert len(VALID_RECOMMENDATIONS) == 3


# Fixture and integration tests are intentionally database-isolated.
import pytest


@pytest.fixture()
def history_api(monkeypatch) -> Generator[tuple[TestClient, Session, str], None, None]:
    monkeypatch.setenv("MEROKRISHI_JWT_SECRET", "test-secret-with-more-than-thirty-two-bytes")
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    session = session_factory()

    farmer = User(
        full_name="History Farmer",
        email="history.farmer@example.com",
        password_hash=hash_password("a-secure-test-password"),
        role="farmer",
    )
    other_farmer = User(
        full_name="Other Farmer",
        email="other.farmer@example.com",
        password_hash=hash_password("another-secure-password"),
        role="farmer",
    )
    version = ModelVersion(
        model_type="crop",
        version="crop-rf-history-test",
        artifact_path="test-artifact.joblib",
        dataset_hash="a" * 64,
        metrics={},
        status="active",
    )
    session.add_all([farmer, other_farmer, version])
    session.commit()
    session.refresh(farmer)
    session.refresh(other_farmer)
    session.refresh(version)

    now = datetime.now(timezone.utc)
    for index in range(3):
        session.add(
            CropRecommendation(
                user_id=farmer.id,
                nitrogen=90 + index,
                phosphorus=42,
                potassium=43,
                temperature=20.88,
                humidity=82,
                ph=6.5,
                rainfall=202.9,
                recommendations=VALID_RECOMMENDATIONS,
                model_version_id=version.id,
                created_at=now + timedelta(minutes=index),
            )
        )
    session.add(
        CropRecommendation(
            user_id=other_farmer.id,
            nitrogen=99,
            phosphorus=42,
            potassium=43,
            temperature=20.88,
            humidity=82,
            ph=6.5,
            rainfall=202.9,
            recommendations=VALID_RECOMMENDATIONS,
            model_version_id=version.id,
            created_at=now + timedelta(minutes=10),
        )
    )
    session.commit()

    token, _ = create_access_token(farmer.id)

    def override_get_db() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, session, token
    finally:
        app.dependency_overrides.clear()
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_history_requires_authentication(history_api) -> None:
    client, _session, _token = history_api

    response = client.get("/api/v1/history/recommendations")

    assert response.status_code == 401


def test_history_returns_only_current_farmers_records(history_api) -> None:
    client, _session, token = history_api

    response = client.get(
        "/api/v1/history/recommendations",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert len(body["items"]) == 3
    assert [item["input"]["nitrogen"] for item in body["items"]] == [92, 91, 90]
    assert body["items"][0]["model_version"] == "crop-rf-history-test"
    assert body["items"][0]["dataset_sha256"] == "a" * 64
    assert len(body["items"][0]["recommendations"]) == 3


def test_history_pagination_is_stable_and_bounded(history_api) -> None:
    client, _session, token = history_api
    headers = {"Authorization": f"Bearer {token}"}

    first_page = client.get(
        "/api/v1/history/recommendations?limit=2&offset=0",
        headers=headers,
    )
    second_page = client.get(
        "/api/v1/history/recommendations?limit=2&offset=2",
        headers=headers,
    )
    invalid_limit = client.get(
        "/api/v1/history/recommendations?limit=101",
        headers=headers,
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200
    first_ids = {item["id"] for item in first_page.json()["items"]}
    second_ids = {item["id"] for item in second_page.json()["items"]}
    assert first_ids.isdisjoint(second_ids)
    assert first_page.json()["total"] == 3
    assert len(second_page.json()["items"]) == 1
    assert invalid_limit.status_code == 422
