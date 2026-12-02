from __future__ import annotations

import pandas as pd

from scripts.prepare_kalimati_dataset import clean_prices


def make_row(
    sn: str,
    commodity: str,
    date: str,
    unit: str,
    low: str,
    high: str,
    average: str,
) -> dict[str, str]:
    return {
        "SN": sn,
        "Commodity": commodity,
        "Date": date,
        "Unit": unit,
        "Minimum": low,
        "Maximum": high,
        "Average": average,
        "source_file": "fixture.csv",
        "source_row": "2",
    }


def test_combines_same_commodity_and_date_using_median() -> None:
    frame = pd.DataFrame(
        [
            make_row("1", "Apple", "2020-01-01", "Kg", "10", "20", "15"),
            make_row("2", "Apple", "2020-01-01", " kg ", "12", "22", "17"),
        ]
    )

    result = clean_prices(frame)
    cleaned = result["cleaned"]

    assert len(cleaned) == 1
    assert cleaned.iloc[0]["minimum_npr"] == 11
    assert cleaned.iloc[0]["maximum_npr"] == 21
    assert cleaned.iloc[0]["average_npr"] == 16
    assert cleaned.iloc[0]["source_record_count"] == 2
    assert result["report"]["commodity_dates_with_multiple_reports"] == 1


def test_excludes_other_units_and_rejects_invalid_dates() -> None:
    frame = pd.DataFrame(
        [
            make_row("1", "Apple", "2020-01-01", "Dozen", "100", "120", "110"),
            make_row("2", "Apple", "not-a-date", "Kg", "10", "20", "15"),
        ]
    )

    result = clean_prices(frame)

    assert len(result["cleaned"]) == 0
    assert len(result["excluded"]) == 1
    assert len(result["rejected"]) == 1
    assert "invalid_date" in result["rejected"].iloc[0]["rejection_reason"]


def test_rejects_prices_that_do_not_follow_minimum_average_maximum_order() -> None:
    frame = pd.DataFrame(
        [make_row("1", "Apple", "2020-01-01", "Kg", "20", "10", "15")]
    )

    result = clean_prices(frame)

    assert len(result["cleaned"]) == 0
    assert "price_order_violation" in result["rejected"].iloc[0]["rejection_reason"]
