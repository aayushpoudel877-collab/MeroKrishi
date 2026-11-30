# ML Plan

This file describes the experiments planned for AgroSathi. Results will be added after the models are trained on the verified datasets.

## Crop recommendation

- **Inputs:** nitrogen, phosphorus, potassium, pH, temperature, humidity and rainfall.
- **Target:** crop label.
- **Model:** Random Forest Classifier.
- **Evaluation:** stratified 80/20 train/test split, with 5-fold cross-validation on the training portion.
- **Baseline:** Decision Tree.
- **Metrics:** accuracy, precision, recall, F1-score and confusion matrix.
- **Output:** up to three ranked crop suggestions.

Check the dataset's units and feature order before training. Random Forest class probabilities are model scores; they should not be called calibrated confidence unless calibration is tested.

## Vegetable price forecast

- **Target:** daily wholesale price for the selected vegetables, converted to NPR/kg after checking the source units.
- **Model:** Random Forest Regressor.
- **Features:** past prices, documented lags, a seven-day rolling average and calendar values such as month and day of week.
- **Evaluation:** chronological train, validation and test periods.
- **Baseline:** previous-day price.
- **Metrics:** MAE and RMSE in NPR/kg.
- **Forecast:** the next seven days.

Decide whether each forecast day is predicted directly or uses earlier predictions before implementation. At each forecast date, features must use only information that would have been available then.

## What to record

For each training run, save the data source/version, checksum, feature list, split dates, random seed, library versions, settings and metrics. Keep the model and its metadata together. Review the evaluation before switching the active model.
