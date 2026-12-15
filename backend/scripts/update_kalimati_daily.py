"""Daily job (12:00 Nepal time): add new Kalimati bulletins and issued forecasts to data/live."""
import csv
import io
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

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

FIRST_RUN_DAYS = 120  # enough market days for the 30-observation baseline on every produce
KEEP_FORECAST_DAYS = 120


def read(path):
    return list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() else []


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    prices_path, forecasts_path = LIVE_DIR / "kalimati_daily.csv", LIVE_DIR / "kalimati_forecasts.csv"
    rows = {(row["commodity"], row["date"]): row for row in read(prices_path)}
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
    write(prices_path, PRICE_FIELDS, sorted(rows.values(), key=lambda row: (row["date"], row["commodity"])))

    series = defaultdict(list)
    for row in rows.values():
        series[row["commodity"]].append((date.fromisoformat(row["date"]), Decimal(row["average_npr"])))
    oldest = (today - timedelta(days=KEEP_FORECAST_DAYS)).isoformat()
    issued = [row for row in read(forecasts_path) if row["forecast_date"] >= oldest]
    done = {(row["commodity"], date.fromisoformat(row["data_through"])) for row in issued}
    new = forecast_rows(series, datetime.now(UTC).isoformat(timespec="seconds"), done, today)
    write(forecasts_path, FORECAST_FIELDS, issued + new)
    print(f"{bulletins} bulletins read, {len(rows)} price rows, {len(new)} forecast points issued")


if __name__ == "__main__":
    main()
