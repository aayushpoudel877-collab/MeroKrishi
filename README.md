# MeroKrishi

MeroKrishi is an individual BIT final-year project for Nepali farmers. It combines crop recommendation from soil and weather inputs with historical wholesale vegetable prices from Kalimati, Kathmandu.

| Layer | Technology |
|---|---|
| Web interface | React, Vite, Chart.js |
| API | FastAPI |
| Database | PostgreSQL 16, SQLAlchemy, Alembic |
| Models | scikit-learn Random Forest for crop ranking; gradient boosting and a small neural network for price forecasts |

## Screenshots

| Market prices | Seven-day outlook |
|---|---|
| ![Daily market table](docs/screenshots/daily-market.png) | ![Seven-day price outlook](docs/screenshots/seven-day-outlook.png) |

| Crop advice | Soil check on a phone | Nepali on a phone |
|---|---|---|
| ![Crop advice with district weather](docs/screenshots/crop-advice.png) | ![Soil check](docs/screenshots/soil-check-mobile.png) | ![Nepali market page](docs/screenshots/nepali-mobile.png) |

The [user guide](docs/USER_GUIDE.md) explains each page.

## Farmer price outlook

The market page refreshes every minute and says how old the latest bulletin is. While the API is running it checks the Kalimati Market Committee bulletin at startup and every 30 minutes and imports its per-kilogram rows, skipping any with impossible prices. Prices are stored under the day that was requested. The printed Nepali date only has to be within a day of it, because from June 2027 the market's calendar and the `nepali-datetime` library differ by a day in some months. Each check fetches every day since the last stored bulletin, up to 30 days back, so a server that was off for a week catches up on its own. Days with no market are skipped. Big tomato (Nepali), dry onion (Indian), local carrot and local cabbage are stored under the English names of the 2013–2021 history so the series continue; a later correction in the bulletin replaces the stored price for that day. Install the current backend dependencies and allow outbound HTTPS to kalimatimarket.gov.np. Set `MEROKRISHI_MARKET_SYNC=0` for offline use. Gaps older than 30 days can be filled by CSV import.

A GitHub Actions job (`.github/workflows/daily-prices.yml`) runs every two hours during the day in Nepal and does nothing when the bulletin has not changed. On a new or corrected bulletin it updates `data/live/`: the prices, the next-day predictions, the seven-day outlook and the record of issued forecasts. `kalimati_daily.csv` holds the last six to seven months, so start-up does not get slower as the years of prices add up. Older rows move to `kalimati_older.csv`, which the site does not load. Every running copy of the site reads those files from GitHub `main` and falls back to its bundled copy when GitHub cannot be reached, so new prices appear without a redeploy. A server with a background loop checks every 30 minutes; the Vercel site checks on request, at most every 10 minutes. Run the job by hand with `python -m scripts.update_kalimati_daily` from `backend/` (one to two minutes).

The job needs no upkeep. It installs the exact library versions in `backend/constraints.txt`, and its data commits count as the repository activity that GitHub requires at least every 60 days to keep a schedule running. If no bulletin arrives for five days, it opens one GitHub issue assigned to the repository owner, and closes it when prices return.

The seven-day outlook gives each produce a most likely price, a range and the chance of a rise or fall above 2%. Its gradient-boosting models learn from the 2013–2021 archive and from the prices in `kalimati_older.csv`. They are tested on the prices in `kalimati_daily.csv`, which they never see in training. Through 22 December 2026, over 11,400 seven-day forecasts, the real price landed inside the range 81% of the time (the target is 80%). The single price missed by Rs 12.73/kg on average, against Rs 12.82 for repeating the last price: the two are level for the first two days, and from day three the model is ahead by less than 1%. Kalimati prices often stay flat, so the most likely price is often the current one; the range and the chances carry most of the information. See `backend/app/ml/outlook.py`.

The history chart shows next-day predictions from a second pair of models, gradient boosting and a small neural network, trained walk-forward on live prices. Over 98 market days they missed by Rs 4.90 and Rs 5.43, and repeating the last price by Rs 4.89. See `backend/app/ml/daily_ml.py`.

Choose Today, Yesterday or an earlier date to see observations and daily changes. Issued forecasts are matched by market, produce, grade and target date, using only forecasts generated before that day began in Nepal. Older forecast versions without grade metadata cannot be matched. The separately labeled baseline replays yesterday’s price after 30 observations. Signed-in users can screen a phone photo locally and follow a field squeeze test for a rough indication of workability.

## Run the local demo

Install Docker Desktop or Docker Engine with Compose V2. From the repository root, copy `.env.example` to `.env`, then replace the demo database password and JWT secret with private values. Use a JWT secret of at least 32 bytes. On the first build Docker installs dependencies, trains and verifies the crop model, runs the PostgreSQL migration, and imports the bundled historical prices.

```sh
docker compose -f compose.demo.yml up --build --wait
```

Open [the farmer dashboard](http://127.0.0.1:8000) or [the API docs](http://127.0.0.1:8000/api/v1/docs). Stop services with `docker compose -f compose.demo.yml down`. PostgreSQL keeps its data across restarts.

1. Register a farmer account and sign in.
2. Open **Crop advice** and choose your district to fill temperature, humidity and 30-day rainfall from [Open-Meteo](https://open-meteo.com) (free, no key; only the district centre is sent). A reading outside the range the model knows, such as winter rainfall, is explained and left empty. Add N, P, K and pH, or choose **Fill demo values**, then submit. The results also appear in **My history**.
3. Open **Market prices**, select a commodity, and inspect price dates and sources. The seven-day forecast is in the section above the price records.
4. Authorized administrator accounts can upload a validated CSV with source provenance. See the [deployment guide](docs/DEPLOYMENT.md) and [import contract](docs/PRICE_DATA_IMPORT.md).

## Run on Windows without Docker

Install Python 3.11+, Node.js 20+ and PostgreSQL 16 (for example `winget install PostgreSQL.PostgreSQL.16`). Then create the application role and database once, using the PostgreSQL superuser password chosen during installation:

```powershell
& "C:\Program Files\PostgreSQL\16\bin\psql.exe" -U postgres -h localhost -c "CREATE ROLE merokrishi LOGIN PASSWORD 'merokrishi';" -c "CREATE DATABASE merokrishi OWNER merokrishi;"
```

Copy `.env.example` to `.env`, set `MEROKRISHI_JWT_SECRET` to a random value of at least 32 bytes, and start everything from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1
```

The script creates `backend/.venv`, installs dependencies, applies migrations, trains the models on first run, imports the bundled prices, builds the React app and serves it with the API at http://127.0.0.1:8000. Pass `-Dev` to also install pytest and Ruff.

To run the PostgreSQL integration test locally, create a `merokrishi_test` database owned by `merokrishi`, then from `backend/` set `MEROKRISHI_DATABASE_URL` to that database and `MEROKRISHI_TEST_POSTGRES=1`, run `alembic upgrade head`, and run `python -m pytest -q`.

## What the results mean

- The crop model uses a 2,200-row benchmark with 22 classes. It reached 99.32% held-out benchmark accuracy. Crop scores are uncalibrated, and the model needs independent field validation in Nepal. See the [crop evaluation](backend/reports/crop_model_evaluation.md).
- Bundled historical prices cover four Kalimati commodity grades and end on 2021-05-13. Dates and prices are for Kathmandu wholesale observations. The selected persistence baseline carried the most recent observation forward and beat the Random Forest on validation MAE for all four grades. See the [price evaluation](backend/reports/price_model_evaluation.md) and [dataset provenance](data/README.md).
- The seven-day outlook and the next-day models are about level with repeating the last price on MAE. The outlook has a lower RMSE. See the [outlook evaluation](backend/reports/outlook_evaluation.md) for each day and produce.
- The dashboard labels historical forecast demonstrations explicitly. A current-mode request with stale source data returns an error.

## Development and submission

- [Deployment and verification](docs/DEPLOYMENT.md)
- [Architecture and database schema](docs/ARCHITECTURE.md)
- [Database tables and migrations](docs/DATABASE.md)
- [ML plan: features, splits and model selection](docs/ML_PLAN.md)
- [User stories](docs/USER_STORIES.md)
- [User guide](docs/USER_GUIDE.md)
- [Test report](docs/TEST_REPORT.md)
- [API contract](docs/API_CONTRACT.md)
- [Software requirements](docs/SRS.md)
- [Requirements traceability](docs/REQUIREMENTS_TRACEABILITY.md)
- [FYP guideline checklist](docs/FYP_GUIDELINE_CHECKLIST.md)
- [Submission draft](docs/FYP_REPORT_DRAFT.md)
- [Presentation draft](docs/FYP_PRESENTATION.md)

From `backend/`, install `requirements-dev.txt`, then run `ruff check .` and `python -m pytest -q`. From `frontend/`, run `npm test`. Reproduce model training with `python -m scripts.train_crop_model` and `python -m scripts.train_price_models`. Model metrics, provenance, desktop/mobile screenshots, and editable Word and PowerPoint drafts are available from the [GitHub Actions runs](https://github.com/aayushpoudel877-collab/MeroKrishi/actions?query=branch%3Afeature%2Ffyp-demo). For frontend development, run `npm install` and `npm run dev` from `frontend/` with the API running on port 8000.
