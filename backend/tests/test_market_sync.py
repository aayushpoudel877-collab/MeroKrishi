import csv
import io
from datetime import date

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.models import ForecastPoint, ForecastRun, PriceRecord
from app.services import market_sync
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


def test_issued_forecasts_are_stored_once():
    outlook = {"data_through": "2026-12-14", "items": {"Carrot(Local)": {"days": [
        {"date": f"2026-12-{day}", "price": 90.5, "low": 80, "high": 100} for day in range(15, 22)]}}}
    rows = forecast_rows(outlook, "2026-12-15T06:15:00+00:00")
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        save_forecasts(db, rows)
        save_forecasts(db, rows)
        assert db.scalar(select(func.count(ForecastRun.id))) == 1
        assert db.scalar(select(func.count(ForecastPoint.id))) == 7


def test_live_files_come_from_github_then_fall_back_to_the_bundled_copy(monkeypatch, tmp_path):
    loaded = []
    replies = [None, (b"new", "etag-1"), None]
    (tmp_path / "prices.csv").write_bytes(b"bundled")
    monkeypatch.setattr(market_sync, "LIVE_FILES", {"prices.csv": loaded.append})
    monkeypatch.setattr(market_sync, "LIVE_DIR", tmp_path)
    monkeypatch.setattr(market_sync, "_loaded", {})
    monkeypatch.setattr(market_sync, "_refreshed_at", None)
    monkeypatch.setattr(market_sync, "_download", lambda name: replies.pop(0))
    market_sync.load_committed()  # GitHub unreachable at start
    market_sync.refresh_if_due()  # GitHub answers
    market_sync.refresh_if_due()  # not due yet, no download
    assert len(replies) == 1
    market_sync.load_committed()  # unchanged
    assert loaded == [b"bundled", b"new"]
