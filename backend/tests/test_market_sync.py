import csv
import io

import pytest

from app.services.market_sync import parse_bulletin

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


@pytest.mark.parametrize("html", ["<h4>No dated bulletin</h4>", BULLETIN.split("<table>")[0],
                                  BULLETIN.replace("के.जी.", "दर्जन").replace("के‍.जी", "दर्जन")])
def test_missing_dated_kg_table_is_rejected(html):
    with pytest.raises(ValueError):
        parse_bulletin(html)
