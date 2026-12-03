import os

import pytest
from sqlalchemy import inspect, text

from app.db.session import engine


@pytest.mark.skipif(
    os.getenv("MEROKRISHI_TEST_POSTGRES") != "1",
    reason="PostgreSQL integration test runs in the CI PostgreSQL service",
)
def test_postgresql_connection_and_migrated_schema():
    with engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar_one() == 1

    table_names = set(inspect(engine).get_table_names())
    assert {
        "users", "model_versions", "crop_recommendations", "price_records",
        "forecast_runs", "forecast_points", "audit_logs", "alembic_version",
    } <= table_names
