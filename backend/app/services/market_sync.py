"""Collect the dated per-kilogram wholesale bulletin from Kalimati."""
import asyncio
import csv
import io
import logging
import re
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener

import nepali_datetime
import pandas as pd
from bs4 import BeautifulSoup
from sqlalchemy import func, select

from app.db.models import ForecastPoint, ForecastRun, ModelVersion, PriceRecord
from app.db.session import SessionLocal
from app.ml.daily_ml import PREDICTIONS, accuracy, predict_all
from app.ml.price_model import MIN_HISTORY
from app.services.market_calendar import market_today
from app.services.price_ingestion import import_price_csv

URL = "https://kalimatimarket.gov.np/price"
SOURCE = "Kalimati Market Committee"
BACKFILL_DAYS = 30
# Committed by the daily job; data/live sits beside backend/ in the repository and beside app/ in Docker.
LIVE_DIR = next((p / "data/live" for p in Path(__file__).resolve().parents if (p / "data/live").is_dir()), None)
PRICE_FIELDS = ["commodity", "date", "unit", "minimum_npr", "maximum_npr", "average_npr"]
FORECAST_FIELDS = ["issued_at", "commodity", "data_through", "forecast_date", "predicted_npr"]
DAILY_MODEL = "price-baseline-daily-issue"
MONTH_NAMES = (
    ("बैशाख", "वैशाख"), ("जेठ", "ज्येष्ठ"), ("असार", "आषाढ"),
    ("साउन", "श्रावण"), ("भदौ", "भाद्र"), ("असोज", "आश्विन"),
    ("कात्तिक", "कार्तिक"), ("मङ्सिर", "मंसिर"), ("पुस", "पौष"),
    ("माघ",), ("फागुन", "फाल्गुन"), ("चैत", "चैत्र"),
)
MONTHS = {name: month for month, names in enumerate(MONTH_NAMES, 1) for name in names}
DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
# Bulletin names of the bundled 2013-2021 series, so live rows extend that history.
HISTORY_NAMES = {
    "गोलभेडा ठूलो(नेपाली)": "Tomato Big(Nepali)",
    "प्याज सुकेको (भारतीय)": "Onion Dry (Indian)",
    "गाजर(लोकल)": "Carrot(Local)",
    "बन्दा(लोकल)": "Cabbage(Local)",
}


def parse_bulletin(html: str) -> bytes:
    page = BeautifulSoup(html, "html.parser")
    for heading in page.select("h2,h3,h4,h5"):
        label = heading.get_text(" ", strip=True).translate(DIGITS)
        match = re.search(r"वि\.?\s*सं\.?\s*(\S+)\s+(\d{1,2}),?\s+(\d{4})", label)
        if "थोक" in label and match:
            break
    else:
        raise ValueError("Missing dated wholesale bulletin")
    month, day, year = match.groups()
    published = nepali_datetime.date(int(year), MONTHS[month], int(day)).to_datetime_date()
    table = heading.find_next("table")
    if table is None:
        raise ValueError("Missing wholesale price table")
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["commodity", "date", "unit", "minimum_npr", "maximum_npr", "average_npr"])
    imported = 0
    for row in table.select("tr"):
        cells = [cell.get_text(" ", strip=True).translate(DIGITS) for cell in row.select("td")]
        if len(cells) != 5 or re.sub(r"[.\s\u200c\u200d]", "", cells[1]) != "केजी":
            continue
        prices = [re.sub(r"^र[ूु]\.?\s*", "", value).replace(",", "") for value in cells[2:]]
        writer.writerow([HISTORY_NAMES.get(cells[0], cells[0]), published, "kg", *prices])
        imported += 1
    if not imported:
        raise ValueError("No per-kilogram observations in bulletin")
    return buffer.getvalue().encode()


def days_to_sync(last: date | None, today: date, back: int = BACKFILL_DAYS) -> list[date]:
    """Refetch the last stored day for corrections, then every day after it, at most `back` days back."""
    start = max(last or date.min, today - timedelta(days=back))
    return [start + timedelta(days=n) for n in range((today - start).days + 1)]


def _read(opener, request) -> str:
    with opener.open(request, timeout=15) as response:
        document = response.read(2_000_001)
    if len(document) > 2_000_000:
        raise ValueError("Bulletin is unexpectedly large")
    return document.decode("utf-8")


def fetch_bulletin(day: date) -> str:
    """The page shows today's table; earlier days come from its date form, which needs the session token."""
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    headers = {"User-Agent": "MeroKrishi daily market reader"}
    page = _read(opener, Request(URL, headers=headers))
    token = re.search(r'name="_token" value="([^"]+)"', page)
    if token is None:
        raise ValueError("Bulletin form token is missing")
    body = urlencode({"_token": token.group(1), "datePricing": day.isoformat()}).encode()
    return _read(opener, Request(URL, data=body, headers=headers))


def sync_once():
    with SessionLocal() as db:
        last = db.scalar(select(func.max(PriceRecord.observed_on)).where(PriceRecord.source_name == SOURCE))
    imported = 0
    for day in days_to_sync(last, market_today()):
        try:
            content = parse_bulletin(fetch_bulletin(day))
        except ValueError:
            continue  # no market that day, or today's bulletin is not published yet
        with SessionLocal() as db:
            result = import_price_csv(db, content, source_name=SOURCE, source_url=URL, revise_same_source=True)
        imported += result.rows_inserted + result.rows_revised
    with SessionLocal() as db:
        issue_forecasts(db)
    return imported


def forecast_rows(series, issued_at: str, done: set, today: date) -> list[dict]:
    """Seven-day persistence forecasts, the selected serving model, for each current series not yet issued."""
    rows = []
    for commodity, points in series.items():
        through, price = max(points)
        if len(points) < MIN_HISTORY or through < today - timedelta(days=1) or (commodity, through) in done:
            continue
        rows += [{"issued_at": issued_at, "commodity": commodity, "data_through": through.isoformat(),
                  "forecast_date": (through + timedelta(days=n)).isoformat(), "predicted_npr": str(price)}
                 for n in range(1, 8)]
    return rows


def save_forecasts(db, rows) -> None:
    model = db.scalar(select(ModelVersion).where(
        ModelVersion.model_type == "price", ModelVersion.version == DAILY_MODEL))
    if model is None:
        model = ModelVersion(model_type="price", version=DAILY_MODEL, status="active",
                             artifact_path="builtin:previous-observation-baseline",
                             metrics={"grade": "", "selected_model": "previous_observation_baseline",
                                      "forecast_method": "issued daily for every Kalimati produce"})
        db.add(model)
        db.flush()
    done = set(db.execute(select(ForecastRun.commodity, ForecastRun.data_through_date)
                          .where(ForecastRun.model_version_id == model.id)).all())
    runs = defaultdict(list)
    for row in rows:
        runs[(row["commodity"], date.fromisoformat(row["data_through"]), row["issued_at"])].append(row)
    for (commodity, through, issued_at), points in runs.items():
        if (commodity, through) in done:
            continue
        done.add((commodity, through))
        run = ForecastRun(commodity=commodity, market="Kalimati", model_version_id=model.id,
                          data_through_date=through, horizon_days=len(points),
                          forecast_generated_at=datetime.fromisoformat(issued_at))
        db.add(run)
        db.flush()
        db.add_all(ForecastPoint(forecast_run_id=run.id, forecast_date=date.fromisoformat(p["forecast_date"]),
                                 predicted_price=Decimal(p["predicted_npr"])) for p in points)
    db.commit()


def issue_forecasts(db) -> None:
    today = market_today()
    series = defaultdict(list)
    for commodity, observed_on, price in db.execute(
        select(PriceRecord.commodity, PriceRecord.observed_on, PriceRecord.average_price).where(
            PriceRecord.market == "Kalimati", PriceRecord.grade == "",
            PriceRecord.observed_on >= today - timedelta(days=180))
    ):
        series[commodity].append((observed_on, price))
    save_forecasts(db, forecast_rows(series, datetime.now(UTC).isoformat(timespec="seconds"), set(), today))


def load_committed() -> None:
    """Import the prices and forecasts the daily job committed, so a fresh start is already current."""
    if LIVE_DIR is None:
        return
    prices, forecasts = LIVE_DIR / "kalimati_daily.csv", LIVE_DIR / "kalimati_forecasts.csv"
    with SessionLocal() as db:
        if prices.exists():
            import_price_csv(db, prices.read_bytes(), source_name=SOURCE, source_url=URL, revise_same_source=True)
        if forecasts.exists():
            save_forecasts(db, csv.DictReader(io.StringIO(forecasts.read_text("utf-8"))))


def refresh_predictions() -> None:
    with SessionLocal() as db:
        rows = db.execute(select(PriceRecord.commodity, PriceRecord.observed_on, PriceRecord.average_price).where(
            PriceRecord.market == "Kalimati", PriceRecord.grade == "",
            PriceRecord.observed_on >= market_today() - timedelta(days=180))).all()
    prices = pd.DataFrame(rows, columns=["commodity", "date", "price"])
    if prices.empty:
        return
    latest = prices["date"].max()
    table = predict_all(prices, latest + timedelta(days=1))
    PREDICTIONS["current"] = {"table": table, "data_through": latest, "next_day": latest + timedelta(days=1),
                              "accuracy": accuracy(table)}


async def sync_loop():
    log = logging.getLogger(__name__)
    try:
        await asyncio.to_thread(load_committed)
    except Exception:
        log.exception("Committed Kalimati data could not be loaded")
    while True:
        imported = 0
        try:
            imported = await asyncio.to_thread(sync_once)
        except Exception:
            log.exception("Kalimati price update failed")
        if imported or "current" not in PREDICTIONS:
            try:
                await asyncio.to_thread(refresh_predictions)
            except Exception:
                log.exception("Price predictions could not be computed")
        await asyncio.sleep(1800)
