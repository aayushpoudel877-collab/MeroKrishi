# Price model evaluation report

**Evaluation run:** [GitHub Actions run #47529236628](https://github.com/aayushpoudel877-collab/MeroKrishi/actions/runs/47529236628)  
**Dataset:** selected Kalimati wholesale price extract, 2013-06-16 through 2021-05-13  
**Split:** chronological 70% train / 15% validation / 15% test  
**Selection rule:** choose the Random Forest only when its validation MAE is lower than the previous-observation baseline MAE. The test split is reserved for final reporting and is not used for model selection.

## Results

All errors are in NPR/kg. Lower values are better.

| Commodity grade | Validation MAE: RF | Validation MAE: baseline | Test MAE: RF | Test MAE: baseline | Test RMSE: RF | Test RMSE: baseline | Selected |
|---|---:|---:|---:|---:|---:|---:|---|
| Cabbage (Local) | 2.6995 | 1.9866 | 2.4943 | 2.0438 | 3.9114 | 4.0466 | Persistence baseline |
| Carrot (Local) | 4.7859 | 2.9044 | 5.4294 | 4.1724 | 8.9767 | 8.4739 | Persistence baseline |
| Onion Dry (Indian) | 8.4711 | 2.3704 | 2.1237 | 1.6183 | 3.8467 | 3.5880 | Persistence baseline |
| Tomato Big (Nepali) | 4.4862 | 3.2995 | 4.9627 | 3.8102 | 8.5076 | 7.6347 | Persistence baseline |

## Interpretation

- The Random Forest candidate had a higher validation MAE than the previous-observation baseline for all four commodity grades.
- The validation-only selection rule therefore chose the persistence baseline for all four serving artifacts.
- On the held-out test period, the persistence baseline also had lower MAE for all four grades.
- Cabbage's Random Forest had a slightly lower test RMSE, but its test MAE was higher; model selection was pre-defined using validation MAE, not chosen after seeing test results.
- These results do not establish useful seven-day forecast accuracy. The reported backtest is one-step-ahead: each test prediction uses actual observations available before that target date.
- The seven-day output is generated recursively, but a seven-day rolling-origin evaluation has not yet been implemented.
- The historical source ends in May 2021. These models are not a current market-price service.

## Decision

Do not serve the Random Forest for these four grades based on the current evaluation. The training pipeline now saves and selects the previous-observation persistence baseline when it outperforms the Random Forest on validation MAE. Keep the Random Forest as a candidate for future experiments, not as an automatically preferred model.

## Next evaluation work

1. Add a genuine rolling-origin backtest that evaluates all seven forecast horizons separately.
2. Compare persistence with seasonal-naive and moving-average baselines.
3. Acquire a newer, rights-cleared Kalimati daily dataset and validate its schema, dates, units, grades and provenance before retraining.
4. Re-run evaluation after each data/model change and retain the per-commodity metrics artifact.
