# Phase 1 Review

The initial requirements and design were reviewed against the submitted proposal and BIT FYP guideline. This note records the original decisions and the current implementation status; it is not a claim that the full system is complete.

## Requirements and design decisions

- Requirements FR1–FR10 and NFR1–NFR6 are mapped to components and acceptance evidence.
- API routes use the `/api/v1` prefix and include access roles.
- Crop model scores are described as model estimates, not calibrated confidence.
- Price records retain commodity grade, market date and source units. The import pipeline rejects unsupported units instead of silently converting them.
- Price forecasting uses chronological evaluation and features available at the forecast date.
- Candidate model evaluation is separate from activating a model.
- Weather lookup remains optional; manual weather entry is required.
- PostgreSQL is the web application's configured database.

## Data now included

- Crop benchmark: 2,200 rows, 22 classes, 7 numeric features and one target label.
- Kalimati price extract: 10,734 records for four commodity grades, from 2013-06-16 to 2021-05-13.
- Full Kalimati source mirror: 197,161 records in 20 CSV parts.
- Supplementary Nepal agriculture yearbook observations through FY 2024/25.
- Provenance and limitations: `data/README.md`.
- Checked counts and ranges: `backend/reports/data_quality_report.md`.
- Validation code: `backend/app/ml/datasets.py`.

The crop dataset is a public research benchmark and is not verified Nepal-specific field data. The Kalimati extract is historical wholesale data from one market; it is not current retail pricing.

## Implemented backend baseline

- PostgreSQL schema, Alembic migration and database readiness endpoint.
- Farmer registration/login, Argon2 password hashing, signed expiring JWT access tokens and role-protected admin access check.
- Crop Random Forest training pipeline with Decision Tree baseline, stratified holdout, cross-validation and top-three ranking.
- Checksummed crop model manifest with feature-order and training-domain validation.
- Authenticated crop recommendation endpoint that validates inputs, rejects values outside the model's observed training range, persists the result and records model provenance.
- Price forecasting pipeline with lag/calendar features, chronological one-step backtest, Random Forest candidate, previous-observation baseline, validation-only model selection and recursive seven-day inference.
- CI trains and verifies the crop artifact, uploads crop metrics/provenance, trains price models for all four selected Kalimati grades, uploads price metrics, runs the tests and prepares the source archive.
- The pre-audit main-branch CI baseline passed 69 tests. The audit branch adds edge-case coverage for non-finite values, model training-domain bounds, manifest validation, price-baseline fallback and model artifact reload; see the PR workflow for the updated result. Measured crop benchmark results are recorded in `backend/reports/crop_model_evaluation.md`; measured price-model comparisons are recorded in `backend/reports/price_model_evaluation.md`.

## Still pending

- Recommendation history endpoint and farmer-facing history UI.
- Price history and forecast API endpoints, database ingestion and frontend charts.
- CSV upload and complete admin model-management workflow.
- Email ownership verification, password reset, logout/token revocation and rate limiting.
- React frontend, English/Nepali interface and responsive browser testing.
- Seven-day rolling-origin price backtest and independent model-quality review.
- Nepal-specific agronomic validation and current, rights-cleared market-price data.
- Production deployment, backups, monitoring and final FYP documentation.

## Interpretation

Passing automated tests establishes that the tested code paths work under the CI environment. It does not establish real-world agronomic accuracy, current market forecasting accuracy, production security or full FYP completion. Keep those claims separate in reports and presentations.
