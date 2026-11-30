# Data Dictionary

## Crop recommendation dataset

| Field | Meaning | Unit |
|---|---|---|
| N | Nitrogen content | dataset-defined; document before use |
| P | Phosphorus content | dataset-defined; document before use |
| K | Potassium content | dataset-defined; document before use |
| temperature | Ambient temperature | °C |
| humidity | Relative humidity | % |
| ph | Soil pH | pH scale |
| rainfall | Rainfall | mm |
| label | Recommended crop class | normalized crop name |

Do not assume nutrient units from a dataset title. Confirm the source documentation and preserve that definition in the training report.

## Vegetable market prices

Required normalized fields:
- `date`: ISO-8601 market observation date
- `vegetable`: canonical commodity identifier/name
- `price_npr_per_kg`: numeric wholesale price in NPR/kg
- `market`: market identifier (initially Kalimati)
- `source`: source URL or documented source identifier

Retain original source columns in raw files. Keep cleaned records in a separate generated location and document transformations.
