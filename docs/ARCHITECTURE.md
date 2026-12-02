# Architecture

MeroKrishi will be a web app with a React frontend, FastAPI backend and PostgreSQL database.

## Main parts

- **Frontend:** React and Tailwind CSS for the pages; Chart.js for price charts.
- **API:** FastAPI handles login, input validation, recommendations, price data and admin actions.
- **Crop model:** a Random Forest classifier that ranks suitable crop labels from soil and weather values.
- **Price model:** a Random Forest regressor that forecasts selected vegetable prices.
- **Database:** PostgreSQL stores users, recommendation history, price records and model evaluation details.
- **Training scripts:** clean the source data, build features, train models and save evaluation results.

## Farmer flow

1. The farmer enters soil and weather values or chooses a vegetable.
2. The frontend sends the request to the API.
3. The API checks the input and whether the required data/model is available.
4. The relevant service returns crop suggestions or price estimates.
5. Signed-in farmers can save and view their recommendation history.

If the model or data is unavailable, the app should explain that instead of making up a result.

## Admin flow

An admin uploads a price CSV. The backend checks its columns and rows before importing it. Model retraining creates a candidate model and evaluation report. A separate step checks whether that model can become active, so a failed or worse model does not silently replace the current one.

## Notes

- Training and prediction must use the same feature names, order, units and transformations.
- Price tests must use later dates than the training data.
- Model scores are estimates, not guarantees.
- Weather lookup by location is optional. Manual weather input remains available.
- Secrets stay outside the repository, and admin routes require authorization.
- PostgreSQL is the planned database because the FYP guideline lists it as recommended. SQLite will not be used for the web application's main database.

## Planned folders

```text
backend/
  app/
    api/
    core/
    db/
    schemas/
    services/
    ml/
    main.py
  tests/
frontend/
  src/
    components/
    features/
    pages/
    services/
    i18n/
data/
  raw/        # local source files; ignored by Git
  processed/  # generated files; ignored by Git
```

Most of the frontend and backend modules still need to be built.
