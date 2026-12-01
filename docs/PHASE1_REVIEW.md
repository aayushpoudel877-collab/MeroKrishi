# Phase 1 Review

The initial requirements and design were reviewed against the submitted proposal and BIT FYP guideline. The related Phase 1 pull request was merged into main. This note records the decisions and the current implementation status.

## Requirements and design decisions

- Requirements FR1–FR10 and NFR1–NFR6 are mapped to components and acceptance evidence.
- API routes use the `/api/v1` prefix and include access roles.
- Crop model scores are described as model estimates, not calibrated confidence.
- Price records retain commodity grade, market date and source units. The import pipeline rejects unsupported units instead of silently converting them.
- Price forecasting must use chronological evaluation and features available at the forecast date.
- Candidate model evaluation is separate from activating a model.
- Weather lookup remains optional; manual weather entry is required.
- PostgreSQL is the planned web database, following the FYP guideline.

## Data now included

- Crop benchmark: 2,200 rows, 22 classes, 7 numeric features and one target label.
- Kalimati price extract: 10,734 records for four commodity grades, from 2013-06-16 to 2021-05-13.
- Provenance and limitations: `data/README.md`.
- Checked counts and ranges: `backend/reports/data_quality_report.md`.
- Validation code: `backend/app/ml/datasets.py`.

The crop dataset is a public research benchmark and is not verified Nepal-specific field data. The Kalimati extract is historical wholesale data from one market; it is not current retail pricing.

## First implementation

The backend now has dataset validation, a Decision Tree baseline, a Random Forest crop classifier, held-out metrics, 5-fold cross-validation on the training split, top-three ranked output and a training command. The test suite checks the committed data and exercises a small training run.

No official model-performance claim is recorded here. Run the documented training command and review its generated metrics before reporting results.

## Still pending

- Price forecasting model and leakage-safe chronological evaluation.
- PostgreSQL schema, migrations and ERD.
- Authentication and farmer recommendation history.
- Frontend, English/Nepali UI and admin tools.
- Deployment, complete system tests and final FYP report.
- Confirm current dataset license terms and discuss benchmark limitations with the supervisor.
