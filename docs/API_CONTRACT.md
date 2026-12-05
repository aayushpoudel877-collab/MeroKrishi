# API contract and implementation status

The API base path is `/api/v1`. This document distinguishes routes that exist today from planned routes; a planned route must not be treated as implemented. Request and response bodies use JSON. Dates use ISO 8601. Price units are NPR/kg only after the source unit has been checked.

## Implemented routes

| Method | Full path | Access | Status |
|---|---|---|---|
| GET | `/api/v1/health` | Public | Implemented liveness check |
| GET | `/api/v1/health/ready` | Public | Implemented database readiness check |
| POST | `/api/v1/auth/register` | Public | Implemented farmer registration |
| POST | `/api/v1/auth/login` | Public | Implemented bearer-token login |
| GET | `/api/v1/auth/me` | Authenticated | Implemented safe profile |
| GET | `/api/v1/admin/access-check` | Admin | Implemented authorization check |
| POST | `/api/v1/crop/recommendations` | Authenticated | Implemented persisted crop recommendation |
| GET | `/api/v1/history/recommendations` | Authenticated | Implemented owner-scoped, paginated recommendation history |

## Planned routes (not implemented)

| Method | Full path | Access | Requirement |
|---|---|---|---|
| POST | `/api/v1/auth/logout` | Authenticated | Token revocation is not implemented |
| GET | `/api/v1/prices/vegetables` | Public | FR4 |
| GET | `/api/v1/prices/{vegetable}/history` | Public | FR4 |
| GET | `/api/v1/prices/{vegetable}/forecast` | Public | FR5 |
| POST | `/api/v1/admin/prices/upload` | Admin | FR8 |
| POST | `/api/v1/admin/models/retrain` | Admin | FR9 |
| GET | `/api/v1/admin/models/evaluations` | Admin | FR9 |

FR10 is optional: location-based weather fetching may be added only if a suitable provider, API terms, availability and location consent are confirmed. Crop recommendations must continue to accept manual weather inputs.

## Recommendation history

`GET /api/v1/history/recommendations` requires an `Authorization: Bearer <token>` header. It returns only records owned by the authenticated account, ordered newest first. Query parameters are `limit` (1–100, default 20) and `offset` (0 or greater, default 0). The response contains `items`, `total`, `limit` and `offset`. Each item includes the original soil/weather input, ranked crop labels and uncalibrated model scores, model version, dataset SHA-256 when available, and creation timestamp. A farmer cannot retrieve another account's records by changing query parameters.

## Crop recommendation request

`POST /api/v1/crop/recommendations` requires an `Authorization: Bearer <token>` header.

```json
{
  "nitrogen": 90,
  "phosphorus": 42,
  "potassium": 43,
  "temperature": 25.5,
  "humidity": 80,
  "ph": 6.5,
  "rainfall": 200
}
```

All seven fields are required. Unknown fields, out-of-range values, NaN and infinity are rejected with HTTP 422. Numeric ranges are API input guards, not agronomic recommendations. N/P/K use the same scale as the source benchmark; confirm units with the soil-testing method before using field measurements.

## Crop recommendation response

A successful request returns HTTP 201 and includes the saved record ID, submitted measurements, up to three ranked crop labels, uncalibrated model scores, model version, dataset SHA-256 and creation timestamp.

The Random Forest scores are not calibrated probabilities of crop success, yield estimates or guarantees of suitability. The source benchmark is not verified Nepal-specific farm-level data. Results are preliminary decision support and require local agronomic validation.

## Price forecast contract (planned)

Each future forecast point is intended to contain `date`, `predicted_price_npr_per_kg` and `forecast_horizon_days`, with model and source provenance at run level. The endpoint must return up to seven future daily points only when the selected commodity has sufficient valid history. No API currently exposes price history or forecasts.

## CSV upload (planned)

The future admin upload must accept only documented normalized columns, preview and validate before import, reject malformed rows with row-level errors, preserve provenance and avoid silently overwriting existing observations.

## Common errors

Implemented authentication uses HTTP 401 for missing/invalid credentials and HTTP 403 for insufficient role. Crop input validation uses HTTP 422. An unavailable or invalid crop model returns HTTP 503. Never expose stack traces, secrets, password hashes or filesystem paths to clients.
