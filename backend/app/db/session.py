"""Database engine, connection settings and request-scoped sessions."""

from collections.abc import Generator
import os

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


def get_database_url() -> str:
    """Return the configured database URL.

    The fallback is intended only for local Docker Compose development.
    Production deployments must provide MEROKRISHI_DATABASE_URL explicitly.
    """
    return os.getenv(
        "MEROKRISHI_DATABASE_URL",
        "postgresql+psycopg://merokrishi:merokrishi@localhost:5432/merokrishi",
    )


def build_engine(database_url: str | None = None) -> Engine:
    """Create an engine with safe connection defaults for PostgreSQL and tests."""
    url = database_url or get_database_url()
    options: dict[str, object] = {"pool_pre_ping": True}

    if url.startswith("sqlite"):
        options["connect_args"] = {"check_same_thread": False}
        if ":memory:" in url:
            options["poolclass"] = StaticPool

    engine = create_engine(url, **options)

    if url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def enable_sqlite_foreign_keys(dbapi_connection, _connection_record) -> None:
            """Enable foreign-key enforcement in SQLite test databases."""
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


engine = build_engine()
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Yield one database session per request and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
