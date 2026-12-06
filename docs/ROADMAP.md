# Roadmap

Work through each phase in order. A phase is complete only when its evidence exists and checks pass. The project must follow the [BIT FYP guideline checklist](FYP_GUIDELINE_CHECKLIST.md).

## Phase 0 - Project setup

Backend entry point, health endpoint and CI quality workflow.

**Status:** Complete.

## Phase 1 - Requirements and design

Requirements FR1-FR10 and NFR1-NFR6, user stories, API paths, access roles, data fields, architecture and scope control were reviewed and merged.

**Status:** Documentation baseline complete. Update only when the proposal or supervisor approves a change.

## Phase 2 - Data

Committed source-based CSVs:
- Crop recommendation benchmark: 2,200 rows, 22 classes.
- Kalimati historical wholesale prices: 10,734 records, four commodity grades, 2013–2021.
- Supplementary Nepal agriculture yearbook observations: 5,860 records through FY 2024/25, with source/page and geographic-level metadata.
- Full Kalimati source mirror: 197,161 records in 20 source parts.

Validation code, provenance notes and a data quality report are included. The yearbook data is supplementary context, not plot-level model labels. Verify license terms and benchmark limitations before final submission. The selected Kalimati daily price extract ends on 2021-05-13; it is not a current market feed.

**Status:** Data acquisition, validation, provenance and supplementary national agriculture statistics are in place. Current market-price coverage and source-rights review remain open.

## Phase 3 - Crop model

The training code includes a Decision Tree baseline, Random Forest, stratified 80/20 holdout, 5-fold CV on training data, macro precision/recall/F1, accuracy, confusion matrix and top-three class ranking. CI trains the default crop model, verifies the generated artifact manifest and checksum, and uploads the crop metrics/manifest for review.

**Status:** Training pipeline, artifact validation and API integration are implemented and CI-tested. Measured benchmark results are recorded in `backend/reports/crop_model_evaluation.md`. Agronomic validity is not established: the benchmark is not verified Nepal farm-level data, and the class scores are uncalibrated. Model-domain validation and independent local evaluation remain open.

## Phase 4 - Price model

Train and evaluate selected vegetables using lag and calendar features, chronological splits and a previous-observation baseline. Forecasting is recursive for up to seven future calendar days.

**Status:** Model pipeline, chronological one-step backtest, recursive seven-day inference, training command and tests are implemented. CI executes the multi-commodity training script. The pipeline selects Random Forest only when it beats the persistence baseline on validation; otherwise it selects the baseline. The current evaluation selected the persistence baseline for all four grades. Training now reports calendar-day rolling-origin error for the serving persistence baseline, with separate counts, MAE and RMSE for horizons 1–7. The committed selected price history ends on 2021-05-13.

## Phase 5 Backend and database

The FYP demo branch brings together PostgreSQL, authentication with token revocation, saved crop advice, guarded forecasts and administrator CSV imports. Account verification, password recovery and administrator training and model promotion remain open.

## Phase 6 Frontend

The responsive React dashboard provides English and Nepali navigation, registration, sign-in, crop inputs, saved recommendations, Kalimati price charts and administration. Backend validation messages and source commodity names remain in their original language.

## Phase 7 Integration and deployment

The local Compose deployment builds the frontend, trains and verifies the crop model, migrates PostgreSQL and imports the bundled price series. The deployment smoke test checks the built dashboard and core HTTP flows. A public release requires recent verified data and a hosting environment.

## Phase 8 FYP documentation and final release

See the [report draft](FYP_REPORT_DRAFT.md), [deployment guide](DEPLOYMENT.md), [architecture and ERD](ARCHITECTURE.md), and [guideline checklist](FYP_GUIDELINE_CHECKLIST.md). Final institutional forms and sign-off, submission formatting, project presentation and independent local model validation remain open.
