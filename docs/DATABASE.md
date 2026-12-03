# PostgreSQL database foundation

## Scope of this phase

This phase creates the PostgreSQL connection/session layer, the first relational schema, Alembic migrations, a local Docker Compose database and database tests. Authentication is implemented in a follow-up milestone. Prediction endpoints, CSV ingestion and frontend features remain separate milestones.

## Local setup

1. Install Docker Desktop or Docker Engine with the Compose plugin.
2. Copy the root environment template to .env (on Windows, copy the file manually).
3. Start PostgreSQL from the repository root: docker compose up -d postgres.
4. Wait until docker compose ps reports the database as healthy.
5. From backend/, create and activate a Python virtual environment.
6. Install dependencies: pip install -r requirements-dev.txt.
7. Apply migrations: alembic upgrade head.
8. Run tests: python -m pytest -q and ruff check ..

The checked-in .env.example credentials are for local development only. Never use them in a public or production environment. Set a strong password and a private MEROKRISHI_DATABASE_URL in deployment secrets.

## Configuration

The backend reads MEROKRISHI_DATABASE_URL. If it is not set, it uses the local Docker Compose development URL. The URL must use the postgresql+psycopg SQLAlchemy dialect for PostgreSQL.

## Initial tables

| Table | Purpose |
|---|---|
| users | Farmer and administrator identities; password hashes only |
| model_versions | Model artifact, dataset checksum, metrics and lifecycle status |
| crop_recommendations | Seven input values, ranked output, owner and model reference |
| price_records | Normalized dated market observations with source provenance |
| forecast_runs | Metadata for one model forecast execution |
| forecast_points | Dated price predictions belonging to a forecast run |
| audit_logs | Administrative activity metadata; no secrets or tokens |

The first migration is 0001_initial_schema. Migrations are the source of truth for database schema changes; do not use Base.metadata.create_all() in production startup code.

## Data integrity decisions

- Emails are unique.
- User roles are restricted to farmer and admin.
- Model types and lifecycle states are constrained.
- Price observations are unique by commodity, grade, market and date.
- Price values cannot be negative, and maximum price cannot be below minimum price.
- Forecast horizons are limited to one through seven days.
- Forecast points are unique by forecast run and date.
- User/model deletion does not erase historical recommendation/forecast records; nullable references preserve the record.
- Deleting a forecast run cascades to its forecast points.

## Verification

Database unit tests use isolated in-memory SQLite for fast schema/constraint checks, and a migration test applies the Alembic revision to a temporary SQLite database. CI also starts a real PostgreSQL 16 service, applies the migration to PostgreSQL and runs a connection/schema integration test. A managed production environment still requires its own credential, backup, access-control and recovery checks.

## Next database work

The authentication layer uses the existing users table and does not require a schema change. Subsequent steps add API schemas/services, persist crop/price workflows and introduce controlled CSV imports. New schema changes must be added as new Alembic revisions.
