import contextlib
import csv
import io
import json
from datetime import date
from types import SimpleNamespace
from urllib.error import HTTPError

import pandas as pd
import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.models import ForecastPoint, ForecastRun, PriceRecord
from app.services import market_sync
from app.services.market_sync import (
    days_to_sync,
    forecast_rows,
    new_bulletins,
    parse_bulletin,
    save_forecasts,
)
from app.services.price_ingestion import PriceImportError, import_price_csv
from scripts import update_kalimati_daily as job

BULLETIN = """
<h4>संकलित दैनिक थोक मूल्य बारे जानकारी - वि.सं. मङ्सिर २१, २०८३</h4>
<table>
<tr><td>सिताके च्याउ</td><td>के.जी.</td><td>रू ८००.००</td><td>रू १,०००.००</td><td>रू ९००.००</td></tr>
<tr><td>शरीफा</td><td>के‍.जी</td><td>रू २००.००</td><td>रू ३००.००</td><td>रू २५०.००</td></tr>
<tr><td>केरा</td><td>दर्जन</td><td>रू १००.००</td><td>रू १५०.००</td><td>रू १२५.००</td></tr>
</table>
"""


def parsed(html, day=date(2026, 12, 7)):
    return list(csv.DictReader(io.StringIO(parse_bulletin(html, day)[2].decode())))


def test_parse_dated_wholesale_table():
    rows = parsed(BULLETIN)
    assert [row["commodity"] for row in rows] == ["सिताके च्याउ", "शरीफा"]
    assert rows[0]["date"] == "2026-12-07"
    assert rows[0]["maximum_npr"] == "1000.00"
    assert rows[0]["average_npr"] == "900.00"


def test_tracked_produce_uses_history_names():
    html = BULLETIN.replace("सिताके च्याउ", "गोलभेडा ठूलो(नेपाली)")
    rows = parsed(html)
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
        parsed(html)


# Dates as the market prints them. Its Jestha 2084 has 32 days and nepali_datetime's has 31.
@pytest.mark.parametrize("printed, day", [
    ("फाल्गुण १७, २०८२", date(2026, 3, 1)), ("जेठ ३२, २०८४", date(2027, 6, 15)), ("असार ०१, २०८४", date(2027, 6, 16))])
def test_prices_are_stored_under_the_day_asked_for(printed, day):
    html = BULLETIN.replace("मङ्सिर २१, २०८३", printed)
    assert {row["date"] for row in parsed(html, day)} == {day.isoformat()}
    with pytest.raises(ValueError):
        parsed(html, date(day.year, day.month, day.day + 3))


def test_mistyped_and_repeated_rows_do_not_spoil_a_bulletin():
    extra = "".join(f"<tr><td>{name}</td><td>के.जी.</td><td>{low}</td><td>{high}</td><td>{average}</td></tr>"
                    for name, low, high, average in [("शरीफा", "रू २१०", "रू ३१०", "रू २६०"), ("अनार", "रू ९", "रू ५", "रू ७"),
                                                     ("अदुवा", "", "", ""), ("", "रू १", "रू १", "रू १")])
    rows = parsed(BULLETIN.replace("</table>", extra + "</table>"))
    assert [(row["commodity"], row["average_npr"]) for row in rows] == [("सिताके च्याउ", "900.00"), ("शरीफा", "260")]


@pytest.mark.parametrize("pages, stored", [
    ({6: "२०", 7: "२१"}, ["2026-12-06", "2026-12-07"]),
    ({6: "२१", 7: "२१"}, ["2026-12-07"]),  # the site ignored the date and showed today's bulletin
    ({6: "२०", 7: "२०"}, ["2026-12-06"]),  # closed today, so the site repeated yesterday's bulletin
    ({6: "२०"}, ["2026-12-06"]),  # the site went down after the first page
])
def test_a_repeated_bulletin_is_stored_once_under_its_own_day(monkeypatch, pages, stored):
    def fetch(day):
        if day.day not in pages:
            raise ConnectionError
        return BULLETIN.replace("२१, २०८३", pages[day.day] + ", २०८३")

    monkeypatch.setattr(market_sync, "market_today", lambda: date(2026, 12, 7))
    monkeypatch.setattr(market_sync, "fetch_bulletin", fetch)
    found = [next(csv.DictReader(io.StringIO(content.decode())))["date"] for content in new_bulletins(date(2026, 12, 6))]
    assert sorted(found) == stored


def test_daily_job_keeps_six_months_for_the_site_and_loses_nothing(monkeypatch, tmp_path):
    line = "commodity,date,unit,minimum_npr,maximum_npr,average_npr\n{}"
    (tmp_path / "kalimati_daily.csv").write_text(line.format("Carrot,2026-08-31,kg,1,3,2\nCarrot,2026-09-01,kg,1,3,2\n"))
    trained = []

    def build(archive, prices):
        trained.append(list(archive["date"]))
        return {"data_through": max(prices["date"]), "items": {}}

    monkeypatch.setattr(job, "LIVE_DIR", tmp_path)
    monkeypatch.setattr(job, "market_today", lambda: date(2027, 3, 15))
    monkeypatch.setattr(job, "new_bulletins", lambda *_: [line.format("Carrot,2027-03-15,kg,1,3,2\n").encode()])
    monkeypatch.setattr(job, "load_archive", lambda _: pd.DataFrame({"date": ["2021-05-13"]}))
    monkeypatch.setattr(job, "predict_all", lambda *_: pd.DataFrame())
    monkeypatch.setattr(job, "build", build)
    job.main()
    job.main()  # nothing new, so nothing is trained or moved again
    assert [row["date"] for row in job.read(tmp_path / "kalimati_daily.csv")] == ["2026-09-01", "2027-03-15"]
    assert [row["date"] for row in job.read(tmp_path / "kalimati_older.csv")] == ["2026-08-31"]
    assert trained == [["2021-05-13", "2026-08-31"]]
    assert json.loads((tmp_path / "kalimati_outlook.json").read_text())["data_through"] == "2027-03-15"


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
    replies = [None, None, (b"new", "etag-1"), None]
    clock = [0]
    (tmp_path / "prices.csv").write_bytes(b"bundled")
    monkeypatch.setattr(market_sync, "LIVE_FILES", {"prices.csv": loaded.append})
    monkeypatch.setattr(market_sync, "LIVE_DIR", tmp_path)
    monkeypatch.setattr(market_sync, "_loaded", {})
    monkeypatch.setattr(market_sync, "_refreshed_at", None)
    monkeypatch.setattr(market_sync, "_download", lambda name: replies.pop(0))
    monkeypatch.setattr(market_sync, "monotonic", lambda: clock[0])
    market_sync.load_committed()  # GitHub unreachable at start
    market_sync.refresh_if_due()  # still unreachable
    clock[0] = 31  # soon tried again, because the bundled copy is old
    market_sync.refresh_if_due()
    clock[0] = 600  # not due yet, no download
    market_sync.refresh_if_due()
    assert (loaded, len(replies)) == ([b"bundled", b"new"], 1)
    clock[0] = 632  # due, and unchanged
    market_sync.refresh_if_due()
    assert (loaded, replies) == ([b"bundled", b"new"], [])


def test_files_come_from_the_second_github_address_when_the_first_refuses(monkeypatch):
    asked = []

    class Opener:
        def open(self, request, timeout):
            asked.append(request.host)
            if request.host != "api.github.com":
                raise HTTPError(request.full_url, 429, "Too Many Requests", {}, None)
            return contextlib.nullcontext(SimpleNamespace(read=lambda: b"prices", headers={"ETag": "etag-2"}))

    monkeypatch.setattr(market_sync, "build_opener", Opener)
    monkeypatch.setattr(market_sync, "_loaded", {})
    assert market_sync._download("prices.csv") == (b"prices", "etag-2")
    assert asked == ["raw.githubusercontent.com", "api.github.com"]
