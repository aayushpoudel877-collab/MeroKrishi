# User Stories and Acceptance Criteria

These stories cover requirements FR1–FR13 of the proposal. The [traceability matrix](REQUIREMENTS_TRACEABILITY.md) shows the test evidence.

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
- Forecast dates cover the next market day and the next seven calendar days.
- Each seven-day price has a likely range and the chance of a rise or fall.
- Each point is clearly labeled as a model estimate.
- Forecast output is unavailable rather than fabricated when history is insufficient.
- Evaluation uses later prices only and compares with the last price repeated.

### US-06 — Review recommendations (FR8)
As a signed-in farmer, I want to view my earlier recommendations.

Acceptance:
- History is user-scoped; one user cannot access another user's records.
- Each record includes timestamp, input summary and ranked output/model version where available.
- Empty history has a clear empty state.

### US-07 — Change language (FR9)
As a user, I want the main interface in English or Nepali.

Acceptance:
- Main navigation, forms, validation messages and result labels have both translations.
- Changing language does not erase form values or results.

## Administrator

### US-08 — Import market price CSV (FR10)
As an administrator, I want to upload price records so the dataset can be updated.

Acceptance:
- Only authorized admins can upload.
- The file schema and units are documented.
- Invalid rows are reported with row numbers and reasons.
- The whole file is validated before anything is stored.
- Duplicate handling is deterministic and documented.

### US-09 — View the crop model evaluation (FR11)
As an administrator, I want to see how the crop model scored so that I can explain its limits.

Acceptance:
- Only administrators can open it.
- It shows the model version and the test accuracy of the Random Forest and the Decision Tree.

## More farmer stories

### US-10 — Fill in district weather (FR13)
As a farmer, I want my district's weather filled in so that I type fewer numbers.

Acceptance:
- Only the district centre is sent to the weather service, never the phone's location.
- Every value can be changed, and manual entry works when the lookup fails.
- A reading outside the model's range is shown with an explanation, and its box is left empty.

### US-11 — Compare forecasts with real prices (FR6, FR7)
As a farmer, I want to see how close past forecasts were so that I know how far to trust them.

Acceptance:
- A new or corrected bulletin updates prices without anyone doing it by hand.
- A chosen date shows the price, the change since the previous market day and the forecast.
- The page says how old the latest bulletin is.

### US-12 — Check whether soil can be worked (FR12)
As a farmer, I want a quick soil check so that I do not cultivate soil that is too wet or too dry.

Acceptance:
- The photo stays on the device.
- A dark, washed-out or green photo is rejected with advice.
- The squeeze test gives clear next steps, and the page says it does not measure pH or nutrients.
