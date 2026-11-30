# Machine Learning Plan

This document follows the project proposal. It describes intended experiments; no performance result is asserted until measured on the actual datasets.

## Crop recommendation

- Inputs: N, P, K, pH, temperature, humidity and rainfall.
- Target: crop label.
- Model: Random Forest Classifier.
- Split: stratified 80/20 train/test; 5-fold cross-validation on the training partition.
- Baseline: Decision Tree.
- Metrics: accuracy, precision, recall, F1-score and confusion matrix.
- Output: up to three ranked crop classes.

Use the actual dataset's verified units and feature order. Class probabilities are model scores; calibration must be tested before calling them calibrated confidence. Report macro and weighted metrics where class balance warrants it.

## Vegetable price forecasting

- Target: daily wholesale price for selected vegetables from Kalimati records, normalized to NPR/kg after source units are verified.
- Model: Random Forest Regressor.
- Features: past prices (including documented lags), 7-day rolling average and calendar features such as month and day of week.
- Split: chronological train/validation/test; never shuffle dates across the test boundary.
- Baseline: previous-day price.
- Metrics: MAE and RMSE in NPR/kg.
- Horizon: next 7 days.

Define whether the model predicts each horizon directly or recursively before implementation. Rolling features must be calculated using only observations available at each forecast origin. Do not train on future target values or use a random split for the price series.

## Reproducibility and artifact record

Record dataset version/hash, source and license/access terms, feature schema, split dates, random seed, library versions, hyperparameters, baseline metrics and model metrics. Store the final model with matching metadata. Model promotion requires an evaluation report and must not silently replace the active model with a worse or invalid candidate.
