# Data and model notes

This file records the data and evaluation work needed before the models can be used in the app. It does not report model results.

## Crop recommendation

The current model uses N, P, K, temperature, humidity, pH and rainfall to rank crop labels.

Keep the 2,200-row public crop dataset as a baseline. It is not verified Nepal farm data. For local work, request access to NARC soil and crop-suitability data and check the terms before saving or redistributing it. Weather history can come from Open-Meteo reanalysis where appropriate; label it as reanalysis, not a station measurement.

A soil or weather record does not tell us which crop a farmer actually grew or whether it succeeded. Do not create crop labels from assumptions.

Compare these models:

- Most-frequent or stratified dummy classifier
- Decision Tree
- Random Forest (already implemented)
- Extra Trees
- HistGradientBoosting, if it is useful for the dataset size

Use a stratified holdout and cross-validation on the training data only. Report macro-F1, balanced accuracy, per-class results and the confusion matrix. If location or season information is available, check whether results hold for locations or seasons not seen during training.

The current top-three output is a ranking. Random Forest scores are not calibrated confidence percentages.

## Price forecasting

The committed Kalimati archive is historical and ends in 2021. Check for newer records from a traceable source before describing the forecast as current.

Keep commodity grade and unit with every record. Do not mix kg, dozen, piece or different grades. A missing market date is not a zero price; leave it missing and document how the forecast handles it.

Start with a last-observation forecast. Compare it with a seasonal-naive model and a lag-feature regression model. A Random Forest or HistGradientBoosting regressor can be tested after the baseline.

Use rolling or expanding time windows for evaluation. Report MAE and RMSE for each commodity, and sMAPE only with a clear rule for zero prices. Test the same seven-day horizon the app will show.

Every feature must use information available at the forecast date. Shift rolling averages so they do not include the target day or future prices. Do not use future weather in a backtest.

## Files and model records

- Original data: `data/raw/`
- Cleaned data and reports: `data/processed/`
- Local model outputs: `backend/artifacts/`

For each dataset or training run, record the source, license, checksum, feature list, split, random seed, package versions and measured metrics. Keep restricted data and API keys out of public Git.
