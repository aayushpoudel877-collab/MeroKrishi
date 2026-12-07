import csv
import io

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.models import PriceRecord
from app.services.market_sync import parse_bulletin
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
