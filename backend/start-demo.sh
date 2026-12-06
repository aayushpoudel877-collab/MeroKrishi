#!/bin/sh
set -eu
MEROKRISHI_DATABASE_URL=$(python -c 'import os; from sqlalchemy import URL; print(URL.create("postgresql+psycopg", username="merokrishi", password=os.environ["POSTGRES_PASSWORD"], host="postgres", database="merokrishi").render_as_string(hide_password=False))')
export MEROKRISHI_DATABASE_URL
python -c 'from app.core.security import get_jwt_secret; get_jwt_secret()'
alembic upgrade head
python -m scripts.seed_demo_prices
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
