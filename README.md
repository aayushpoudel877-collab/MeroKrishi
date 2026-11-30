# AgroSathi — Crop Recommendation & Vegetable Price Forecasting

A web-based agricultural decision-support system for Nepali farmers, based on the submitted final-year project proposal.

## Project features (planned)

- **Crop recommendation:** rank up to three crops using N, P, K, soil pH, temperature, humidity and rainfall.
- **Vegetable price forecasting:** historical Kalimati wholesale prices and a 7-day forecast for selected vegetables.
- **Farmer functions:** secure account access, recommendation history and English/Nepali interface labels.
- **Admin functions:** CSV price-data upload, statistics, model retraining and evaluation-score viewing.

Predictions are estimates, not guarantees. The system does not replace agricultural expert advice.

## Planned technology

- Frontend: React, Tailwind CSS, Chart.js
- API: Python, FastAPI
- Database: SQLite (academic prototype)
- ML: pandas, NumPy, scikit-learn (Random Forest Classifier and Regressor)
- Tests: pytest, HTTPX/TestClient

## Repository status

The repository contains the initial foundation and corrected Phase 1 requirements/design documentation. ML models, database features, complete API and frontend are not yet implemented. A phase is complete only when its exit criteria and tests are satisfied.

## Backend quick start

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health endpoint: `GET /api/v1/health`

## Documentation

- [Roadmap](docs/ROADMAP.md)
- [Phase 1 review and correction log](docs/PHASE1_REVIEW.md)
- [Requirements traceability matrix](docs/REQUIREMENTS_TRACEABILITY.md)
- [User stories and acceptance criteria](docs/USER_STORIES.md)
- [Architecture and data flow](docs/ARCHITECTURE.md)
- [API contract](docs/API_CONTRACT.md)
- [Data dictionary and provenance requirements](docs/DATA_DICTIONARY.md)
- [ML plan and evaluation](docs/ML_PLAN.md)
- [Contribution guidelines](CONTRIBUTING.md)

## Academic scope

The proposal excludes a native mobile app, image-based plant disease detection, IoT soil sensors, satellite data, marketplace/order/payment features and forecasting all agricultural commodities. Optional location-based weather fetching (FR10) must not block manual weather input.
