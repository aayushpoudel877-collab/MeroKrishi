# MeroKrishi presentation draft

## 1 · Project

- MeroKrishi: crop recommendation and Kalimati wholesale price forecasts
- [Student name and LCID] · Bachelor (Honours) of Information Technology
- [Supervisor and presentation date]

## 2 · Problem and objectives

- Rank crops using soil and weather inputs.
- Show market prices alongside their dates, source and commodity grade.
- Evaluate model performance against simple baselines and demonstrate the system through a working web application.

## 3 · Design

- React dashboard, FastAPI service and PostgreSQL database.
- Visitor, farmer and administrator workflows.
- Show the architecture and ERD from `docs/ARCHITECTURE.md`.

## 4 · Crop evaluation

- 2,200 benchmark rows, 22 classes and seven numeric inputs.
- Stratified 80/20 holdout and five-fold cross-validation within the training portion.
- Held-out accuracy was 99.32% for Random Forest and 97.95% for Decision Tree.
- Field performance in Nepal still needs independent validation.

## 5 · Price evaluation

- Four selected Kalimati commodity grades from 2013 to 2021.
- Chronological validation favored persistence on MAE for all four grades.
- Show model comparison from `backend/reports/price_model_evaluation.md` and the seven-horizon persistence metrics from the CI artifact.

## 6 · Live demo

- Register and submit the demonstration crop inputs.
- Open saved recommendations. Switch to Nepali on a mobile viewport.
- Select a Kalimati series and show the historical forecast with its original dates.
- Show the administrator upload contract and crop benchmark evaluation.

## 7 · Testing and deployment

- Show the Docker services, readiness endpoint, backend checks and Chromium screenshots.
- Insert the actual verified test run URLs and counts.
- Explain how to rebuild the crop artifact and import verified prices.

## 8 · Limitations and next work

- Obtain rights-cleared recent market observations and independent Nepal farm data.
- Add supervised model promotion and account recovery before wider deployment.
- Questions and demonstration.
