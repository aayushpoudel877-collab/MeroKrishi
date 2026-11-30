# API Contract — Phase 1 Design

This is the planned contract for implementation. An endpoint listed here is not considered implemented until it exists and has tests.

Base prefix: `/api/v1`. All request and response bodies are JSON except CSV upload. Dates use ISO 8601. Price units are NPR per kg unless the verified source uses another unit; conversions must be recorded.

## System

| Method | Full path | Access | Requirement |
|---|---|---|---|
| GET | `/api/v1/health` | Public | Operational check |

## Authentication and farmer functions

| Method | Full path | Access | Requirement |
|---|---|---|---|
| POST | `/api/v1/auth/register` | Public | FR1 |
| POST | `/api/v1/auth/login` | Public | FR1 |
| POST | `/api/v1/auth/logout` | Authenticated | FR1 |
| POST | `/api/v1/crop/recommend` | Authenticated | FR2, FR3 |
| GET | `/api/v1/prices/vegetables` | Public | FR4 |
| GET | `/api/v1/prices/{vegetable}/history` | Public | FR4 |
| GET | `/api/v1/prices/{vegetable}/forecast` | Public | FR5 |
| GET | `/api/v1/history/recommendations` | Authenticated | FR6 |

## Administrator functions

| Method | Full path | Access | Requirement |
|---|---|---|---|
| POST | `/api/v1/admin/prices/upload` | Admin | FR8 |
| POST | `/api/v1/admin/models/retrain` | Admin | FR9 |
| GET | `/api/v1/admin/models/evaluations` | Admin | FR9 |

FR10 is optional: location-based weather fetching may be added only if a suitable provider, API terms, availability and location consent are confirmed. The crop recommendation must still accept manual weather inputs.

## Crop recommendation request

```json
{
  "nitrogen": 90,
  "phosphorus": 42,
  "potassium": 43,
  "ph": 6.5,
  "temperature": 25.5,
  "humidity": 80,
  "rainfall": 200
}
```

The values above illustrate the shape only; they are not approved universal agronomic ranges. Phase 2 must document dataset units and training-domain limits before API range validation is finalized.

## Crop response

```json
{
  "recommendations": [
    {"crop": "example-crop", "score": 0.0}
  ],
  "model_version": "candidate-version",
  "notice": "Model scores are estimates and are not a guarantee of suitability."
}
```

The example crop and score are placeholders, not a prediction. The implementation returns up to three ranked classes. Scores derived from Random Forest class probabilities must not be described as calibrated confidence unless calibration is evaluated.

## Price forecast response

Each forecast point contains `date`, `predicted_price_npr_per_kg`, `vegetable`, `forecast_horizon_days` and `model_version`. The endpoint returns up to seven future daily points when the selected commodity has sufficient valid history. If the data is insufficient, it returns a clear error rather than fabricated values.

## CSV upload

The admin upload accepts a CSV file with the normalized columns documented in `DATA_DICTIONARY.md`. The upload must be previewed/validated before import, reject malformed rows with row-level errors, and avoid silently overwriting existing observations.

## Common errors

Use appropriate HTTP status codes and a stable JSON shape, e.g. `{"detail":"Readable explanation","code":"VALIDATION_ERROR"}`. Never expose stack traces, secrets or filesystem paths to clients.
