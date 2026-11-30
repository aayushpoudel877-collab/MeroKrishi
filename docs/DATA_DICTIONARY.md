# Data Notes

This page lists the fields the app needs. Check the downloaded data before setting strict input ranges or assuming units. Column names alone are not enough to confirm what a value means.

 Check units, ranges and normalization against the actual source before training.

## Crop recommendation

| Field | Type | Meaning | Unit/source requirement |
|---|---|---|---|
| nitrogen | numeric | Nitrogen (N) | Confirm dataset definition |
| phosphorus | numeric | Phosphorus (P) | Confirm dataset definition |
| potassium | numeric | Potassium (K) | Confirm dataset definition |
| ph | numeric | Soil pH | pH scale |
| temperature | numeric | Temperature | Confirm source unit; proposal expects temperature |
| humidity | numeric | Relative humidity | Confirm source unit |
| rainfall | numeric | Rainfall | Confirm source unit |
| label | string | Crop class | Canonical crop label from dataset |

Proposal dataset: public crop recommendation dataset cited as Ingle (n.d.), Kaggle, approximately 2,200 records and 22 crop classes. Verify actual downloaded version, row/class counts, license/access terms and source columns before recording these as final dataset facts.

## Vegetable wholesale price records

| Field | Type | Required meaning |
|---|---|---|
| date | ISO date | Market observation date |
| vegetable | string | Canonical selected-vegetable name |
| price_npr_per_kg | numeric | Wholesale price normalized to NPR/kg |
| market | string | Market identifier; proposal uses Kalimati |
| source | string | Source URL or source record identifier |

The original Kalimati source may use commodity-specific grades, units or price columns. Preserve source fields in the raw dataset and document any conversion. Do not merge different grades or units without an explicit rule.

## CSV template

The repository template is a normalized import format, not a claim that the official source provides exactly these columns. Before import:
- parse dates consistently;
- reject blank commodity/date/price;
- require finite positive price values;
- identify duplicate commodity + date + market (+ grade, if available);
- retain a source/provenance field;
- report invalid rows rather than silently dropping them.

## Provenance record required for each dataset

Record source title/URL, publisher/owner, retrieval date, license or access terms, original filename/version, row and column counts, date coverage (for prices), transformations, and checksum. Keep raw and processed data separate.
