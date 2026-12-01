# Processed data

Run from `backend/`:

```bash
python -m scripts.prepare_kalimati_dataset
```

The script reads the source parts in `data/raw/kalimati_source_parts/` and writes:

- `kalimati_prices_cleaned_kg.csv` — cleaned prices in kg units.
- `kalimati_prices_excluded_non_kg.csv` — valid records reported in other units.
- `kalimati_prices_rejected.csv` — rows that failed validation, with reasons.
- `kalimati_quality_report.json` — detailed counts and source/output checksums.

The raw files are not changed.

## Full archive check

The first full run processed 197,161 source rows:

- 191,297 kg records kept across 128 commodities.
- 5,864 records in other units kept in the excluded file.
- No invalid rows or exact duplicates were found.
- Date coverage: 2013-06-16 to 2021-05-13.

The cleaned CSV checksum is recorded in [kalimati_quality_summary.json](kalimati_quality_summary.json). The full generated CSV and detailed report were saved as a GitHub Actions artifact for review. The source files and cleaning script are committed, so the output can be rebuilt.

These are historical Kalimati wholesale prices. Missing market dates were not filled, and the data is not a live price feed.
