# Roadmap

This is the planned order of work. A phase is finished when its main work is implemented and tested, not just when the documents are written.

## Phase 0 - Project setup
Set up the repository, backend entry point and test workflow. Keep credentials, local datasets and generated model files out of Git.

**Done when:** the backend can be installed and its health check passes.

## Phase 1 - Requirements and design
Record the proposal's scope and FR1-FR10/NFR requirements. Connect requirements to user stories and tests. Agree on API paths, data fields, units and validation. Keep location-based weather lookup optional.

**Done when:** the requirements match the proposal and each Must requirement has a clear way to test it.

## Phase 2 - Data
Get the crop dataset and Kalimati price records. Check their source, license, units and coverage. Write scripts to clean the data and report missing values, duplicates and unusual records.

**Done when:** the source details and data-quality report are available, and the processed data can be recreated.

## Phase 3 - Crop model
Train a Random Forest classifier using N, P, K, pH, temperature, humidity and rainfall. Use a stratified 80/20 split and 5-fold cross-validation on the training set. Compare it with a Decision Tree and report accuracy, precision, recall, F1 and the confusion matrix.

**Done when:** training is repeatable and the held-out results and model details are recorded.

## Phase 4 - Price model
Build a seven-day forecast for the selected vegetables. Use past prices and calendar features. Keep the test period later than the training period and compare results with a previous-day-price baseline.

**Done when:** the forecast can be reproduced and MAE/RMSE are reported in NPR/kg.

## Phase 5 - Backend and database
Build the planned API, SQLite storage, login, recommendation history and admin tools. Validate requests and uploaded CSV files. Keep model retraining separate from activating a new model.

**Done when:** endpoint, database and access-control tests pass.

## Phase 6 - Frontend
Build the React pages for crop inputs, recommendations, price history and forecasts. Add login, history and English/Nepali labels. Show useful loading, error and empty states.

**Done when:** the main farmer flows work with the API on desktop and mobile-sized screens.

## Phase 7 - Integration
Connect the frontend, API, database and models. Test normal use, invalid inputs, missing data and access restrictions. Record issues and fixes.

**Done when:** all Must requirements pass and remaining limitations are written down.

## Phase 8 - Final release
Document setup and deployment. Prepare the user guide, demo, report and presentation. Tag a version that can be set up again from a clean environment.

## Working rules
- Keep commits focused and use clear messages.
- Don't report a feature as finished before it works.
- Don't publish model scores until they have been measured.
- Keep the agreed project scope unless a change is approved.
