# AgroSathi

AgroSathi is an individual final-year project to help Nepali farmers explore crop suggestions and vegetable market prices.

## Planned features

- Suggest up to three crops from soil and weather details.
- Show historical wholesale prices for selected vegetables.
- Forecast prices for the next seven days when enough data is available.
- Let farmers save recommendations and use the site in English or Nepali.
- Let an administrator upload price data and review model results.

Recommendations and forecasts are estimates, not guarantees of crop success or future prices.

## Technology

- Frontend: React, Tailwind CSS and Chart.js
- Backend: FastAPI
- Database: PostgreSQL
- Machine learning: scikit-learn

## Current status

The repository contains project documentation, a FastAPI health endpoint and backend tests. The crop and price models, PostgreSQL integration, frontend, authentication and deployment are not implemented yet.

## Run the backend

From the repository root:

```bash
cd backend
python -m venv .venv
```

Activate the environment:

- Windows: `.venv\\Scripts\\activate`
- macOS/Linux: `source .venv/bin/activate`

Install runtime dependencies and start the API:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health check: `GET /api/v1/health`

API documentation: `http://127.0.0.1:8000/api/v1/docs`

## Run backend checks

Install development dependencies:

```bash
pip install -r requirements-dev.txt
ruff check .
python -m pytest -q
```

Run these commands from `backend/`.

## Project documents

- [Roadmap](docs/ROADMAP.md)
- [FYP guideline checklist](docs/FYP_GUIDELINE_CHECKLIST.md)
- [Phase 1 review](docs/PHASE1_REVIEW.md)
- [Requirements](docs/REQUIREMENTS_TRACEABILITY.md)
- [User stories](docs/USER_STORIES.md)
- [Architecture](docs/ARCHITECTURE.md)
- [API plan](docs/API_CONTRACT.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [ML plan](docs/ML_PLAN.md)

## Scope

The project does not include a native mobile app, disease detection, IoT sensors, satellite data or marketplace/payment features. Location-based weather lookup is optional; manual weather entry must remain available.
