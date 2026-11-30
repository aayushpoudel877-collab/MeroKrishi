# AgroSathi — Crop Recommendation & Vegetable Price Forecasting

A web-based agricultural decision-support system for Nepali farmers. It combines:

- **Crop recommendation:** ranks the top three crops from N, P, K, soil pH, temperature, humidity and rainfall.
- **Vegetable price forecasting:** displays historical wholesale prices and a short-term (7-day) forecast for selected vegetables.
- **Farmer tools:** accounts, recommendation history, English/Nepali UI labels.
- **Administration:** CSV price-data upload, dataset checks, model evaluation and retraining.

> Predictions are decision-support estimates, not guarantees. Model quality depends on the representativeness and quality of the data.

## Planned stack

- Frontend: React, Tailwind CSS, Chart.js
- API: Python, FastAPI, Pydantic
- Storage: SQLite for the academic prototype
- ML: pandas, NumPy, scikit-learn (Random Forest Classifier and Regressor)
- Testing: pytest, HTTPX/TestClient

## Repository status

This repository is being established from the final-year project proposal. The roadmap documents the intended phases; features should be marked complete only after implementation and tests.

## Development quick start

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API health check: `GET /api/v1/health`

### Frontend

The React frontend will be scaffolded in a later phase after the API contract and data models are stable.

## Project documentation

- [Phased roadmap](docs/ROADMAP.md)
- [Architecture and data flow](docs/ARCHITECTURE.md)
- [Dataset and ML evaluation plan](docs/ML_PLAN.md)
- [API contract](docs/API_CONTRACT.md)

## Academic scope

This implementation follows the proposal: crop recommendation using soil/weather inputs and next-week vegetable price forecasting, with an admin workflow for price CSV uploads and model retraining. Image disease detection, IoT sensors, marketplace/payment functions and a native mobile app are out of scope.
