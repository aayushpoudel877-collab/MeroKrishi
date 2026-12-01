# Processed data

This folder contains reproducible outputs created from source data in `data/raw/`.

Run from `backend/`:

```bash
python -m scripts.prepare_kalimati_dataset
```

The script writes:

- `kalimati_prices_cleaned_kg.csv` — valid records normalized to NPR/kg, grouped by commodity/date.
- `kalimati_prices_excluded_non_kg.csv` — valid price records in other units, excluded from the kg model series.
- `kalimati_prices_rejected.csv` — records with validation errors and reason codes.
- `kalimati_quality_report.json` — source-part checksums, counts, date coverage and cleaned output checksum.

Raw source files are never modified. Generated files should be reviewed and committed only when the report is checked, data rights permit redistribution, and repository size remains appropriate. If the processed file becomes too large, use Git LFS or an approved dataset release rather than silently omitting the data.
