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
- The calendar-day evaluation below measures the serving persistence baseline across all seven horizons.
- The historical source ends in May 2021. These models are not a current market-price service.

## Decision

Do not serve the Random Forest for these four grades based on the current evaluation. The training pipeline now saves and selects the previous-observation persistence baseline when it outperforms the Random Forest on validation MAE. Keep the Random Forest as a candidate for future experiments, not as an automatically preferred model.

## Persistence error by calendar-day horizon

For each held-out target date and horizon, use the observed price exactly that many calendar days earlier. Skip pairs with missing observations. The earlier table's one-observation horizon can span several calendar days when a report is missing.

Each cell reports MAE / RMSE in NPR/kg, followed by the observed pair count.

| Horizon | Cabbage (Local) | Carrot (Local) | Onion Dry (Indian) | Tomato Big (Nepali) |
|---|---:|---:|---:|---:|
| 1 | 2.06 / 4.07 (405) | 4.13 / 8.32 (400) | 1.61 / 3.60 (401) | 3.40 / 6.68 (347) |
| 2 | 2.67 / 4.70 (403) | 5.92 / 11.35 (398) | 2.49 / 5.15 (399) | 4.46 / 8.19 (340) |
| 3 | 3.24 / 5.50 (402) | 6.98 / 12.99 (397) | 3.34 / 6.32 (399) | 5.67 / 10.29 (335) |
| 4 | 3.76 / 5.96 (401) | 8.06 / 14.62 (396) | 4.15 / 7.61 (397) | 6.78 / 11.61 (333) |
| 5 | 4.12 / 6.40 (401) | 8.94 / 15.88 (397) | 4.87 / 8.69 (398) | 7.54 / 12.70 (336) |
| 6 | 4.40 / 6.75 (402) | 9.82 / 16.59 (397) | 5.57 / 9.63 (398) | 8.39 / 13.94 (333) |
| 7 | 4.53 / 6.85 (403) | 10.32 / 17.35 (398) | 6.22 / 10.52 (399) | 9.19 / 14.72 (337) |

The baseline error increased with the horizon for all four grades in this historical test.

## Next evaluation work

1. Extend the calendar-day rolling-origin comparison to additional candidate models.
2. Compare persistence with seasonal-naive and moving-average baselines.
3. Acquire a newer, rights-cleared Kalimati daily dataset and validate its schema, dates, units, grades and provenance before retraining.
4. Re-run evaluation after each data/model change and retain the per-commodity metrics artifact.
