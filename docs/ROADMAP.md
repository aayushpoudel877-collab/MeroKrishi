# Development Roadmap

Phases are planned milestones, not claims of completed functionality. Each phase should finish with reviewed code, tests and a short progress note.

## Phase 0 — Repository foundation (current)
- Establish project purpose, scope, directory conventions and development docs.
- Add backend bootstrapping, dependency pinning policy and health endpoint.
- Add basic CI and test conventions.
**Exit criteria:** repository structure is clear; API starts; health test passes.

## Phase 1 — Requirements, data contracts and UX
- Confirm farmer/admin user stories and acceptance criteria.
- Define crop input ranges, vegetable identifiers, price units (NPR/kg), forecast horizon and missing-data behavior.
- Create bilingual navigation and low-literacy-friendly wireframes.
**Exit criteria:** versioned API contract and validated data dictionary.

## Phase 2 — Data acquisition and quality
- Obtain a public crop recommendation dataset and historical Kalimati wholesale price records.
- Record source, license/terms, retrieval date and transformation steps.
- Validate schema, units, duplicates, missing values and date coverage.
- Keep raw data separate from cleaned data; never commit private or unlicensed data.
**Exit criteria:** reproducible cleaning scripts, data-quality report and documented dataset provenance.

## Phase 3 — Crop recommendation model
- Train a stratified baseline and Random Forest Classifier.
- Evaluate on held-out data and 5-fold cross-validation.
- Report accuracy, precision, recall, F1 and confusion matrix.
- Return top-3 class probabilities with a clear note that probabilities are model scores, not calibrated guarantees.
**Exit criteria:** reproducible training, model artifact metadata and tests for feature order/input validation.

## Phase 4 — Vegetable price forecasting
- Build chronological lag/rolling/calendar features without future leakage.
- Use time-ordered train/validation/test partitions.
- Compare Random Forest Regressor against previous-day and seasonal-naive baselines.
- Report MAE/RMSE in NPR/kg; generate forecasts recursively only with explicitly documented logic.
**Exit criteria:** test metrics beat or transparently explain baseline performance; no random shuffle of time series.

## Phase 5 — Backend and persistence
- Implement FastAPI routes, Pydantic schemas, database models and migrations.
- Add authentication with password hashing and JWT only after core endpoints are tested.
- Add prediction/history endpoints and admin-protected CSV upload/retraining.
**Exit criteria:** API contract tests, validation and safe error handling.

## Phase 6 — Farmer frontend
- Build responsive React + Tailwind UI.
- Crop form and ranked result cards; vegetable history/forecast charts.
- English/Nepali labels, loading/error/empty states and accessible forms.
**Exit criteria:** end-to-end farmer workflow works on desktop and mobile layouts.

## Phase 7 — Admin, integration and quality
- Admin data upload, validation preview, model version/evaluation view.
- Integration, security and usability tests; test invalid and sparse datasets.
- Ensure retraining cannot replace a good model with a worse/invalid one.
**Exit criteria:** recorded test report, known limitations and rollback-safe model promotion.

## Phase 8 — Deployment and final submission
- Configure environment variables, production database option, deployment guide and backup procedure.
- Add screenshots, user guide, final report, demo script and presentation.
- Tag a reproducible release.
**Exit criteria:** clean setup from README, documented demo and final evaluation evidence.

## Working rules
1. One focused feature per commit; use conventional commit messages.
2. Never commit credentials, user data, large raw datasets or generated model binaries without review.
3. Do not claim model accuracy until evaluation is run on a held-out set.
4. Update this roadmap and CHANGELOG when a phase is actually completed.
