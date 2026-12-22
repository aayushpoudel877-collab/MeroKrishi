"""Scheduled job: add new Kalimati bulletins to data/live and predict from them when they changed."""
import csv
import io
import json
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
    days_to_sync,
    fetch_bulletin,
    forecast_rows,
    parse_bulletin,
)

FIRST_RUN_DAYS = 120  # enough market days to train and score the next-day models
KEEP_FORECAST_DAYS = 30
ARCHIVE_DIR = LIVE_DIR.parent / "raw/kalimati_source_parts"


def read(path):
    return list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() else []


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    prices_path, forecasts_path = LIVE_DIR / "kalimati_daily.csv", LIVE_DIR / "kalimati_forecasts.csv"
    outlook_path = LIVE_DIR / "kalimati_outlook.json"
    rows = {(row["commodity"], row["date"]): row for row in read(prices_path)}
    before = dict(rows)
    last = max((date.fromisoformat(day) for _, day in rows), default=None)
    today = market_today()
    bulletins = 0
    for day in days_to_sync(last, today, BACKFILL_DAYS if last else FIRST_RUN_DAYS):
        try:
            content = parse_bulletin(fetch_bulletin(day))
        except ValueError:
            continue  # no market that day, or today's bulletin is not out yet
        bulletins += 1
        for row in csv.DictReader(io.StringIO(content.decode())):
            rows[(row["commodity"], row["date"])] = row
    print(f"{bulletins} bulletins read, {len(rows)} price rows")
    newest = max(day for _, day in rows)
    outlook = json.loads(outlook_path.read_text("utf-8")) if outlook_path.exists() else {}
    if rows == before and outlook.get("data_through") == newest:
        return  # nothing new, so nothing to commit
    write(prices_path, PRICE_FIELDS, sorted(rows.values(), key=lambda row: (row["date"], row["commodity"])))

    prices = pd.read_csv(prices_path, parse_dates=["date"]).rename(columns=lambda name: name.removesuffix("_npr"))
    table = predict_all(prices.rename(columns={"average": "price"})[["commodity", "date", "price"]],
                        date.fromisoformat(newest) + timedelta(days=1))
    table.round(2).to_csv(LIVE_DIR / "kalimati_predictions.csv", index=False, lineterminator="\n")

    issued_at = datetime.now(UTC).isoformat(timespec="seconds")
    outlook = {"issued_at": issued_at, **build(load_archive(ARCHIVE_DIR), prices)}
    outlook_path.write_text(json.dumps(outlook, ensure_ascii=False, indent=0) + "\n", "utf-8", newline="\n")
    oldest = (today - timedelta(days=KEEP_FORECAST_DAYS)).isoformat()
    issued = [row for row in read(forecasts_path) if row["forecast_date"] >= oldest and row["data_through"] != newest]
    write(forecasts_path, FORECAST_FIELDS, issued + forecast_rows(outlook, issued_at))
    print(f"Outlook issued for {len(outlook['items'])} produce from prices through {newest}")


if __name__ == "__main__":
    main()
