# Architecture

MeroKrishi is being built as a web application with a FastAPI backend and PostgreSQL database. The repository currently contains the backend, training/data pipelines and documentation; the React frontend has not yet been created.

## Implemented backend components

- **API:** FastAPI liveness/readiness checks, farmer registration/login/profile, administrator access check and authenticated crop recommendation.
- **Authentication:** Argon2 password hashing, HS256 signed access tokens, database-backed active-account checks and role authorization.
- **Crop model:** Random Forest classifier with a Decision Tree baseline, stratified holdout evaluation, cross-validation and top-three class ranking.
- **Crop model serving:** checksummed artifact manifest, feature-order verification and fail-closed behavior when the configured artifact is missing or invalid.
- **Price model:** lag/calendar feature pipeline with a Random Forest candidate, chronological validation/test splits, previous-observation baseline, validation-only model selection and recursive seven-day inference. The baseline is selected when the Random Forest does not beat it on validation. Price API serving is not implemented.
- **Database:** PostgreSQL schema and Alembic migration for users, model versions, crop recommendations, price records, forecast runs/points and audit logs.
- **Data pipeline:** source-based crop and Kalimati datasets, validators, Kalimati source-part merger and cleaning/report generation scripts.
- **CI:** Ruff, PostgreSQL migrations/drift check, crop artifact training/loading, full multi-commodity price model training, automated tests and Kalimati data preparation. Crop and price evaluation metrics, plus crop model provenance, are uploaded as workflow artifacts.

## Implemented farmer API flow

1. A farmer registers and logs in.
2. The API issues a short-lived bearer token after verifying credentials.
3. The farmer submits soil and weather measurements to the crop recommendation endpoint.
4. The API validates the request, loads a verified crop model, ranks up to three classes and saves the input/results against the authenticated account.
5. The response includes model version and dataset provenance.

Recommendation history retrieval is not implemented yet. There is no frontend to submit the request or display results.

## Planned farmer price flow

A future frontend will request vegetable price history and seven-day forecasts from API routes. The current repository has price model training/inference code and source CSV data, but it does not yet have price import, persistence orchestration or price API endpoints.

## Planned admin flow

The future admin workflow will validate uploaded price CSVs, retain source provenance, create candidate model versions and evaluate candidates before promotion. Current implementation includes only a protected admin access-check endpoint; upload and model-management functions are not built.

## Security and reliability notes

- Training and prediction must use the same feature names, order, units and transformations.
- Price evaluation must preserve chronological order and use only information available at prediction time.
- Model scores are estimates, not guarantees.
- Weather lookup by location is optional. Manual weather input remains available.
- Secrets stay outside the repository, and admin routes require authorization.
- PostgreSQL is the web application's configured database; SQLite is used only in isolated unit tests.
- Local Docker Compose credentials are development-only. Production deployment still needs secret management, HTTPS, backups, monitoring and operational controls.

## Repository layout

```text
backend/
  app/
    api/
    core/
    db/
    ml/
    schemas/
  migrations/
  scripts/
  tests/
data/
  raw/          # committed source files where redistribution is permitted
  processed/    # generated outputs; some are produced by CI
docs/
```

The frontend, price API, recommendation history, CSV import, production deployment and complete admin workflows remain future work.
