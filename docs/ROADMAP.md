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

Validation code and a data quality report are included. The yearbook data is supplementary context, not plot-level model labels. Verify license terms and benchmark limitations before final submission. The Kalimati daily market history remains historical and ends on 2021-05-13.

**Status:** Data acquisition, validation, provenance and supplementary national agriculture statistics are in place. Current market-price coverage and source-rights review remain open.

## Phase 3 - Crop model

The training code includes a Decision Tree baseline, Random Forest, stratified 80/20 holdout, 5-fold CV on training data, macro precision/recall/F1, accuracy, confusion matrix and top-three class ranking.

**Status:** Pipeline and tests implemented. Run the full default training job, review metrics and document limitations before marking the model evaluated.

## Phase 4 - Price model

Train and evaluate a seven-day forecast for selected vegetables using lag and calendar features. Use chronological splits and compare with a previous-observation baseline. Avoid leakage.

**Status:** Model pipeline, chronological one-step backtest, recursive seven-day inference, training command and tests implemented. Run the full training command and review model-vs-baseline metrics before accepting forecast quality. The available price data is historical through 2021-05-13.

## Phase 5 - Backend and database

Build the API, PostgreSQL schema/migrations, authentication, recommendation history and admin upload/evaluation tools.

**Status:** PostgreSQL foundation merged in PR #12 and authentication merged in PR #13. The crop recommendation endpoint is implemented on `feature/crop-recommendation-api`: validated soil/weather input, verified trained artifact, top-three model ranking, persisted farmer request and model provenance. Recommendation history retrieval, email ownership verification, password reset, CSV ingestion and price APIs remain pending. Model evaluation quality must still be reviewed; API availability does not certify agronomic accuracy.

## Phase 6 - Frontend

Build React pages for crop inputs, results, price history/forecast, login, history and admin. Add English/Nepali labels and useful loading/error states.

**Status:** Not implemented.

## Phase 7 - Integration and deployment

Connect the UI, API, database and models. Test authorization, invalid inputs, missing data and performance. Deploy and document setup.

**Status:** Not implemented.

## Phase 8 - FYP documentation and final release

Prepare SRS, UML/DFD/ERD, model report, test report, user/deployment guide, APA final report and presentation. Use actual measured results and known limitations.

**Status:** Pending.

## GitHub routine

- Use focused branches and PRs.
- Keep commits meaningful and reviewable.
- Invite the supervisor as collaborator.
- Do not claim a feature, dataset, metric or test is complete without evidence.
- Keep the approved scope; no mobile app, disease detection, IoT, satellite, marketplace or payment features.
