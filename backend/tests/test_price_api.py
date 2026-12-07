"""API tests for price browsing, stale forecast protection and admin imports."""

from collections.abc import Generator
from datetime import UTC, date, datetime, time, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.models import (
    AuditLog,
    ForecastPoint,
    ForecastRun,
    ModelVersion,
    PriceRecord,
    User,
)
from app.db.session import get_db
from app.main import app

CSV_HEADER = "commodity,date,unit,minimum_npr,maximum_npr,average_npr\n"


@pytest.fixture()
def price_api(monkeypatch) -> Generator[tuple[TestClient, Session, str, str], None, None]:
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
        full_name="Price Farmer",
        email="price.farmer@example.com",
        password_hash=hash_password("secure-farmer-test-password"),
        role="farmer",
    )
    admin = User(
        full_name="Price Admin",
        email="price.admin@example.com",
        password_hash=hash_password("secure-admin-test-password"),
        role="admin",
    )
    session.add_all([farmer, admin])
    session.commit()
    session.refresh(farmer)
    session.refresh(admin)

    today = date.today()
    for index in range(35):
        average = Decimal(40) + Decimal(index) / Decimal(10)
        session.add(
            PriceRecord(
                commodity="Tomato Big(Nepali)",
                grade="",
                market="Kalimati",
                observed_on=today - timedelta(days=34 - index),
                unit="NPR/kg",
                minimum_price=average - Decimal(2),
                maximum_price=average + Decimal(2),
                average_price=average,
                source_name="test source",
            )
        )
    for index in range(30):
        observed = date(2020, 1, 1) + timedelta(days=index)
        session.add(
            PriceRecord(
                commodity="Old Onion",
                grade="",
                market="Kalimati",
                observed_on=observed,
                unit="NPR/kg",
                minimum_price=Decimal(20),
                maximum_price=Decimal(24),
                average_price=Decimal(22),
                source_name="old test source",
            )
        )
    session.commit()

    farmer_token, _ = create_access_token(farmer.id)
    admin_token, _ = create_access_token(admin.id)

    def override_get_db() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, session, farmer_token, admin_token
    finally:
        app.dependency_overrides.clear()
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_public_price_list_and_history(price_api) -> None:
    client, _session, _farmer_token, _admin_token = price_api

    vegetables = client.get("/api/v1/prices/vegetables")
    history = client.get(
        "/api/v1/prices/Tomato%20Big%28Nepali%29/history?limit=5"
    )

    assert vegetables.status_code == 200
    assert vegetables.json()["total"] == 2
    assert history.status_code == 200
    assert history.json()["total"] == 35
    assert len(history.json()["items"]) == 5
    assert history.json()["items"][0]["average_price"] == "43.4000"
    assert history.json()["unit"] == "NPR/kg"


def test_forecast_returns_limited_baseline_points_and_persists_run(price_api) -> None:
    client, session, _farmer_token, _admin_token = price_api

    response = client.get(
        "/api/v1/prices/Tomato%20Big%28Nepali%29/forecast?horizon=3"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["model_type"] == "previous_observation_baseline"
    assert body["horizon_days"] == 3
    assert len(body["items"]) == 3
    assert body["items"][0]["predicted_price_npr_per_kg"] == "43.4000"
    assert body["data_is_current"] is True
    assert session.query(PriceRecord).count() == 65



def test_forecast_versions_are_distinct_across_commodity_grades(price_api) -> None:
    """Distinct price histories must not share one model version."""
    client, session, _farmer_token, _admin_token = price_api
    today = date.today()
    for index in range(35):
        session.add(
            PriceRecord(
                commodity="Tomato Big(Nepali)",
                grade="Grade A",
                market="Kalimati",
                observed_on=today - timedelta(days=34 - index),
                unit="NPR/kg",
                minimum_price=Decimal(60),
                maximum_price=Decimal(70),
                average_price=Decimal(65),
                source_name="graded test source",
            )
        )
    session.commit()

    base = client.get("/api/v1/prices/Tomato%20Big%28Nepali%29/forecast?horizon=1")
    graded = client.get(
        "/api/v1/prices/Tomato%20Big%28Nepali%29/forecast?grade=Grade%20A&horizon=1"
    )

    assert base.status_code == 200
    assert graded.status_code == 200
    assert base.json()["model_version"] != graded.json()["model_version"]
    assert base.json()["dataset_sha256"] != graded.json()["dataset_sha256"]
    assert base.json()["items"][0]["predicted_price_npr_per_kg"] == "43.4000"
    assert graded.json()["items"][0]["predicted_price_npr_per_kg"] == "65.0000"


def test_forecast_refuses_stale_historical_data(price_api) -> None:
    client, _session, _farmer_token, _admin_token = price_api

    response = client.get("/api/v1/prices/Old%20Onion/forecast")

    assert response.status_code == 409
    assert "dataset is more than 30 days old" in response.json()["detail"]


def test_price_csv_upload_requires_admin_and_is_idempotent(price_api) -> None:
    client, session, farmer_token, admin_token = price_api
    content = (CSV_HEADER + "Potato,2025-01-01,Kg,30,40,35\n").encode()

    denied = client.post(
        "/api/v1/admin/prices/upload",
        headers={"Authorization": f"Bearer {farmer_token}"},
        files={"file": ("prices.csv", content, "text/csv")},
    )
    first = client.post(
        "/api/v1/admin/prices/upload",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("prices.csv", content, "text/csv")},
    )
    second = client.post(
        "/api/v1/admin/prices/upload",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("prices.csv", content, "text/csv")},
    )

    assert denied.status_code == 403
    assert first.status_code == 201
    assert first.json()["rows_inserted"] == 1
    assert second.status_code == 201
    assert second.json()["rows_inserted"] == 0
    assert second.json()["rows_unchanged"] == 1
    assert session.query(PriceRecord).filter_by(commodity="Potato").count() == 1
    assert session.query(AuditLog).filter_by(action="price_csv_import").count() == 2


def test_price_csv_upload_rejects_invalid_file_without_partial_import(price_api) -> None:
    client, session, _farmer_token, admin_token = price_api
    content = (
        CSV_HEADER
        + "Potato,2025-01-01,Kg,30,40,35\n"
        + "Tomato,not-a-date,Kg,30,40,35\n"
    ).encode()

    response = client.post(
        "/api/v1/admin/prices/upload",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("prices.csv", content, "text/csv")},
    )

    assert response.status_code == 422
    assert session.query(PriceRecord).filter_by(commodity="Potato").count() == 0


def test_historical_forecast_is_explicit_and_dated(price_api) -> None:
    client, _session, _farmer_token, _admin_token = price_api

    response = client.get("/api/v1/prices/Old%20Onion/forecast?historical=true")

    assert response.status_code == 200
    body = response.json()
    assert body["data_is_current"] is False
    assert body["forecast_as_of"] == "2020-01-30"
    assert len(body["items"]) == 7
    assert body["items"][0]["forecast_date"] == "2020-01-31"
    assert body["items"][-1]["forecast_date"] == "2020-02-06"
    assert "Historical demonstration" in body["warning"]


def test_model_evaluation_requires_admin_and_returns_verified_provenance(price_api) -> None:
    from app.ml.crop_service import CropModelBundle, get_crop_model

    client, _session, farmer_token, admin_token = price_api
    bundle = CropModelBundle(
        model=None, version="crop-rf-fixture", dataset_sha256="a" * 64,
        metrics={"random_forest": {"accuracy": 0.75}}, artifact_path="internal-path",
        feature_ranges={},
    )
    app.dependency_overrides[get_crop_model] = lambda: bundle
    path = "/api/v1/admin/models/evaluations"

    assert client.get(path).status_code == 401
    assert client.get(path, headers={"Authorization": f"Bearer {farmer_token}"}).status_code == 403
    report = client.get(path, headers={"Authorization": f"Bearer {admin_token}"})
    assert report.status_code == 200
    assert report.json()["model_version"] == bundle.version
    assert report.json()["metrics"] == bundle.metrics
    assert "artifact_path" not in report.json()


def test_forecast_with_elapsed_dates_requires_historical_mode(price_api, monkeypatch) -> None:
    from app.api.routes import prices

    client, _session, _farmer_token, _admin_token = price_api
    observed_through = date.today()

    monkeypatch.setattr(prices, "market_today", lambda: observed_through + timedelta(days=10))
    path = "/api/v1/prices/Tomato%20Big%28Nepali%29/forecast"

    current = client.get(path)
    assert current.status_code == 409
    assert "start in the past" in current.json()["detail"]

    historical = client.get(path + "?historical=true")
    assert historical.status_code == 200
    assert historical.json()["data_is_current"] is False
    assert historical.json()["items"][0]["forecast_date"] == (
        observed_through + timedelta(days=1)
    ).isoformat()


def test_history_for_existing_series_returns_empty_page_for_outside_dates(price_api) -> None:
    client, _session, _farmer_token, _admin_token = price_api

    response = client.get(
        "/api/v1/prices/Tomato%20Big%28Nepali%29/history?end_date=1900-01-01"
    )

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0
    assert response.json()["data_through_date"] == date.today().isoformat()
    assert client.get("/api/v1/prices/Unknown/history").status_code == 404


@pytest.mark.parametrize(
    "row",
    [b'"unterminated', b"x" * 200_000, b"Tom\x00ato,2024-01-01,kg,10,20,15"],
    ids=["unterminated-quote", "oversized-field", "nul-byte"],
)
def test_invalid_csv_parser_input_returns_422(price_api, row) -> None:
    client, session, _farmer_token, admin_token = price_api
    before = session.query(PriceRecord).count()

    response = client.post(
        "/api/v1/admin/prices/upload",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("bad.csv", CSV_HEADER.encode() + row, "text/csv")},
    )

    assert response.status_code == 422
    assert session.query(PriceRecord).count() == before


def test_imported_names_with_slashes_are_available_by_query(price_api) -> None:
    client, _session, _farmer_token, admin_token = price_api
    commodity = "Local/Hybrid & Fresh"
    rows = "".join(
        f"{commodity},{date.today() - timedelta(days=day)},kg,10,20,15\n"
        for day in range(30)
    )
    imported = client.post(
        "/api/v1/admin/prices/upload",
        headers={"Authorization": f"Bearer {admin_token}"},
        files={"file": ("prices.csv", (CSV_HEADER + rows).encode(), "text/csv")},
    )

    assert imported.status_code == 201
    history = client.get("/api/v1/prices/history", params={"commodity": commodity})
    forecast = client.get("/api/v1/prices/forecast", params={"commodity": commodity})
    assert history.status_code == 200
    assert history.json()["total"] == 30
    assert history.json()["items"][0]["commodity"] == commodity
    assert forecast.status_code == 200
    assert len(forecast.json()["items"]) == 7


def test_daily_market_keeps_issued_forecasts_separate_from_replays(price_api):
    client, db, *_ = price_api
    day = date.today()
    cutoff = datetime.combine(day, time.min, timezone(timedelta(hours=5, minutes=45))).astimezone(UTC)
    # Two eligible runs, an after-cutoff run, and an unrelated grade.
    for index, (offset, grade, predicted) in enumerate([
        (-60, "", 40), (-1, "", 41), (0, "", 42), (-1, "premium", 99),
    ]):
        version = ModelVersion(model_type="price", version=f"test-{index}",
                               artifact_path="builtin:persistence", metrics={"grade": grade})
        db.add(version)
        db.flush()
        run = ForecastRun(commodity="Tomato Big(Nepali)", market="Kalimati",
                          model_version_id=version.id, data_through_date=day - timedelta(days=1),
                          horizon_days=1, forecast_generated_at=cutoff + timedelta(seconds=offset))
        db.add(run)
        db.flush()
        db.add(ForecastPoint(forecast_run_id=run.id, forecast_date=day, predicted_price=predicted))
    db.commit()
    result = client.get("/api/v1/prices/daily", params={"day": day.isoformat()})
    assert result.status_code == 200
    row = result.json()["items"][0]
    for field, expected in {"actual": "43.4", "change": "0.1", "predicted": "43.3",
                            "error": "0.1", "issued": "41", "issued_error": "2.4"}.items():
        assert Decimal(str(row[field])) == Decimal(expected)
    early = client.get("/api/v1/prices/daily?day=2020-01-01").json()["items"][0]
    assert early["predicted"] is None and early["change"] is None and early["issued"] is None
    empty = client.get("/api/v1/prices/daily?day=2000-01-01").json()
    assert empty["items"] == [] and empty["latest"] == day.isoformat()


def test_reused_legacy_forecast_version_recovers_grade_from_exact_history(price_api):
    client, db, *_ = price_api
    path = "/api/v1/prices/Tomato%20Big%28Nepali%29/forecast?horizon=1"
    first = client.get(path)
    assert first.status_code == 200
    version = db.query(ModelVersion).filter_by(version=first.json()["model_version"]).one()
    version.metrics = {key: value for key, value in version.metrics.items() if key != "grade"}
    db.commit()
    second = client.get(path)
    assert second.status_code == 200
    assert second.json()["model_version"] == first.json()["model_version"]
    db.refresh(version)
    assert version.metrics["grade"] == ""
