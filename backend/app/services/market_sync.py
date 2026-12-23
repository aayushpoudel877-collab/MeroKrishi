"""Collect the dated per-kilogram wholesale bulletin from Kalimati."""
import asyncio
import csv
import io
import json
import logging
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from http.cookiejar import CookieJar
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener

import nepali_datetime
import pandas as pd
from bs4 import BeautifulSoup
from sqlalchemy import func, select

from app.db.models import ForecastPoint, ForecastRun, ModelVersion, PriceRecord
from app.db.session import SessionLocal
from app.ml.daily_ml import PREDICTIONS, accuracy, predict_all
from app.services.market_calendar import market_today
from app.services.price_ingestion import import_price_csv

log = logging.getLogger(__name__)

URL = "https://kalimatimarket.gov.np/price"
SOURCE = "Kalimati Market Committee"
BACKFILL_DAYS = 30
# Committed by the daily job; data/live sits beside backend/ in the repository and beside app/ in Docker.
LIVE_DIR = next((p / "data/live" for p in Path(__file__).resolve().parents if (p / "data/live").is_dir()), None)
PRICE_FIELDS = ["commodity", "date", "unit", "minimum_npr", "maximum_npr", "average_npr"]
LIVE_URLS = (  # the same files behind two separate rate limits
    "https://raw.githubusercontent.com/aayushpoudel877-collab/MeroKrishi/main/data/live/",
    "https://api.github.com/repos/aayushpoudel877-collab/MeroKrishi/contents/data/live/",
)
FORECAST_FIELDS = ["issued_at", "commodity", "data_through", "forecast_date", "predicted_npr"]
DAILY_MODEL = "price-baseline-daily-issue"
MONTH_NAMES = (
    ("बैशाख", "वैशाख"), ("जेठ", "ज्येष्ठ"), ("असार", "आषाढ"),
    ("साउन", "श्रावण"), ("भदौ", "भाद्र"), ("असोज", "आश्विन"),
    ("कात्तिक", "कार्तिक"), ("मङ्सिर", "मंसिर"), ("पुस", "पौष"),
    ("माघ",), ("फागुन", "फाल्गुन", "फाल्गुण"), ("चैत", "चैत्र"),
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


def parse_bulletin(html: str, day: date) -> tuple[int, str, bytes]:
    """How many days the page's printed date is from `day`, that date, and the per-kilogram rows as CSV for `day`."""
    page = BeautifulSoup(html, "html.parser")
    for heading in page.select("h2,h3,h4,h5"):
        label = heading.get_text(" ", strip=True).translate(DIGITS)
        match = re.search(r"वि\.?\s*सं\.?\s*(\S+)\s+(\d{1,2}),?\s+(\d{4})", label)
        if "थोक" in label and match:
            break
    else:
        raise ValueError("Missing dated wholesale bulletin")
    month, number, year = match.groups()
    if month not in MONTHS:
        raise ValueError(f"Unknown month {month}")
    # From June 2027 the market's calendar and nepali_datetime differ by a day in some months, so the day asked for
    # is the date. Counting from the first of the month allows a 32nd that only the market has.
    printed = nepali_datetime.date(int(year), MONTHS[month], 1).to_datetime_date() + timedelta(days=int(number) - 1)
    days_off = abs((printed - day).days)
    if days_off > 1:
        raise ValueError(f"The page shows {printed}")
    table = heading.find_next("table")
    if table is None:
        raise ValueError("Missing wholesale price table")
    rows = {}
    for row in table.select("tr"):
        cells = [cell.get_text(" ", strip=True).translate(DIGITS) for cell in row.select("td")]
        if len(cells) != 5 or not cells[0] or re.sub(r"[.\s\u200c\u200d]", "", cells[1]) != "केजी":
            continue
        prices = [re.sub(r"^र[ूु]\.?\s*", "", value).replace(",", "") for value in cells[2:]]
        try:
            low, high, average = map(float, prices)
        except ValueError:
            continue
        if 0 < low <= average <= high < 1e6:  # the site rejects a whole price file over one mistyped row
            rows[HISTORY_NAMES.get(cells[0], cells[0])] = prices
    if not rows:
        raise ValueError("No per-kilogram observations in bulletin")
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(PRICE_FIELDS)
    writer.writerows([name, day, "kg", *prices] for name, prices in rows.items())
    return days_off, match.group(0), buffer.getvalue().encode()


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


def new_bulletins(last: date | None, back: int = BACKFILL_DAYS) -> list[bytes]:
    """Each market day's prices as CSV, from the last stored day to today."""
    found = []
    for day in days_to_sync(last, market_today(), back):
        try:
            found.append(parse_bulletin(fetch_bulletin(day), day))
        except ValueError as reason:  # closed that day, not published yet, or unreadable
            log.info("No prices for %s: %s", day, reason)
        except OSError as error:
            log.warning("The market site could not be reached: %s", error)
            break  # the next run continues from the last stored day
    # A date printed on two pages means the site repeated a bulletin. It belongs to the closer day, sorted last here.
    return list({printed: content for _, printed, content in sorted(found, reverse=True)}.values())


def sync_once():
    with SessionLocal() as db:
        last = db.scalar(select(func.max(PriceRecord.observed_on)).where(PriceRecord.source_name == SOURCE))
    imported = 0
    for content in new_bulletins(last):
        with SessionLocal() as db:
            result = import_price_csv(db, content, source_name=SOURCE, source_url=URL, revise_same_source=True)
        imported += result.rows_inserted + result.rows_revised
    return imported


def forecast_rows(outlook: dict, issued_at: str) -> list[dict]:
    """The outlook as rows of the committed record of issued forecasts."""
    return [{"issued_at": issued_at, "commodity": commodity, "data_through": outlook["data_through"],
             "forecast_date": point["date"], "predicted_npr": point["price"]}
            for commodity, item in outlook["items"].items() for point in item["days"]]


def save_forecasts(db, rows) -> None:
    model = db.scalar(select(ModelVersion).where(
        ModelVersion.model_type == "price", ModelVersion.version == DAILY_MODEL))
    if model is None:
        model = ModelVersion(model_type="price", version=DAILY_MODEL, status="active",
                             artifact_path="builtin:seven-day-outlook",
                             metrics={"grade": "", "selected_model": "gradient boosting outlook",
                                      "forecast_method": "last price repeated until 2026-12-21, seven-day outlook since"})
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


def _load_prices(content: bytes) -> None:
    with SessionLocal() as db:
        import_price_csv(db, content, source_name=SOURCE, source_url=URL, revise_same_source=True)


def _load_forecasts(content: bytes) -> None:
    with SessionLocal() as db:
        save_forecasts(db, csv.DictReader(io.StringIO(content.decode())))


def _load_predictions(content: bytes) -> None:
    show_predictions(pd.read_csv(io.BytesIO(content), parse_dates=["date"]))


def _load_outlook(content: bytes) -> None:
    PREDICTIONS["outlook"] = json.loads(content)


LIVE_FILES = {
    "kalimati_daily.csv": _load_prices,
    "kalimati_forecasts.csv": _load_forecasts,
    "kalimati_predictions.csv": _load_predictions,
    "kalimati_outlook.json": _load_outlook,
}
_loaded: dict[str, str | None] = {}  # file name -> ETag of the version in use, None for the bundled copy


def _download(name: str) -> tuple[bytes, str | None] | None:
    """The file as last committed to GitHub, or None when it is unchanged or cannot be reached."""
    headers = {"User-Agent": "MeroKrishi daily market reader", "Accept": "application/vnd.github.raw"}
    if _loaded.get(name):
        headers["If-None-Match"] = _loaded[name]
    for url in LIVE_URLS:
        try:
            with build_opener().open(Request(url + name, headers=headers), timeout=10) as response:
                return response.read(), response.headers["ETag"]
        except OSError as error:  # includes HTTP errors; 304 means unchanged
            if getattr(error, "code", None) == 304:
                return None
            log.warning("Could not fetch %s: %s", url + name, error)
    return None


def load_committed() -> None:
    """Load what the daily job last committed: from GitHub, or from the bundled copy when that fails."""
    for name, load in LIVE_FILES.items():
        try:
            found = _download(name)
            if found is None and name not in _loaded and LIVE_DIR and (LIVE_DIR / name).exists():
                found = (LIVE_DIR / name).read_bytes(), None
            if found:
                load(found[0])
                _loaded[name] = found[1]
        except Exception:
            log.exception("%s could not be loaded", name)


_refresh_lock = Lock()
_refreshed_at: float | None = None


def refresh_if_due(every: int = 600) -> None:
    """For hosts without a background loop: reload on request, at most once per `every` seconds."""
    global _refreshed_at
    with _refresh_lock:
        if not all(_loaded.get(name) for name in LIVE_FILES):
            every = 30  # a bundled copy is in use, and it is as old as the last deploy
        if _refreshed_at is None or monotonic() - _refreshed_at > every:
            load_committed()
            _refreshed_at = monotonic()


def show_predictions(table: pd.DataFrame) -> None:
    next_day = table.loc[table["actual"].isna(), "date"].max().date()
    PREDICTIONS["current"] = {"table": table, "data_through": next_day - timedelta(days=1), "next_day": next_day,
                              "accuracy": accuracy(table)}


def refresh_predictions() -> None:
    """Predict here only when this server holds a newer market day than the committed predictions."""
    with SessionLocal() as db:
        rows = db.execute(select(PriceRecord.commodity, PriceRecord.observed_on, PriceRecord.average_price).where(
            PriceRecord.market == "Kalimati", PriceRecord.grade == "",
            PriceRecord.observed_on >= market_today() - timedelta(days=180))).all()
    prices = pd.DataFrame(rows, columns=["commodity", "date", "price"])
    if prices.empty:
        return
    latest = prices["date"].max()
    if "current" in PREDICTIONS and PREDICTIONS["current"]["data_through"] >= latest:
        return
    show_predictions(predict_all(prices, latest + timedelta(days=1)))


async def sync_loop():
    while True:
        for step in (load_committed, sync_once, refresh_predictions):
            try:
                await asyncio.to_thread(step)
            except Exception:
                log.exception("Kalimati update step failed: %s", step.__name__)
        await asyncio.sleep(1800)
