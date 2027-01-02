# Requirements traceability matrix

Source: project proposal, Tables 1.1, 1.3 and 1.4. Test files are in `backend/tests` unless a path is given. "Browser test" is `frontend/tests/demo-browser.cjs`.

| ID | Requirement | Priority | Code | Test evidence | Status |
|---|---|---|---|---|---|
| FR1 | Register, sign in, sign out | Must | `api/routes/auth.py`, `core/security.py` | `test_auth.py`, browser test | Done |
| FR2 | Seven checked inputs | Must | `schemas/crop.py`, `api/routes/crop.py`, `frontend/src/ranges.js` | `test_crop_api.py`, `frontend/tests/units.test.js` | Done |
| FR3 | Top three crops, saved with model version | Must | `ml/crop_model.py`, `ml/crop_service.py` | `test_crop_model.py`, `test_crop_service.py`, `test_crop_api.py` | Done |
| FR4 | Price history by produce, grade and date | Must | `api/routes/prices.py` | `test_price_api.py`, browser test | Done |
| FR5 | Next-day and seven-day forecasts with range and direction | Must | `ml/daily_ml.py`, `ml/outlook.py` | `test_daily_ml.py`, `test_outlook.py`, `test_market_sync.py` | Done |
| FR6 | Daily bulletin collection, correction and backfill | Must | `services/market_sync.py`, `scripts/update_kalimati_daily.py` | `test_market_sync.py` | Done |
| FR7 | Change since last market day, forecast beside real price | Must | `api/routes/prices.py`, `frontend/src/FarmChecks.jsx` | `test_price_api.py`, browser test | Done |
| FR8 | Own recommendation history only | Must | `api/routes/history.py` | `test_history_api.py` | Done |
| FR9 | English and Nepali | Should | `frontend/src/main.jsx`, `frontend/src/produce.js` | `frontend/tests/units.test.js`, browser test | Done |
| FR10 | Administrator CSV import | Should | `api/routes/admin.py`, `services/price_ingestion.py` | `test_price_ingestion.py`, `test_price_api.py`, browser test | Done |
| FR11 | Crop model evaluation view | Should | `api/routes/admin.py` | Browser test | Done |
| FR12 | Soil photo and squeeze test on the device | Should | `frontend/src/FarmChecks.jsx` | Browser test | Done |
| FR13 | District weather with manual override | Should | `frontend/src/weather.js`, `frontend/src/ranges.js` | `frontend/tests/units.test.js`, browser test | Done |

| ID | Quality | Evidence | Status |
|---|---|---|---|
| NFR1 | Performance | [Response times](TEST_REPORT.md#performance) | Met on the test computer |
| NFR2 | Security | `test_auth.py`, `test_history_api.py`, `test_price_api.py` | Tested |
| NFR3 | Usability | Browser test at desktop and 390 px mobile width | Farmer feedback still to be collected |
| NFR4 | Reliability | `test_price_ingestion.py`, `test_market_sync.py` | Tested |
| NFR5 | Maintainability | CI, migrations, training scripts | In place |

## Objectives

| Objective | Measure | Evidence |
|---|---|---|
| 1 Crop model | Accuracy, macro precision, recall and F1 against a Decision Tree | [Crop evaluation](../backend/reports/crop_model_evaluation.md) |
| 2 Price forecasts | MAE, RMSE and range coverage against the last price | [Outlook evaluation](../backend/reports/outlook_evaluation.md), [first price study](../backend/reports/price_model_evaluation.md) |
| 3 Daily collection | Nepali dates and digits, corrections and missing days | `test_market_sync.py` |
| 4 API and database | Hashed passwords, role checks, data isolation | `test_auth.py`, `test_history_api.py`, `test_postgres_integration.py` |
| 5 Interface | Desktop and mobile, two languages | Browser test, [screenshots](screenshots) |
| 6 Testing and deployment | Unit, integration and system tests, local deployment | [Test report](TEST_REPORT.md), [deployment guide](DEPLOYMENT.md) |

Out of scope: native mobile apps, disease detection, soil or weather sensors, laboratory soil analysis, yield prediction, and buying or selling.
