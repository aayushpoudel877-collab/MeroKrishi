"""Prepare a clean Kalimati price file from the source CSV parts.

Run from backend/: python -m scripts.prepare_kalimati_dataset
The files in data/raw/ are not changed.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = ROOT / "data" / "raw" / "kalimati_source_parts"
OUTPUT_DIR = ROOT / "data" / "processed"
SOURCE_COLUMNS = ["SN", "Commodity", "Date", "Unit", "Minimum", "Maximum", "Average"]
PRICE_COLUMNS = ["minimum_npr", "maximum_npr", "average_npr"]


def read_source_parts(source_dir: Path = SOURCE_DIR) -> tuple[pd.DataFrame, list[dict[str, str]]]:
    """Read the source parts and record their row counts and checksums."""
    paths = sorted(source_dir.glob("part_*.csv"))
    if not paths:
        raise FileNotFoundError(f"No part_*.csv files found in {source_dir}")

    frames = []
    manifest = []
    for path in paths:
        frame = pd.read_csv(path, dtype="string")
        if list(frame.columns) != SOURCE_COLUMNS:
            raise ValueError(f"Unexpected columns in {path.name}: {list(frame.columns)}")

        frame["source_file"] = path.name
        frame["source_row"] = range(2, len(frame) + 2)
        frames.append(frame)
        manifest.append(
            {"file": path.name, "rows": str(len(frame)), "sha256": sha256_file(path)}
        )

    return pd.concat(frames, ignore_index=True), manifest


def sha256_file(path: Path) -> str:
    """Return the SHA-256 checksum of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def clean_prices(frame: pd.DataFrame) -> dict[str, pd.DataFrame | dict[str, object]]:
    """Validate rows and return cleaned, excluded and rejected data."""
    data = frame.copy()
    data["commodity"] = data["Commodity"].astype("string").str.strip()
    data["date"] = pd.to_datetime(data["Date"], errors="coerce").dt.normalize()
    data["unit_original"] = data["Unit"].astype("string").str.strip()
    data["unit_normalized"] = (
        data["unit_original"].str.lower().str.replace(r"\s+", "", regex=True)
    )

    for source, target in zip(["Minimum", "Maximum", "Average"], PRICE_COLUMNS):
        values = data[source].astype("string").str.replace(",", "", regex=False).str.strip()
        values = values.replace({"": pd.NA, "nan": pd.NA, "None": pd.NA, "-": pd.NA})
        data[target] = pd.to_numeric(values, errors="coerce")

    reasons = pd.Series("", index=data.index, dtype="string")
    checks = [
        (data["commodity"].isna() | data["commodity"].eq(""), "missing_commodity"),
        (data["date"].isna(), "invalid_date"),
        (data[PRICE_COLUMNS].isna().any(axis=1), "invalid_price"),
        (data[PRICE_COLUMNS].lt(0).any(axis=1), "negative_price"),
        (
            ~(
                (data["minimum_npr"] <= data["average_npr"])
                & (data["average_npr"] <= data["maximum_npr"])
            ),
            "price_order_violation",
        ),
    ]
    for mask, reason in checks:
        reasons = reasons.where(~mask, reasons + reason + ";")

    rejected_mask = reasons.ne("")
    rejected = data.loc[rejected_mask].copy()
    rejected["rejection_reason"] = reasons.loc[rejected_mask].str.rstrip(";")
    valid = data.loc[~rejected_mask].copy()

    is_kg = valid["unit_normalized"].isin({"kg", "kilogram", "kilograms"})
    excluded = valid.loc[~is_kg].copy()
    kg = valid.loc[is_kg].copy()
    kg["unit"] = "kg"

    # Remove exact repeats, then combine multiple reports for the same day.
    group_columns = ["commodity", "date", "unit"]
    price_key = group_columns + PRICE_COLUMNS
    duplicate_count = int(kg.duplicated(subset=price_key).sum())
    kg = kg.drop_duplicates(subset=price_key)

    duplicate_days = int(kg.groupby(group_columns[:2]).size().gt(1).sum())
    cleaned = (
        kg.groupby(group_columns, as_index=False)
        .agg(
            minimum_npr=("minimum_npr", "median"),
            maximum_npr=("maximum_npr", "median"),
            average_npr=("average_npr", "median"),
            source_record_count=("SN", "size"),
        )
        .sort_values(group_columns[:2])
        .reset_index(drop=True)
    )

    report = {
        "source_rows": len(frame),
        "valid_rows": len(valid),
        "kg_rows_before_deduplication": len(kg) + duplicate_count,
        "exact_duplicates_removed": duplicate_count,
        "commodity_dates_with_multiple_reports": duplicate_days,
        "non_kg_rows_excluded": len(excluded),
        "rejected_rows": len(rejected),
        "cleaned_rows": len(cleaned),
        "commodities": cleaned["commodity"].nunique(),
        "date_start": cleaned["date"].min().date().isoformat() if len(cleaned) else None,
        "date_end": cleaned["date"].max().date().isoformat() if len(cleaned) else None,
        "duplicate_day_rule": "median of reported minimum, maximum and average prices",
        "note": "Historical Kalimati wholesale data. Missing dates are not filled.",
    }
    return {"cleaned": cleaned, "excluded": excluded, "rejected": rejected, "report": report}


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    source, manifest = read_source_parts()
    result = clean_prices(source)
    cleaned = result["cleaned"]
    report = result["report"]

    cleaned.to_csv(OUTPUT_DIR / "kalimati_prices_cleaned_kg.csv", index=False)
    result["excluded"].to_csv(OUTPUT_DIR / "kalimati_prices_excluded_non_kg.csv", index=False)
    result["rejected"].to_csv(OUTPUT_DIR / "kalimati_prices_rejected.csv", index=False)

    report["source_parts"] = manifest
    report["cleaned_file_sha256"] = sha256_file(
        OUTPUT_DIR / "kalimati_prices_cleaned_kg.csv"
    )
    report_path = OUTPUT_DIR / "kalimati_quality_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
