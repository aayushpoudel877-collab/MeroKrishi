import csv
import io
from datetime import date, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.models import ForecastPoint, ForecastRun, PriceRecord
from app.services.market_sync import (
    days_to_sync,
    forecast_rows,
    parse_bulletin,
    save_forecasts,
)
from app.services.price_ingestion import PriceImportError, import_price_csv

BULLETIN = """
<h4>संकलित दैनिक थोक मूल्य बारे जानकारी - वि.सं. मङ्सिर २१, २०८३</h4>
<table>
<tr><td>सिताके च्याउ</td><td>के.जी.</td><td>रू ८००.००</td><td>रू १,०००.००</td><td>रू ९००.००</td></tr>
<tr><td>शरीफा</td><td>के‍.जी</td><td>रू २००.००</td><td>रू ३००.००</td><td>रू २५०.००</td></tr>
<tr><td>केरा</td><td>दर्जन</td><td>रू १००.००</td><td>रू १५०.००</td><td>रू १२५.००</td></tr>
</table>
"""


def test_parse_dated_wholesale_table():
    rows = list(csv.DictReader(io.StringIO(parse_bulletin(BULLETIN).decode())))
    assert [row["commodity"] for row in rows] == ["सिताके च्याउ", "शरीफा"]
    assert rows[0]["date"] == "2026-12-07"
    assert rows[0]["maximum_npr"] == "1000.00"
    assert rows[0]["average_npr"] == "900.00"


def test_tracked_produce_uses_history_names():
    html = BULLETIN.replace("सिताके च्याउ", "गोलभेडा ठूलो(नेपाली)")
    rows = list(csv.DictReader(io.StringIO(parse_bulletin(html).decode())))
    assert rows[0]["commodity"] == "Tomato Big(Nepali)"
    assert rows[1]["commodity"] == "शरीफा"


def test_same_source_correction_replaces_only_that_source():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    first = b"commodity,date,unit,minimum_npr,maximum_npr,average_npr\nCarrot(Local),2026-12-01,kg,90,100,95\n"
    corrected = first.replace(b"90,100,95", b"90,110,100")
    with Session(engine) as db:
        import_price_csv(db, first, source_name="Kalimati Market Committee")
        with pytest.raises(PriceImportError):
            import_price_csv(db, corrected, source_name="Kalimati Market Committee")
        with pytest.raises(PriceImportError):
            import_price_csv(db, corrected, source_name="Other upload", revise_same_source=True)
        result = import_price_csv(db, corrected, source_name="Kalimati Market Committee", revise_same_source=True)
        assert (result.rows_revised, result.rows_inserted) == (1, 0)
        assert db.scalar(select(PriceRecord.average_price)) == 100


@pytest.mark.parametrize("html", ["<h4>No dated bulletin</h4>", BULLETIN.split("<table>")[0],
                                  BULLETIN.replace("के.जी.", "दर्जन").replace("के‍.जी", "दर्जन")])
def test_missing_dated_kg_table_is_rejected(html):
    with pytest.raises(ValueError):
        parse_bulletin(html)


def test_sync_days_refetch_last_day_and_cap_backfill():
    today = date(2026, 12, 15)
    assert days_to_sync(date(2026, 12, 13), today) == [date(2026, 12, 13), date(2026, 12, 14), today]
    assert days_to_sync(today, today) == [today]
    assert len(days_to_sync(None, today)) == 31
    assert days_to_sync(date(2021, 5, 13), today)[0] == date(2026, 11, 15)


def test_daily_forecasts_cover_current_series_once():
    today = date(2026, 12, 15)
    long = [(today - timedelta(days=n), Decimal(n + 10)) for n in range(1, 31)]
    series = {"Carrot(Local)": long, "Short": long[:29], "Stale": [(d - timedelta(days=5), p) for d, p in long]}
    rows = forecast_rows(series, "2026-12-15T06:15:00+00:00", set(), today)
    assert {r["commodity"] for r in rows} == {"Carrot(Local)"}
    assert [r["forecast_date"] for r in rows] == [(today + timedelta(days=n)).isoformat() for n in range(7)]
    assert {r["predicted_npr"] for r in rows} == {"11"}  # last observed price carried forward
    assert forecast_rows(series, "later", {("Carrot(Local)", today - timedelta(days=1))}, today) == []

    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        save_forecasts(db, rows)
        save_forecasts(db, rows)
        assert db.scalar(select(func.count(ForecastRun.id))) == 1
        assert db.scalar(select(func.count(ForecastPoint.id))) == 7
