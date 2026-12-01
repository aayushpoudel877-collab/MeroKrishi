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

Validation code and a data quality report are included. Verify license terms and benchmark limitations before final submission. Expand the market dataset from its original source when permitted and available.

**Status:** Existing source data retained; a reproducible Kalimati cleaning/quarantine pipeline and source/rights catalog are added on the data-preparation branch. Run and review its generated quality report before treating the processed file as validated. Source-license review and broader/current data coverage remain.

## Phase 3 - Crop model

The training code includes a Decision Tree baseline, Random Forest, stratified 80/20 holdout, 5-fold CV on training data, macro precision/recall/F1, accuracy, confusion matrix and top-three class ranking.

**Status:** Pipeline and tests implemented. Run the full default training job, review metrics and document limitations before marking the model evaluated.

## Phase 4 - Price model

Train and evaluate a seven-day forecast for selected vegetables using lag and calendar features. Use chronological splits and compare with a previous-observation baseline. Avoid leakage.

**Status:** Not implemented.

## Phase 5 - Backend and database

Build the API, PostgreSQL schema/migrations, authentication, recommendation history and admin upload/evaluation tools.

**Status:** Health endpoint only; remaining backend modules are pending.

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
