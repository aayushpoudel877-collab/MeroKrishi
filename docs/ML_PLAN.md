# ML Plan

This plan separates implemented code from work that still needs evaluation.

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

Implemented in `backend/app/ml/crop_model.py`. The training script saves the model and metrics locally. Do not call class probability a calibrated confidence score unless calibration is separately tested. The benchmark is not local field validation.

## Price forecasting

- Source: selected historical Kalimati wholesale records in NPR per Kg.
- Target: average wholesale price for the selected commodity grade.
- Planned model: Random Forest Regressor.
- Features: prior observed prices, lag values, shifted rolling statistics and calendar features.
- Evaluation: chronological train/validation/test periods.
- Baseline: previous observed price.
- Metrics: MAE and RMSE in NPR/kg.
- Forecast horizon: seven days.

Not implemented yet. The price series contains market-date gaps; do not forward-fill missing observations without a justified rule. At every evaluation/forecast point, features must use only information available before that point.

## Reproducibility

For every full training run, record the dataset path/version, source and license, data checksum, feature order, split, random seed, library versions, settings and metrics. Keep generated models and reports in local artifacts until reviewed.
