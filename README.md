# AgroSathi - FYP

AgroSathi is an individual final-year project to help Nepali farmers explore crop suggestions and vegetable market prices.

## Planned features

- Suggest up to three crops from soil and weather details.
- Show past wholesale prices for selected vegetables.
- Forecast prices for the next seven days when enough data is available.
- Let farmers save recommendations and use the site in English or Nepali.
- Give an admin a way to upload price data and review model results.

The recommendations and forecasts are estimates. They are not a guarantee of crop success or future prices.

## Tools

React, Tailwind CSS, Chart.js, FastAPI, PostgreSQL and scikit-learn.

## Current status

The repository has the project setup, a FastAPI health endpoint, backend tests and requirements/design notes. The crop model, price model, PostgreSQL database, frontend, authentication, deployment and complete documentation are not implemented yet.

## Run the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

- Windows: `.venv\\Scripts\\activate`
- macOS/Linux: `source .venv/bin/activate`

Then install and run:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health check: `GET /api/v1/health`

## Project notes

- [Roadmap](docs/ROADMAP.md)
- [FYP guideline checklist](docs/FYP_GUIDELINE_CHECKLIST.md)
- [Phase 1 review](docs/PHASE1_REVIEW.md)
- [Requirements](docs/REQUIREMENTS_TRACEABILITY.md)
- [User stories](docs/USER_STORIES.md)
- [Architecture](docs/ARCHITECTURE.md)
- [API plan](docs/API_CONTRACT.md)
- [Data notes](docs/DATA_DICTIONARY.md)
- [ML plan](docs/ML_PLAN.md)

The project does not include a mobile app, disease detection, IoT sensors, satellite data or marketplace/payment features. Location-based weather lookup is optional; farmers should still be able to enter weather values themselves.
