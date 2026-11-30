# Architecture

## Components

- **React frontend:** farmer forms, crop ranking, price charts, account/history views and admin screens.
- **FastAPI backend:** request validation, business rules, authentication, predictions and admin operations.
- **ML layer:** separately trained crop classifier and price regressor; model loading is isolated from route handlers.
- **SQLite:** user accounts, recommendation history, price observations and model metadata.
- **Offline training pipeline:** validates source data, creates features, trains/evaluates models and emits versioned artifacts.

## Request flow

1. Farmer submits soil/weather measurements or selects a vegetable and forecast period.
2. Frontend sends JSON to the versioned REST API.
3. API validates types, ranges and requested vegetable/date coverage.
4. Service loads the active model and builds features in the same order used during training.
5. Prediction result and model version are recorded where appropriate.
6. UI shows top-three crop scores or historical prices plus forecast dates and values.

## Important boundaries

- Training and inference must share feature definitions; avoid duplicated feature logic.
- Price features must use only information available at forecast time.
- CSV uploads are validated before being accepted; reject malformed files with actionable errors.
- Model promotion should be atomic: evaluate a candidate first, then update the active version.
- Store secrets in environment variables; never commit them.
- Use SQLite for the prototype. A production deployment may migrate to PostgreSQL.

## Suggested structure

```text
backend/
  app/
    api/          # route modules
    core/         # configuration and security
    db/           # database session/models
    schemas/      # request/response contracts
    services/     # application logic
    ml/           # inference and artifact loading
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
  raw/            # ignored; provenance documented
  processed/      # ignored; reproducible outputs
```
