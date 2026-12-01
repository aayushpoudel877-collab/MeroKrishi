"""Dataset loading and validation for the first implementation phase."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

CROP_COLUMNS = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall",
    "label",
]
PRICE_COLUMNS = [
    "commodity",
    "date",
    "unit",
    "minimum_npr",
    "maximum_npr",
    "average_npr",
]
NUMERIC_CROP_COLUMNS = CROP_COLUMNS[:-1]


def validate_crop_frame(frame: pd.DataFrame) -> pd.DataFrame:
    missing = set(CROP_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Crop dataset is missing columns: {sorted(missing)}")

    data = frame.loc[:, CROP_COLUMNS].copy()
    for column in NUMERIC_CROP_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="raise")

    if data.isna().any().any():
        raise ValueError("Crop dataset contains missing values")
    if not data[NUMERIC_CROP_COLUMNS].map(lambda value: pd.notna(value) and abs(value) != float("inf")).all().all():
        raise ValueError("Crop dataset contains non-finite numeric values")
    if (data[["N", "P", "K", "rainfall"]] < 0).any().any():
        raise ValueError("Nutrients and rainfall cannot be negative")
    if not data["humidity"].between(0, 100).all():
        raise ValueError("Humidity must be between 0 and 100 percent")
    if not data["ph"].between(0, 14).all():
        raise ValueError("pH must be between 0 and 14")
    if data["label"].astype(str).str.strip().eq("").any():
        raise ValueError("Crop labels cannot be empty")
    data["label"] = data["label"].astype(str).str.strip()
    if data.duplicated().any():
        raise ValueError("Crop dataset contains exact duplicate rows")
    if data["label"].nunique() < 2:
        raise ValueError("Crop dataset must contain at least two classes")
    if data["label"].value_counts().min() < 5:
        raise ValueError("Each crop class needs at least five records for 5-fold CV")
    return data


def load_crop_dataset(path: str | Path) -> pd.DataFrame:
    return validate_crop_frame(pd.read_csv(path))


def validate_price_frame(frame: pd.DataFrame) -> pd.DataFrame:
    missing = set(PRICE_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Price dataset is missing columns: {sorted(missing)}")

    data = frame.loc[:, PRICE_COLUMNS].copy()
    data["date"] = pd.to_datetime(data["date"], errors="raise").dt.normalize()
    for column in ["minimum_npr", "maximum_npr", "average_npr"]:
        data[column] = pd.to_numeric(data[column], errors="raise")

    if data.isna().any().any():
        raise ValueError("Price dataset contains missing values")
    if data["commodity"].astype(str).str.strip().eq("").any():
        raise ValueError("Commodity names cannot be empty")
    if data["unit"].astype(str).str.strip().str.lower().ne("kg").any():
        raise ValueError("This price pipeline currently accepts only records reported per Kg")
    prices = data[["minimum_npr", "maximum_npr", "average_npr"]]
    if not prices.map(lambda value: pd.notna(value) and abs(value) != float("inf")).all().all():
        raise ValueError("Price dataset contains non-finite prices")
    if (prices < 0).any().any():
        raise ValueError("Prices cannot be negative")
    if not (
        (data["minimum_npr"] <= data["average_npr"])
        & (data["average_npr"] <= data["maximum_npr"])
    ).all():
        raise ValueError("Average price must fall between minimum and maximum")
    if data.duplicated(subset=["commodity", "date"]).any():
        raise ValueError("Price dataset has multiple records for a commodity and date")
    return data.sort_values(["commodity", "date"]).reset_index(drop=True)


def load_price_dataset(path: str | Path) -> pd.DataFrame:
    return validate_price_frame(pd.read_csv(path))


def prepare_price_series(frame: pd.DataFrame, commodity: str) -> pd.DataFrame:
    data = frame.loc[frame["commodity"].eq(commodity), ["date", "average_npr"]].copy()
    if data.empty:
        raise ValueError(f"No price records found for commodity: {commodity}")
    data = data.sort_values("date").reset_index(drop=True)
    data = data.rename(columns={"average_npr": "price_npr_per_kg"})
    if len(data) < 30:
        raise ValueError("At least 30 observations are required for a price series")
    return data


def dataset_report() -> dict[str, object]:
    root = Path(__file__).resolve().parents[3]
    crop = load_crop_dataset(root / "data/raw/crop_recommendation.csv")
    prices = load_price_dataset(root / "data/raw/kalimati_prices_selected_2013_2021.csv")
    return {
        "crop_rows": len(crop),
        "crop_classes": int(crop["label"].nunique()),
        "crop_class_counts": crop["label"].value_counts().sort_index().to_dict(),
        "price_rows": len(prices),
        "price_commodities": prices["commodity"].value_counts().sort_index().to_dict(),
        "price_start": prices["date"].min().date().isoformat(),
        "price_end": prices["date"].max().date().isoformat(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(dataset_report(), indent=2, ensure_ascii=False))
