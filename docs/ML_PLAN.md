# Data and Machine Learning Plan

## Crop recommendation

**Inputs:** nitrogen (N), phosphorus (P), potassium (K), temperature, humidity, soil pH and rainfall. **Target:** crop label.

1. Preserve the original source and record dataset provenance/license.
2. Check numeric types, missing values, duplicates, plausible ranges and label balance.
3. Use stratified train/test split (proposal: 80/20) and 5-fold cross-validation on training data.
4. Compare a simple Decision Tree with Random Forest Classifier.
5. Report accuracy, macro/weighted precision, recall, F1 and confusion matrix.
6. Return up to three classes using predict_proba; expose scores with clear caveat.

## Price forecasting

**Target:** selected vegetable's wholesale price (NPR/kg) at a future date. Inputs may include prior observations, 1-day/7-day lags, 7-day rolling mean, month and day of week.

1. Record market, commodity name, unit, date and source.
2. Normalize commodity names and units; reject non-positive or malformed prices.
3. Sort by commodity and date; identify missing dates and duplicate observations.
4. Split chronologically; do not shuffle.
5. Compare Random Forest Regressor with previous-day and seasonal-naive baselines.
6. Evaluate MAE and RMSE in NPR/kg on a held-out future period.
7. For a 7-day horizon, document whether forecasts are recursive or direct and prevent actual future values from leaking into features.

## Artifact metadata

Each model artifact should be accompanied by metadata containing:
- model name/version and creation timestamp
- source dataset identifier/hash and feature schema
- train/validation/test date or split details
- metrics and baseline comparison
- library versions

Do not hardcode unsupported performance claims. The proposal's >90% crop accuracy is a target to test, not a guaranteed result.
