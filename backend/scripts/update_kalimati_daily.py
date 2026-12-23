"""Scheduled job: add new Kalimati bulletins to data/live and predict from them when they changed."""
import csv
import io
import json
import logging
from datetime import UTC, date, datetime, timedelta

import pandas as pd

from app.ml.daily_ml import predict_all
from app.ml.outlook import build, load_archive
from app.services.market_calendar import market_today
from app.services.market_sync import (
    BACKFILL_DAYS,
    FORECAST_FIELDS,
    LIVE_DIR,
    PRICE_FIELDS,
    forecast_rows,
    new_bulletins,
)

FIRST_RUN_DAYS = 120  # enough market days to train and score the next-day models
KEEP_FORECAST_DAYS = 30
KEEP_PRICE_DAYS = 180
ARCHIVE_DIR = LIVE_DIR.parent / "raw/kalimati_source_parts"


def read(path):
    return list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() else []


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def frame(path) -> pd.DataFrame:
    return pd.read_csv(path).rename(columns=lambda name: name.removesuffix("_npr"))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    prices_path, forecasts_path = LIVE_DIR / "kalimati_daily.csv", LIVE_DIR / "kalimati_forecasts.csv"
    outlook_path, older_path = LIVE_DIR / "kalimati_outlook.json", LIVE_DIR / "kalimati_older.csv"
    rows = {(row["commodity"], row["date"]): row for row in read(prices_path)}
    before = dict(rows)
    last = max((date.fromisoformat(day) for _, day in rows), default=None)
    today = market_today()
    for content in new_bulletins(last, BACKFILL_DAYS if last else FIRST_RUN_DAYS):
        for row in csv.DictReader(io.StringIO(content.decode())):
            rows[(row["commodity"], row["date"])] = row
    newest = max(day for _, day in rows)
    print(f"{len(rows)} price rows through {newest}")
    outlook = json.loads(outlook_path.read_text("utf-8")) if outlook_path.exists() else {}
    if rows == before and outlook.get("data_through") == newest:
        return  # nothing new, so nothing to commit
    # The site loads the whole daily file on every start, so that file holds about six months, cut at a month start.
    # Earlier rows move to a file the site does not load, and the seven-day models learn from them.
    start = (today - timedelta(days=KEEP_PRICE_DAYS)).replace(day=1).isoformat()
    ordered = sorted(rows.values(), key=lambda row: (row["date"], row["commodity"]))
    write(prices_path, PRICE_FIELDS, [row for row in ordered if row["date"] >= start])
    archive = load_archive(ARCHIVE_DIR)
    if older := read(older_path) + [row for row in ordered if row["date"] < start]:
        write(older_path, PRICE_FIELDS, older)
        archive = pd.concat([archive, frame(older_path)])

    prices = frame(prices_path)
    table = predict_all(prices.rename(columns={"average": "price"})[["commodity", "date", "price"]],
                        date.fromisoformat(newest) + timedelta(days=1))
    table.round(2).to_csv(LIVE_DIR / "kalimati_predictions.csv", index=False, lineterminator="\n")

    issued_at = datetime.now(UTC).isoformat(timespec="seconds")
    outlook = {"issued_at": issued_at, **build(archive, prices)}
    outlook_path.write_text(json.dumps(outlook, ensure_ascii=False, indent=0) + "\n", "utf-8", newline="\n")
    oldest = (today - timedelta(days=KEEP_FORECAST_DAYS)).isoformat()
    issued = [row for row in read(forecasts_path) if row["forecast_date"] >= oldest and row["data_through"] != newest]
    write(forecasts_path, FORECAST_FIELDS, issued + forecast_rows(outlook, issued_at))
    print(f"Outlook issued for {len(outlook['items'])} produce from prices through {newest}")


if __name__ == "__main__":
    main()
