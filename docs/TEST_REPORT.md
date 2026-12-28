# Test report

Date: 28 December 2026. Branch: `docs/complete-fyp-requirements`. Every push also runs these tests on [GitHub Actions](https://github.com/aayushpoudel877-collab/MeroKrishi/actions).

## Summary

| Level | What it covers | Result |
|---|---|---|
| Backend unit and API tests | Models, price import, bulletins, accounts, routes | 138 passed |
| PostgreSQL integration | Migrated schema, accounts kept after a restart | 2 passed |
| Frontend unit tests | Weather readings, input ranges, produce names | 7 passed |
| HTTP smoke test | Built site, database, prices, forecasts, sign-in, crop advice, history | Passed |
| Browser test | Main journeys at desktop and 390 px mobile width | Passed |
| Lint | Ruff on the backend | No issues |

Test computer: AMD Ryzen 7 5700U, 14 GB usable memory, Windows 11, Python 3.11.9, PostgreSQL 16, Microsoft Edge. The PostgreSQL, smoke and browser tests used a separate test database.

## Test cases

| ID | Requirement | Test | Expected | Result |
|---|---|---|---|---|
| TC1 | FR1 | Register, sign in, sign out, reuse the old token | The old token is refused | Pass |
| TC2 | FR1 | Ask for the administrator role while registering | A farmer account is created | Pass |
| TC3 | FR2 | Submit a missing, infinite or out-of-range value | HTTP 422 and nothing saved | Pass |
| TC4 | FR3 | Submit valid values | Three ranked crops, saved with the model version | Pass |
| TC5 | FR4 | Filter prices to dates without records | A clear empty message | Pass |
| TC6 | FR5 | Change later prices, then rebuild earlier inputs | Earlier inputs do not change | Pass |
| TC7 | FR5 | Open the outlook | Seven dates, with each price inside its range | Pass |
| TC8 | FR6 | Read bulletins with Nepali dates, wrong rows and corrections | Correct dates, bad rows skipped, corrections replace old prices | Pass |
| TC9 | FR7 | Choose yesterday and an earlier date | That day's prices and changes | Pass |
| TC10 | FR8 | Read another farmer's history | Only the signed-in farmer's records | Pass |
| TC11 | FR9 | Switch to Nepali on a phone-sized screen | Nepali headings, no sideways scrolling | Pass |
| TC12 | FR10 | Import a CSV with a bad or conflicting row, or as a farmer | The whole file is rejected; HTTP 403 for a farmer | Pass |
| TC13 | FR11 | Open the evaluation as an administrator | Random Forest and Decision Tree accuracy | Pass |
| TC14 | FR12 | Upload dark, green and bare-soil photos | The first two are rejected; the third leads to the squeeze test | Pass |
| TC15 | FR13 | Choose a district in the dry season | The low rainfall is explained and its box left empty | Pass |

## Performance

`python -m scripts.measure_latency` sent each request 30 times, one after another, to a local server. The target is about three seconds.

| Request | First (ms) | Median (ms) | Slowest (ms) |
|---|---:|---:|---:|
| Crop recommendation | 64 | 71 | 103 |
| Next-day and seven-day forecasts | 10 | 25 | 33 |
| Daily market table | 89 | 79 | 154 |
| Recommendation history | 26 | 14 | 36 |

The server was already warm, because the smoke test had just run. The times do not include internet delay or several users at once.

## Model results

| Model | Result | Report |
|---|---|---|
| Crop Random Forest | Macro F1 99.32%, Decision Tree 97.94%, on 440 benchmark rows | [Crop evaluation](../backend/reports/crop_model_evaluation.md) |
| Seven-day outlook, day 7 | MAE Rs 12.48 and RMSE Rs 40.26 per kg. Last price: 12.53 and 42.17. Inside the range: 81.0% | [Outlook evaluation](../backend/reports/outlook_evaluation.md) |
| Next-day gradient boosting | MAE Rs 4.72 and RMSE Rs 28.40 per kg. Last price: 4.71 and 28.51 | [Outlook evaluation](../backend/reports/outlook_evaluation.md) |

The price models are about level with the last price on MAE. At day 7 the outlook has the lower MAE for 49 of 108 kinds of produce. Its RMSE is lower on all seven days, so it makes fewer very large errors.

## Defects found and fixed

| Defect | Effect | Fix | Test |
|---|---|---|---|
| Winter rainfall filled in by the district lookup was below the model's range | Crop advice was refused with a technical message in English only | The form explains the reading in both languages, leaves the box empty and shows each accepted range | Frontend unit tests, browser test |
| The price outlook had no RMSE | An error measure promised in the proposal was missing | RMSE is calculated with MAE and reported for each day and produce | `test_outlook.py` |

Earlier defects are listed in the [changelog](../CHANGELOG.md).

## Not tested

- Many users at the same time, and response times over the internet.
- Safari and Firefox.
- Crop accuracy on Nepali farms.
- Usability with farmers. Record who took part, the tasks and the results before the final report.

## Run the tests again

```sh
cd backend
ruff check .
python -m pytest -q
python -m scripts.evaluate_outlook
cd ../frontend
npm test
```

The [README](../README.md) explains the PostgreSQL test. CI runs the smoke and browser tests with Docker.
