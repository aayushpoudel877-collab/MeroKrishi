# ML Plan

The project has three sets of models: crop ranking, a next-day price prediction and a seven-day price outlook. An earlier Random Forest price study is kept as a comparison.

## Crop recommendation

- Inputs: N, P, K, temperature, humidity, pH and rainfall.
- Target: crop label.
- Dataset: committed public crop recommendation benchmark; see `data/README.md`.
- Baseline: Decision Tree Classifier.
- Candidate: Random Forest Classifier.
- Split: stratified 80/20 holdout.
- Cross-validation: 5 folds on the training split only.
- Metrics: accuracy, macro precision, macro recall, macro F1 and confusion matrix.
- Output: up to three ranked crop classes.

Implemented in `backend/app/ml/crop_model.py`. The training script saves the model and metrics locally. Do not call class probability a calibrated confidence score unless calibration is separately tested. Measured benchmark results are recorded in `backend/reports/crop_model_evaluation.md`. The benchmark is not local field validation. The supplementary Nepal agriculture yearbook observations through FY 2024/25 provide national/provincial/district context; they are not plot-level labels for this classifier.

## Seven-day price outlook

- Training data: the 2013–2021 Kalimati archive and any later prices that have left the live file.
- Test data: the live prices of the last months, which the models never see in training.
- Target: the relative change from the latest price, with separate models for each of the seven days.
- Models: histogram gradient boosting for the price, for the 10th and 90th percentiles, and for the chance of a rise or fall above 2%.
- Features: 1 to 28-day lags, 7 and 28-day averages and deviations, share of flat days, price spread, market movement, weekday and season.
- Baseline: the last price repeated. Metrics: MAE, RMSE and the share of prices inside the 80% range.

Implemented in `backend/app/ml/outlook.py`. Run `python -m scripts.evaluate_outlook` to rebuild the [evaluation report](../backend/reports/outlook_evaluation.md).

## Next-day price prediction

Gradient boosting and a small neural network (32 and 16 units) predict the change to the next market day from the last seven prices. The test is walk-forward: each week is predicted by models trained only on earlier dates. Implemented in `backend/app/ml/daily_ml.py`.

## First price study: Random Forest

This study covers four commodity grades from 2013 to 2021. It is not used for the forecasts on the market page.


- Source: selected historical Kalimati wholesale records in NPR per Kg.
- Target: average wholesale price for the selected commodity grade.
- Candidate model: Random Forest Regressor; fallback: previous-observation persistence baseline.
- Features: 1/2/3/7/14-observation lags, shifted rolling means, calendar features and days since the previous market observation.
- Evaluation: chronological 70/15/15 train/validation/test split.
- Baseline: previous observed price; select the serving model by validation MAE only.
- Metrics: MAE and RMSE in NPR/kg.
- Forecast horizon: up to seven consecutive calendar days, generated recursively.

Implemented in `backend/app/ml/price_model.py` with tests and the `python -m scripts.train_price_models` command. Features are built only from records before the target date. No historical missing market dates are forward-filled. Test metrics are one-step-ahead chronological backtest results; they must not be represented as seven-day backtest accuracy. The source price history ends on 2021-05-13, so forecasts are historical-data demonstrations, not current market guidance. The serving model is selected using validation MAE only: the Random Forest is retained only when it beats the previous-observation baseline on validation; otherwise the persistence baseline is used. Test metrics are reserved for final reporting and do not determine model selection. The measured per-commodity comparison is recorded in `backend/reports/price_model_evaluation.md`. The seven-day recursive forecast still requires a dedicated rolling-origin evaluation before any seven-day accuracy claim.

## Reproducibility

For every full training run, record the dataset path/version, source and license, data checksum, feature order, split, random seed, library versions, settings and metrics. Keep generated models and reports in local artifacts until reviewed. Do not promote a candidate model automatically.
