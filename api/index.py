"""Vercel entry: run the FastAPI backend as one serverless function."""
import os
import sys
from pathlib import Path

from starlette.concurrency import run_in_threadpool

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
# A PostgreSQL database connected to the Vercel project arrives as DATABASE_URL, without this app's driver name.
database = os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL")
if database:
    os.environ.setdefault("MEROKRISHI_DATABASE_URL", "postgresql+psycopg://" + database.split("://", 1)[1])
# shortcut: without one, /tmp SQLite resets on every cold start; docs/DEPLOYMENT.md says how to keep accounts
os.environ.setdefault("MEROKRISHI_DATABASE_URL", "sqlite:////tmp/merokrishi.db")
os.environ.setdefault("MEROKRISHI_MARKET_SYNC", "0")  # no background loops on serverless; see keep_prices_current
os.environ.setdefault("MEROKRISHI_CROP_ARTIFACT_DIR", "/tmp/artifacts")
os.environ.setdefault("MEROKRISHI_CROP_MODEL_PATH", "/tmp/artifacts/crop_recommendation.joblib")

if not Path(os.environ["MEROKRISHI_CROP_MODEL_PATH"]).exists():
    Path(os.environ["MEROKRISHI_CROP_ARTIFACT_DIR"]).mkdir(parents=True, exist_ok=True)
    from scripts.train_crop_model import main as train_crop_model
    train_crop_model()

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402

config = Config()
config.set_main_option("script_location", str(ROOT / "backend/migrations"))
command.upgrade(config, "head")

from app.main import app  # noqa: E402
from app.services.market_sync import refresh_if_due  # noqa: E402


@app.middleware("http")
async def keep_prices_current(request, call_next):
    if request.url.path.startswith("/api/v1/prices"):
        await run_in_threadpool(refresh_if_due)
    return await call_next(request)
