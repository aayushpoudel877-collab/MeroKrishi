# System Architecture — Phase 1 Design

## Scope

The application supports the proposal's core activities:
- crop recommendation from N, P, K, soil pH, temperature, humidity and rainfall;
- historical wholesale price charts and a 7-day forecast for selected vegetables from Kalimati market records;
- farmer registration/login and recommendation history;
- administrator CSV price-data upload, statistics, model retraining and evaluation scores;
- English and Nepali labels on the main interface.

Excluded from the proposal: native mobile app, plant-disease image detection, IoT soil sensors, satellite data, marketplace/order/payment functions and forecasting all commodities.

## Components

1. **React + Tailwind CSS frontend:** farmer and administrator pages; Chart.js for historical/forecast charts.
2. **FastAPI REST backend:** authentication, request validation, crop recommendation, price history/forecast, history and admin routes.
3. **ML inference layer:** separately versioned Random Forest Classifier and Random Forest Regressor; feature construction shared with training code.
4. **SQLite database:** users, recommendation history, normalized price observations and model evaluation/version metadata.
5. **Offline training pipeline:** source validation, preprocessing, feature engineering, model training, evaluation and candidate artifact creation.

## Farmer request flow

1. Farmer enters crop conditions or selects a vegetable.
2. Frontend calls the versioned REST API.
3. Backend validates request and checks data/model availability.
4. Crop service orders the classifier's top three classes; price service creates only forecast-time-available features.
5. Backend returns estimates, model version and limitations; recommendation history is saved for authenticated users.
6. Frontend presents the result in plain language.

## Administrator flow

1. Admin uploads a price CSV.
2. Backend validates file structure, rows, duplicates, units and provenance.
3. Valid records are previewed and imported according to a documented conflict policy.
4. Admin starts model retraining.
5. Candidate model is evaluated against the agreed test strategy and baseline.
6. Evaluation results are stored. Model activation must be a separate safe promotion step after validation.

## Design constraints

- Training and inference must use identical feature names, order, units and transformations.
- Price forecasting must use chronological splits and avoid future leakage.
- A missing or stale model/data source must produce a clear unavailable state, not invented predictions.
- Crop model scores are estimates; do not call them calibrated confidence without calibration evidence.
- FR10 weather lookup is optional and cannot replace manual input or become a core dependency.
- Secrets belong in environment configuration; admin actions require authorization.
- SQLite is the academic prototype database; PostgreSQL is a possible deployment migration, not a Phase 1 requirement.

## Proposed repository organization

```text
backend/
  app/
    api/          # versioned route modules
    core/         # settings and security
    db/           # database models/session
    schemas/      # request/response contracts
    services/     # crop, price, history, admin services
    ml/           # model loading and inference
    main.py
  tests/
frontend/
  src/
    components/
    features/
    pages/
    services/
    i18n/
docs/
data/
  raw/            # ignored local source data
  processed/      # ignored reproducible outputs
```
