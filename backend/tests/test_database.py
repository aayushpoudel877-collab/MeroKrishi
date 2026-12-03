from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, event, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.models import (
    CropRecommendation,
    ForecastPoint,
    ForecastRun,
    ModelVersion,
    PriceRecord,
    User,
)
from app.db.session import get_db


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_schema_contains_expected_application_tables(db_session):
    table_names = set(inspect(db_session.bind).get_table_names())
    assert {
        "users", "model_versions", "crop_recommendations", "price_records",
        "forecast_runs", "forecast_points", "audit_logs",
    } <= table_names


def test_user_and_crop_recommendation_can_be_saved(db_session):
    user = User(
        full_name="Test Farmer",
        email="farmer@example.test",
        password_hash="test-hash-not-a-real-password",
    )
    db_session.add(user)
    db_session.flush()
    recommendation = CropRecommendation(
        user_id=user.id,
        nitrogen=90,
        phosphorus=42,
        potassium=43,
        temperature=25.5,
        humidity=80,
        ph=6.5,
        rainfall=200,
        recommendations=[{"crop": "test-crop", "score": 0.8}],
    )
    db_session.add(recommendation)
    db_session.commit()

    saved = db_session.get(CropRecommendation, recommendation.id)
    assert saved is not None
    assert saved.user_id == user.id
    assert saved.recommendations[0]["crop"] == "test-crop"


def test_price_observation_is_saved_with_decimal_precision(db_session):
    record = PriceRecord(
        commodity="Tomato", grade="Big (Indian)", market="Kalimati",
        observed_on=date(2024, 1, 1), minimum_price=Decimal("40.00"),
        maximum_price=Decimal("60.00"), average_price=Decimal("50.00"),
        source_name="Test source",
    )
    db_session.add(record)
    db_session.commit()
    assert db_session.get(PriceRecord, record.id).average_price == Decimal("50.0000")


def test_duplicate_price_observation_is_rejected(db_session):
    values = {
        "commodity": "Tomato", "grade": "Big", "market": "Kalimati",
        "observed_on": date(2024, 1, 1), "minimum_price": Decimal(40),
        "maximum_price": Decimal(60), "average_price": Decimal(50),
        "source_name": "Test source",
    }
    db_session.add(PriceRecord(**values))
    db_session.commit()
    db_session.add(PriceRecord(**values))
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_forecast_point_requires_existing_forecast_run(db_session):
    db_session.add(
        ForecastPoint(
            forecast_run_id=999, forecast_date=date(2024, 1, 2),
            predicted_price=Decimal(50),
        )
    )
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_forecast_run_and_model_version_relationship(db_session):
    version = ModelVersion(
        model_type="price", version="price-test-1",
        artifact_path="artifacts/price-test.joblib", status="candidate",
        metrics={"mae": 3.2},
    )
    db_session.add(version)
    db_session.flush()
    run = ForecastRun(commodity="Tomato", model_version_id=version.id, horizon_days=7)
    db_session.add(run)
    db_session.flush()
    point = ForecastPoint(
        forecast_run_id=run.id, forecast_date=date(2024, 1, 2),
        predicted_price=Decimal("50.25"),
    )
    db_session.add(point)
    db_session.commit()
    assert point.id is not None


def test_database_dependency_yields_and_closes_session(monkeypatch):
    class FakeSession:
        closed = False

        def close(self):
            self.closed = True

    fake_session = FakeSession()
    monkeypatch.setattr("app.db.session.SessionLocal", lambda: fake_session)
    generator = get_db()
    assert next(generator) is fake_session
    with pytest.raises(StopIteration):
        next(generator)
    assert fake_session.closed is True


def test_average_price_outside_minimum_maximum_is_rejected(db_session):
    invalid_record = PriceRecord(
        commodity="Tomato",
        grade="Big",
        market="Kalimati",
        observed_on=date(2024, 1, 1),
        minimum_price=Decimal(40),
        maximum_price=Decimal(60),
        average_price=Decimal(70),
        source_name="Test source",
    )
    db_session.add(invalid_record)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()
