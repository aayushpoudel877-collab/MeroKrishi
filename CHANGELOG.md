# Changelog

## Unreleased

- Explain a district weather reading that the crop model cannot use, such as winter rainfall, and show the accepted range of every input. Crop advice was refused in the dry season without a clear reason.
- Report RMSE as well as MAE for the seven-day outlook, and add an evaluation report by day and by produce.
- Add frontend unit tests, a response-time check, a test report, a user guide and README screenshots.
- Bring the specifications, diagrams and API contract in line with the 13 requirements of the project proposal.
- Read bulletins from the month of Falgun. The market spells it "फाल्गुण", which would have stopped the daily job in February 2027.
- Store prices under the requested day, because the market's Nepali calendar differs from ours by a day in some months from June 2027.
- Skip mistyped rows in a bulletin. One of them would have made the site refuse the whole price file.
- Keep about six months of prices in the file the site loads. Older ones move to `data/live/kalimati_older.csv`, and the seven-day models learn from them.
- Open a GitHub issue when no bulletin arrives for five days, and hide a forecast once all its days have passed.
- Pin the library versions of the daily job.
- Add English names for ten more kinds of produce, and correct "गान्टे मूला" from kohlrabi to turnip.
- Read prices, predictions and forecasts from GitHub at run time, so the public site stays current without a redeploy. It previously served an empty database.
- Replace the seven-day forecast that repeated the last price with a trained model that gives a price, a range and rise/fall chances, scored on unseen 2026 prices.
- Collect prices every two hours in the day instead of once, because GitHub ran the single noon job hours late.
- Add administrator-only Kalimati CSV ingestion with strict schema, unit/date/decimal validation, source checksums, idempotent imports, conflict rejection and audit logging.
- Add database-backed vegetable/grade discovery and paginated historical price APIs.
- Add persisted recursive price forecast runs and points using the currently selected previous-observation baseline.
- Refuse price forecasts when the latest observation is more than 30 days old; committed Kalimati daily history ends in 2021 and must not be represented as current.
- Add tests for malformed uploads, duplicate/conflicting records, role enforcement, price history and stale forecast protection.
- Add an exact normalized CSV upload contract and update API/roadmap documentation.
- Add an authenticated, owner-scoped and paginated crop recommendation history endpoint.
- Add isolated API tests for authentication, farmer data isolation, newest-first ordering and pagination.
- Reject NaN and infinite crop recommendation inputs.
- Select the price forecasting serving model using validation-only comparison with a persistence baseline; use the baseline when the Random Forest does not beat it.
- Record per-feature training-domain ranges in the crop model manifest and reject requests outside those observed ranges.
- Extend CI to train all supported Kalimati price models and publish their evaluation metrics.
- Correct API, architecture, roadmap, crop recommendation and phase-review documentation to distinguish implemented features from planned work.
- Configure an explicit Alembic path separator to remove legacy configuration ambiguity.

## Earlier implementation milestones

- Add PostgreSQL schema, Alembic migrations and database readiness checks.
- Add farmer registration/login, Argon2 password hashing, signed access tokens and role-based authorization.
- Add authenticated crop recommendation API, persistence, model provenance and artifact integrity checks.
- Add historical Kalimati data preparation, validation and source provenance.
