# MeroKrishi

**Project title:** MeroKrishi: A Web-Based Crop Recommendation and Vegetable Price Forecasting System for Nepali Farmers Using Machine Learning.

MeroKrishi is an individual final-year project designed to help Nepali farmers explore suitable crops and understand vegetable wholesale price trends.

## What is in the repository now

- FastAPI health endpoint, farmer authentication API and authenticated crop recommendation API.
- Complete 2,200-row crop recommendation benchmark CSV.
- Complete 197,161-record Kalimati source mirror archive, stored in 20 CSV parts and reconstructible as one CSV.
- A 10,734-row historical price extract for four commodity grades.
- Dataset validation and a reproducible Random Forest crop training/evaluation pipeline.
- Automated backend tests and Ruff checks.

The crop benchmark is not verified Nepal-specific field data. Kalimati prices are historical wholesale observations from one Kathmandu market, not retail prices or a live feed.

## Planned system

- React, Tailwind CSS and Chart.js frontend.
- FastAPI backend and PostgreSQL database.
- Top-three crop recommendations using soil and weather inputs.
- Seven-day vegetable price forecasting.
- Farmer accounts/history, English/Nepali interface and admin data/model tools.

The price forecasting model and PostgreSQL integration are implemented. Authentication and the first persisted crop recommendation endpoint are implemented. Email ownership verification, password reset, recommendation history retrieval, price APIs, frontend and deployment remain pending. CI now executes the default crop training/artifact-verification pipeline and trains price models for all four selected Kalimati commodity grades. Crop and price evaluation metrics plus crop model provenance are saved as downloadable GitHub Actions artifacts; they still require a model-quality review before any performance claim or production use.

## Technology

- Frontend: React, Tailwind CSS and Chart.js
- Backend: FastAPI
- Database: PostgreSQL
- ML: scikit-learn

## Start the local PostgreSQL database

Copy `.env.example` to `.env`, then start the local database from the repository root:

```bash
docker compose up -d postgres
```

Wait for the PostgreSQL health check to pass. The example credentials are for local development only.

## Run the backend

From the repository root:

```bash
cd backend
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\\Scripts\\Activate.ps1` (run from `backend/`; use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` only if PowerShell blocks the activation script)
- Windows Command Prompt: `.venv\\Scripts\\activate.bat`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies, apply database migrations, train the crop model artifact, and run the API:

```bash
pip install -r requirements-dev.txt
alembic upgrade head
python -m scripts.train_crop_model
uvicorn app.main:app --reload
```

Health check: `GET /api/v1/health` (liveness) and `GET /api/v1/health/ready` (database readiness).

Authentication endpoints: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, and `GET /api/v1/auth/me`. See [authentication guide](docs/AUTHENTICATION.md).

Crop recommendation: authenticated farmers can submit soil and weather measurements to `POST /api/v1/crop/recommendations`. See [crop recommendation guide](docs/CROP_RECOMMENDATIONS.md).

API documentation: `http://127.0.0.1:8000/api/v1/docs`

## Rebuild and validate data

Run from `backend/`:

```bash
python -m scripts.merge_kalimati_parts
python -m app.ml.datasets
python -m pytest -q
```

## Train the crop model

From `backend/`:

```bash
python -m scripts.train_crop_model
```

The training command writes the model, evaluation JSON and checksummed manifest to `backend/artifacts/`. The API verifies the manifest, dataset hash, artifact checksum, feature order and observed training-domain ranges before loading the model. Generated artifacts are not committed; retrain after cloning before using the crop recommendation endpoint. The evaluation uses a stratified 80/20 holdout, 5-fold cross-validation on the training portion, and a Decision Tree baseline.

## Run checks

From `backend/`:

```bash
ruff check .
python -m pytest -q
```

## Data and project documents

- [Dataset provenance and limitations](data/README.md)
- [Data sources and access notes](data/RESOURCE_CATALOG.md)
- [Data and model preparation notes](docs/ML_DATA_AND_TRAINING_PLAN.md)
- [Contribution guide](CONTRIBUTING.md)
- [Data quality report](backend/reports/data_quality_report.md)\n- [Crop model evaluation report](backend/reports/crop_model_evaluation.md)\n- [Price model evaluation report](backend/reports/price_model_evaluation.md)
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

No native mobile app, disease detection, IoT, satellite data, marketplace or payment features. Location-based weather lookup is optional; manual weather entry must remain available.
