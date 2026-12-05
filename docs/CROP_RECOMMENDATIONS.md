# Crop recommendation API

## Endpoint

`POST /api/v1/crop/recommendations` requires a valid farmer or administrator bearer token. It returns HTTP 201 after calculating and saving a recommendation. Every saved record is associated with the authenticated account.

## Input contract

All seven fields are required. Unknown fields, NaN and infinite values are rejected. After basic input validation, the API also checks every measurement against the exact minimum and maximum observed for that feature in the model's training dataset. Values outside that training domain receive HTTP 422 instead of being passed to a model that has no demonstrated support for them.

| Field | Meaning | Accepted API range | Model feature |
|---|---|---:|---|
| nitrogen | Soil nitrogen value | 0–500 | N |
| phosphorus | Soil phosphorus value | 0–500 | P |
| potassium | Soil potassium value | 0–500 | K |
| temperature | Degrees Celsius | -50–70 | temperature |
| humidity | Relative humidity (%) | 0–100 | humidity |
| ph | Soil pH | 0–14 | ph |
| rainfall | Rainfall (mm) | 0–10,000 | rainfall |

NPK values use the same measurement scale as the source crop benchmark. The benchmark does not document a verified Nepal-specific soil testing protocol; users should not interpret these data-domain bounds as fertilizer recommendations or agronomic thresholds. The training-domain bounds are recorded in the generated model manifest and are not universal agronomic limits.

Example:

```json
{
  "nitrogen": 90,
  "phosphorus": 42,
  "potassium": 43,
  "temperature": 20.88,
  "humidity": 82.0,
  "ph": 6.5,
  "rainfall": 202.9
}
```

## Response and interpretation

The response includes the persisted recommendation ID, the input values, up to three ranked crop labels, model scores, model version, dataset SHA-256 and creation timestamp.

`model_score` is the Random Forest's uncalibrated class probability score. It is **not** a calibrated probability that a crop will succeed, a yield estimate, or a guarantee of suitability. The training dataset is a benchmark dataset, not verified farm-level Nepal observations. Treat the results as preliminary decision support and validate them with local agricultural expertise and field conditions.

## Model artifact lifecycle

Run from the `backend/` directory:

```bash
python -m scripts.train_crop_model
```

This generates:
- `backend/artifacts/crop_recommendation.joblib`
- `backend/artifacts/crop_metrics.json`
- `backend/artifacts/crop_model_manifest.json`

The manifest records the dataset SHA-256, model artifact SHA-256, version, feature order, per-feature training minimum/maximum bounds and evaluation metrics. The API checks the manifest and artifact checksum before loading the model. If the artifact or manifest is missing or invalid, the endpoint returns HTTP 503 rather than making a prediction with an unknown model.

Set `MEROKRISHI_CROP_MODEL_PATH` to use a different trusted artifact path. Set `MEROKRISHI_CROP_MODEL_MANIFEST` if its manifest is stored elsewhere. Only load artifacts generated and controlled by the project; joblib files must not be accepted from untrusted uploads.

## Persistence and model registry

Each request is stored in `crop_recommendations`, including its input measurements, ranked results, authenticated user ID, and model-version foreign key. The exact trained artifact is registered in `model_versions`; the currently configured serving version is marked active and the previous active crop version is retired when a new version is first used.

## Error behavior

- 401: missing, invalid, expired or inactive-account bearer token.
- 422: missing fields, non-finite values, values outside API or model training-data bounds, or unexpected fields.
- 503: model artifact or manifest is unavailable or invalid.
- 201: recommendation created and persisted.

## Not included in this milestone

Recommendation history retrieval, feedback, local crop calendars, soil test integrations, location-aware agronomic rules, yield estimates, calibrated uncertainty, price forecasting endpoints and frontend integration are separate tasks.
