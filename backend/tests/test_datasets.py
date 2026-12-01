from pathlib import Path

import pandas as pd
import pytest

from app.ml.datasets import (
    load_crop_dataset,
    load_price_dataset,
    prepare_price_series,
    validate_crop_frame,
    validate_price_frame,
)

ROOT = Path(__file__).resolve().parents[2]


def test_included_crop_dataset_has_expected_schema_and_classes() -> None:
    data = load_crop_dataset(ROOT / "data/raw/crop_recommendation.csv")

    assert len(data) == 2200
    assert data["label"].nunique() == 22
    assert data["label"].value_counts().eq(100).all()


def test_crop_validation_rejects_missing_feature() -> None:
    frame = pd.DataFrame({"N": [1], "label": ["rice"]})

    with pytest.raises(ValueError, match="missing columns"):
        validate_crop_frame(frame)


def test_crop_validation_rejects_invalid_humidity() -> None:
    frame = pd.DataFrame(
        [[1, 1, 1, 20, 120, 6, 100, "rice"]],
        columns=["N", "P", "K", "temperature", "humidity", "ph", "rainfall", "label"],
    )

    with pytest.raises(ValueError, match="Humidity"):
        validate_crop_frame(frame)


def test_included_kalimati_dataset_has_real_history() -> None:
    data = load_price_dataset(ROOT / "data/raw/kalimati_prices_selected_2013_2021.csv")

    assert len(data) == 10734
    assert data["commodity"].nunique() == 4
    assert data["date"].min().strftime("%Y-%m-%d") == "2013-06-16"
    assert data["date"].max().strftime("%Y-%m-%d") == "2021-05-13"


def test_price_validation_rejects_inverted_range() -> None:
    frame = pd.DataFrame(
        [["Tomato", "2020-01-01", "Kg", 20, 10, 15]],
        columns=["commodity", "date", "unit", "minimum_npr", "maximum_npr", "average_npr"],
    )

    with pytest.raises(ValueError, match="Average price"):
        validate_price_frame(frame)


def test_price_series_selects_commodity_and_normalizes_column_name() -> None:
    data = load_price_dataset(ROOT / "data/raw/kalimati_prices_selected_2013_2021.csv")
    series = prepare_price_series(data, "Tomato Big(Nepali)")

    assert len(series) > 1000
    assert list(series.columns) == ["date", "price_npr_per_kg"]
