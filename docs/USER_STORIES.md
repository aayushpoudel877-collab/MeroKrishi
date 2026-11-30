# User Stories and Acceptance Criteria

These stories operationalize the proposal's stated users and FR1–FR10. They are design acceptance criteria, not completed feature claims.

## Farmer / agricultural adviser

### US-01 — Account access (FR1)
As a farmer, I want to create an account, sign in and sign out so that my saved recommendations are associated with me.

Acceptance:
- Registration rejects missing or invalid required fields and duplicate accounts.
- Passwords are stored as secure hashes, never plaintext.
- Login returns an authentication token/session according to the chosen security design.
- Logout invalidates or removes the active session according to that design; behavior is documented and tested.

### US-02 — Enter field conditions (FR2)
As a farmer, I want to enter soil and weather values so that the crop model can evaluate my conditions.

Acceptance:
- N, P, K, pH, temperature, humidity and rainfall are all represented.
- Field units and acceptable domain are shown beside each input after dataset units are verified.
- Invalid, missing or non-finite values receive field-level errors.
- Manual entry works even if optional weather lookup is unavailable.

### US-03 — See ranked crop suggestions (FR3)
As a farmer, I want up to three crop suggestions with scores so that I can compare model recommendations.

Acceptance:
- Results are ordered from highest to lowest model score.
- No more than three classes are returned.
- Score terminology includes a caveat that model probabilities are not guarantees or calibrated confidence unless calibration has been evaluated.
- No result is shown when the model is unavailable or input is outside the documented training domain.

### US-04 — Explore market prices (FR4)
As a farmer or adviser, I want to choose a supported vegetable and view its historical wholesale prices.

Acceptance:
- Only supported commodities are selectable.
- The chart shows observation dates, price values, units and market/source context.
- Missing dates are not silently represented as observed values.

### US-05 — View 7-day forecast (FR5)
As a farmer, I want a short-term forecast so that I can consider possible selling plans.

Acceptance:
- Forecast dates cover the next seven calendar days from the forecast origin.
- Each point is clearly labeled as a model estimate.
- Forecast output is unavailable rather than fabricated when history is insufficient.
- Evaluation uses a chronological holdout and the previous-day baseline.

### US-06 — Review recommendations (FR6)
As a signed-in farmer, I want to view my earlier recommendations.

Acceptance:
- History is user-scoped; one user cannot access another user's records.
- Each record includes timestamp, input summary and ranked output/model version where available.
- Empty history has a clear empty state.

### US-07 — Change language (FR7)
As a user, I want the main interface in English or Nepali.

Acceptance:
- Main navigation, forms, validation messages and result labels have both translations.
- Changing language does not erase form values or results.

## Administrator

### US-08 — Import market price CSV (FR8)
As an administrator, I want to upload price records so the dataset can be updated.

Acceptance:
- Only authorized admins can upload.
- The file schema and units are documented.
- Invalid rows are reported with row numbers and reasons.
- Import preview/validation occurs before persistence.
- Duplicate handling is deterministic and documented.

### US-09 — Retrain and inspect models (FR9)
As an administrator, I want to retrain models and view evaluation scores.

Acceptance:
- Training runs record dataset/model versions and metrics.
- Crop metrics include accuracy, precision, recall and F1; price metrics include MAE and RMSE.
- Candidate model is evaluated before activation.
- Failed training does not replace the currently active model.

### US-10 — Optional weather lookup (FR10, Could)
As a farmer, I may request weather values for a location to reduce manual entry.

Acceptance:
- Feature is optional and clearly labeled.
- Provider, API terms, availability, location permission/consent and error states are documented.
- Users can enter weather values manually when lookup is disabled or fails.
