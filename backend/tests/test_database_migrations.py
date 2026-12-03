from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect


def test_initial_migration_creates_all_tables(tmp_path, monkeypatch):
    database_path = tmp_path / "merokrishi-migration-test.sqlite"
    database_url = f"sqlite+pysqlite:///{database_path}"
    monkeypatch.setenv("MEROKRISHI_DATABASE_URL", database_url)

    backend_dir = Path(__file__).resolve().parents[1]
    config = Config(str(backend_dir / "alembic.ini"))
    command.upgrade(config, "head")

    engine = create_engine(database_url)
    try:
        table_names = set(inspect(engine).get_table_names())
        assert {
            "users", "model_versions", "crop_recommendations", "price_records",
            "forecast_runs", "forecast_points", "audit_logs", "alembic_version",
        } <= table_names
    finally:
        engine.dispose()
