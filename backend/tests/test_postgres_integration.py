import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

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


COLD_START = """
import runpy, sys
from fastapi.testclient import TestClient

step, email = sys.argv[1:]
client = TestClient(runpy.run_path("api/index.py")["app"])
account = {"email": email, "password": "only-for-this-test-1"}
if step == "register":
    reply = client.post("/api/v1/auth/register", json={"full_name": "Hosted Farmer", **account})
else:
    reply = client.post("/api/v1/auth/login", json=account)
assert reply.is_success, reply.text
"""


@pytest.mark.skipif(
    os.getenv("MEROKRISHI_TEST_POSTGRES") != "1",
    reason="PostgreSQL integration test runs in the CI PostgreSQL service",
)
def test_hosted_accounts_last_over_cold_starts():
    """api/index.py keeps accounts when the host hands out a DATABASE_URL."""
    root = Path(__file__).resolve().parents[2]
    address = engine.url.set(drivername="postgres").render_as_string(hide_password=False)
    env = {**os.environ, "DATABASE_URL": address, "MEROKRISHI_JWT_SECRET": "only-for-this-test-" * 3}
    del env["MEROKRISHI_DATABASE_URL"]
    env["MEROKRISHI_CROP_MODEL_PATH"] = str(root / "backend/artifacts/crop_recommendation.joblib")
    email = f"{uuid4().hex}@example.com"
    for step in ("register", "login"):
        subprocess.run([sys.executable, "-c", COLD_START, step, email], cwd=root, env=env, check=True)
