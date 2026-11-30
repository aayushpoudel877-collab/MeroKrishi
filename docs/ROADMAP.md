# Roadmap

This is the order I plan to follow. Each phase should be implemented and tested before I call it finished. The project must meet the uploaded BIT FYP guideline; see the [guideline checklist](FYP_GUIDELINE_CHECKLIST.md).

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
Build the planned API, PostgreSQL storage, login, recommendation history and admin tools. Create the ERD and schema. Validate requests and uploaded CSV files. Keep model retraining separate from activating a new model.

**Done when:** endpoint, database and access-control tests pass.

## Phase 6 - Frontend
Build the React pages for crop inputs, recommendations, price history and forecasts. Add login, history and English/Nepali labels. Show useful loading, error and empty states.

**Done when:** the main farmer flows work with the API on desktop and mobile-sized screens.

## Phase 7 - Integration and deployment
Connect the frontend, API, PostgreSQL and models. Test normal use, invalid inputs, missing data and access restrictions. Deploy to a cloud service or local server and record the setup.

**Done when:** all Must requirements pass and the deployed system can be set up again from the documented instructions.

## Phase 8 - FYP documentation and final release
Prepare the SRS, UML/DFD/ERD, model training and evaluation report, test report, user/deployment guide, APA final report and presentation slides. Add screenshots and measured results to the README/report. Follow the chapter structure and formatting in the guideline checklist.

**Done when:** the report and presentation reflect the working system, actual test results and known limitations.

## GitHub routine
- Work on feature branches and merge reviewed changes into main.
- Aim for at least 3–5 meaningful commits each week, as required by the guideline.
- Keep commits focused and use clear messages.
- Invite the supervisor as a collaborator.
- Don't report a feature as finished before it works.
- Don't publish model scores until they have been measured.
- Keep the agreed project scope unless a change is approved.
