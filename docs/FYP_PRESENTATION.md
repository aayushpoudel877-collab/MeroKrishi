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

- Seven-day outlook: gradient boosting, tested on recent prices the models never saw.
- Day 7: MAE Rs 12.48 against Rs 12.53 for the last price; RMSE 40.26 against 42.17.
- 81% of real prices fell inside the 80% range.
- The first study on four grades (2013 to 2021) favored persistence over Random Forest.

## 6 · Live demo

- Show today's prices, yesterday's prices and the forecast comparison.
- Choose a produce and explain its seven-day range.
- Register, choose a district, enter soil values and get three crops.
- Open saved recommendations. Switch to Nepali on a mobile viewport.
- Show the administrator import and the crop evaluation.

## 7 · Testing and deployment

- Show the results in `docs/TEST_REPORT.md` and the GitHub Actions page.
- Explain how to start the system with Docker or `run-local.ps1`.

## 8 · Limitations and next work

- Test the crop model with field data from Nepal, and add vegetables to it.
- Add account recovery before wider use.
- Questions and demonstration.
