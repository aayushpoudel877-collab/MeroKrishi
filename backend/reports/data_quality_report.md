# Data quality report

Checked against the committed CSV files for this project phase.

## Crop recommendation benchmark

| Check | Result |
|---|---:|
| Rows | 2,200 |
| Input features | 7 |
| Crop classes | 22 |
| Rows per class | 100 |
| Missing values | 0 |
| Exact duplicate rows | 0 |

Observed numeric ranges in this file:

| Field | Minimum | Maximum |
|---|---:|---:|
| N | 0 | 140 |
| P | 5 | 145 |
| K | 5 | 205 |
| Temperature | 8.8257 | 43.6755 |
| Humidity | 14.2580 | 99.9819 |
| pH | 3.5048 | 9.9351 |
| Rainfall | 20.2113 | 298.5601 |

This is a public benchmark dataset, not field-validated Nepal-specific agronomic data. The observed ranges describe this file only; they are not universal crop input limits.

## Kalimati price extract

| Check | Result |
|---|---:|
| Rows | 10,734 |
| Commodities | 4 |
| Date range | 2013-06-16 to 2021-05-13 |
| Unit | Kg |
| Missing values | 0 |
| Duplicate commodity/date keys | 0 |
| Invalid price range rows | 0 |

| Commodity | Records |
|---|---:|
| Tomato Big(Nepali) | 2,507 |
| Onion Dry (Indian) | 2,742 |
| Carrot(Local) | 2,736 |
| Cabbage(Local) | 2,749 |

Minimum, maximum and average prices were checked as numeric values, non-negative, and ordered so minimum <= average <= maximum. This report describes the committed extract only. It does not establish that prices are current or representative of other markets.

Reproduce the checks from `backend/`:

```bash
python -m app.ml.datasets
python -m pytest -q
```
