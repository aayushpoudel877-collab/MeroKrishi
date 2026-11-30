# Development Roadmap

This roadmap follows the submitted final-year project proposal. Phases are milestones; a phase is complete only when its deliverables are implemented, reviewed and tested.

## Phase 0 — Repository foundation
- Establish repository, development documentation, backend entry point and test/CI conventions.
- Keep local datasets, credentials and generated model files out of version control.
**Exit criteria:** project setup is documented and backend health check is testable.

## Phase 1 — Requirements and system design (corrected)
- Capture the proposal's scope, stakeholders, functional requirements FR1–FR10 and non-functional requirements.
- Add traceability from each requirement to user stories, API endpoints, tests and acceptance criteria.
- Define the API paths, request/response shapes, CSV schema, field units and validation approach.
- Document system architecture, data flow, assumptions, exclusions and unresolved decisions.
- Keep optional location-based weather fetching as a Could requirement, not a mandatory dependency.
**Exit criteria:** requirements reviewed against the proposal; no contradictory endpoint paths or unapproved scope; all Must requirements have acceptance criteria and test mapping.

## Phase 2 — Dataset collection and preprocessing
- Obtain the proposal's public crop recommendation dataset and historical Kalimati daily wholesale price records for selected vegetables.
- Verify source, access terms/license, retrieval date, schema, units and data coverage before using records.
- Build reproducible cleaning and validation scripts; report duplicates, missing values, date gaps and outliers.
- Do not fabricate data or commit personal, restricted or large raw datasets without review.
**Exit criteria:** source/provenance record, data-quality report and reproducible processed dataset.

## Phase 3 — Crop recommendation model
- Train and evaluate a Random Forest Classifier using N, P, K, pH, temperature, humidity and rainfall.
- Use stratified 80/20 train/test split and 5-fold cross-validation on training data, as proposed.
- Report accuracy, precision, recall, F1 and confusion matrix; compare with a Decision Tree baseline.
- Return the top three classes with model scores; do not label uncalibrated class probabilities as guaranteed confidence.
**Exit criteria:** reproducible training, leakage checks, held-out metrics and model metadata.

## Phase 4 — Vegetable price forecasting model
- Forecast the next 7 days for selected vegetables using historical wholesale prices.
- Create lag and calendar features without future-data leakage.
- Use chronological train/validation/test partitions and compare with the previous-day-price baseline.
- Report MAE and RMSE in NPR/kg; disclose data gaps and forecast limitations.
**Exit criteria:** reproducible forecast pipeline, time-based evaluation and baseline comparison.

## Phase 5 — Backend and persistence
- Implement the versioned FastAPI contract, SQLite persistence, authentication and recommendation history.
- Add administrator-only CSV upload, model retraining and evaluation-score views.
- Validate inputs and files; return clear errors; protect credentials and admin actions.
**Exit criteria:** endpoint tests, persistence tests and access-control tests.

## Phase 6 — Farmer frontend
- Build responsive React and Tailwind CSS pages with clear labels and English/Nepali UI.
- Implement crop input/result flow and vegetable history/7-day forecast charts.
- Add login, recommendation history and accessible loading/error/empty states.
**Exit criteria:** farmer workflows work against the real API on desktop and mobile layouts.

## Phase 7 — Integration and system testing
- Integrate frontend, API, database and model artifacts.
- Test functional requirements, invalid inputs, missing data, security and usability.
- Record test cases, pass rate, defects and fixes.
**Exit criteria:** Must requirements pass; remaining limitations documented.

## Phase 8 — Deployment and final submission
- Document local setup, deployment, environment configuration and model/data maintenance.
- Prepare user guide, screenshots, demo script, final report and presentation.
- Tag a reproducible release.
**Exit criteria:** clean setup and demonstrable end-to-end application.

## Development rules
1. Make focused commits with conventional messages.
2. Do not claim a requirement or phase is complete without evidence.
3. Do not publish model metrics until produced by the documented evaluation.
4. Keep proposal scope intact unless a scope change is approved and recorded.
