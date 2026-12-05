"""Crop recommendation API integration tests."""

from collections.abc import Generator
from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.models import CropRecommendation, ModelVersion, User
from app.db.session import get_db
from app.main import app
from app.ml.crop_model import train_crop_model
from app.ml.crop_service import CropModelBundle, get_crop_model
from app.ml.datasets import load_crop_dataset

ROOT = Path(__file__).resolve().parents[2]
VALID_INPUT = {
    "nitrogen": 90,
    "phosphorus": 42,
    "potassium": 43,
    "temperature": 20.88,
    "humidity": 82.0,
    "ph": 6.5,
    "rainfall": 202.9,
}


@pytest.fixture()
def crop_api(monkeypatch) -> Generator[tuple[TestClient, Session, str, CropModelBundle], None, None]:
    monkeypatch.setenv("MEROKRISHI_JWT_SECRET", "test-secret-with-more-than-thirty-two-bytes")
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    session = session_factory()
    user = User(
        full_name="Crop API Farmer",
        email="crop.farmer@example.com",
        password_hash=hash_password("a-secure-test-password"),
        role="farmer",
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    dataset = load_crop_dataset(ROOT / "data/raw/crop_recommendation.csv")
    trained = train_crop_model(dataset, n_estimators=10, cv_folds=3)
    bundle = CropModelBundle(
        model=trained.model,
        version="crop-rf-test-version",
        dataset_sha256="a" * 64,
        metrics=trained.metrics,
        artifact_path="test-artifact.joblib",
        feature_ranges={
            feature: (float(dataset[feature].min()), float(dataset[feature].max()))
            for feature in ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
        },
    )
    token, _ = create_access_token(user.id)

    def override_get_db() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_crop_model] = lambda: bundle
    try:
        with TestClient(app) as client:
            yield client, session, token, bundle
    finally:
        app.dependency_overrides.clear()
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_crop_recommendation_requires_authentication(crop_api) -> None:
    client, _session, _token, _bundle = crop_api

    response = client.post("/api/v1/crop/recommendations", json=VALID_INPUT)

    assert response.status_code == 401


def test_crop_recommendation_returns_top_three_and_persists_history(crop_api) -> None:
    client, session, token, bundle = crop_api

    response = client.post(
        "/api/v1/crop/recommendations",
        json=VALID_INPUT,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    body = response.json()
    assert len(body["recommendations"]) == 3
    assert body["model_version"] == bundle.version
    assert body["dataset_sha256"] == bundle.dataset_sha256
    assert all(0 <= item["model_score"] <= 1 for item in body["recommendations"])
    assert body["recommendations"][0]["model_score"] >= body["recommendations"][1]["model_score"]
    assert body["recommendations"][1]["model_score"] >= body["recommendations"][2]["model_score"]

    record = session.get(CropRecommendation, body["id"])
    assert record is not None
    assert record.user_id == 1
    assert record.nitrogen == VALID_INPUT["nitrogen"]
    assert len(record.recommendations) == 3
    version = session.get(ModelVersion, record.model_version_id)
    assert version is not None
    assert version.model_type == "crop"
    assert version.status == "active"
    assert version.dataset_hash == bundle.dataset_sha256


def test_repeated_recommendations_reuse_model_version_record(crop_api) -> None:
    client, session, token, _bundle = crop_api
    headers = {"Authorization": f"Bearer {token}"}

    first = client.post("/api/v1/crop/recommendations", json=VALID_INPUT, headers=headers)
    second = client.post("/api/v1/crop/recommendations", json=VALID_INPUT, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 201
    version_count = session.scalar(
        select(func.count()).select_from(ModelVersion).where(ModelVersion.model_type == "crop")
    )
    assert version_count == 1



def test_new_crop_artifact_retires_previous_active_version(crop_api) -> None:
    client, session, token, bundle = crop_api
    headers = {"Authorization": f"Bearer {token}"}
    first = client.post("/api/v1/crop/recommendations", json=VALID_INPUT, headers=headers)
    assert first.status_code == 201

    replacement = replace(
        bundle,
        version="crop-rf-replacement-version",
        artifact_path="replacement-artifact.joblib",
    )
    app.dependency_overrides[get_crop_model] = lambda: replacement
    second = client.post("/api/v1/crop/recommendations", json=VALID_INPUT, headers=headers)

    assert second.status_code == 201
    versions = session.scalars(
        select(ModelVersion).where(ModelVersion.model_type == "crop")
    ).all()
    status_by_version = {item.version: item.status for item in versions}
    assert status_by_version[bundle.version] == "retired"
    assert status_by_version[replacement.version] == "active"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("nitrogen", -1),
        ("phosphorus", 501),
        ("potassium", -0.1),
        ("temperature", 71),
        ("humidity", 101),
        ("humidity", -1),
        ("ph", 14.1),
        ("ph", -0.1),
        ("rainfall", -1),
    ],
)
def test_crop_recommendation_rejects_out_of_range_inputs(crop_api, field, value) -> None:
    client, _session, token, _bundle = crop_api
    invalid_input = {**VALID_INPUT, field: value}

    response = client.post(
        "/api/v1/crop/recommendations",
        json=invalid_input,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422



@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("nitrogen", float("nan")),
        ("phosphorus", float("inf")),
        ("potassium", float("-inf")),
        ("temperature", float("nan")),
        ("humidity", float("inf")),
        ("ph", float("nan")),
        ("rainfall", float("inf")),
    ],
)
def test_crop_recommendation_rejects_non_finite_inputs(crop_api, field, value) -> None:
    client, _session, token, _bundle = crop_api
    invalid_input = {**VALID_INPUT, field: value}

    response = client.post(
        "/api/v1/crop/recommendations",
        json=invalid_input,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("nitrogen", 141),
        ("phosphorus", 4),
        ("potassium", 206),
        ("temperature", 50),
        ("humidity", 10),
        ("ph", 10),
        ("rainfall", 300),
    ],
)
def test_crop_recommendation_rejects_values_outside_training_domain(
    crop_api,
    field: str,
    value: float,
) -> None:
    client, _session, token, _bundle = crop_api
    out_of_domain_input = {**VALID_INPUT, field: value}

    response = client.post(
        "/api/v1/crop/recommendations",
        json=out_of_domain_input,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422
    assert field in response.json()["detail"]

def test_crop_recommendation_rejects_unknown_fields(crop_api) -> None:
    client, _session, token, _bundle = crop_api
    invalid_input = {**VALID_INPUT, "role": "admin"}

    response = client.post(
        "/api/v1/crop/recommendations",
        json=invalid_input,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


def test_crop_recommendation_does_not_return_internal_model_metadata(crop_api) -> None:
    client, _session, token, _bundle = crop_api
    response = client.post(
        "/api/v1/crop/recommendations",
        json=VALID_INPUT,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    body = response.json()
    assert "artifact_path" not in body
    assert "metrics" not in body
    assert "password_hash" not in body
