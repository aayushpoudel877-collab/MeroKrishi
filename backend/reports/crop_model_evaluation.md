# Crop model evaluation report

**Evaluation run:** [GitHub Actions run #47529316878](https://github.com/aayushpoudel877-collab/MeroKrishi/actions/runs/47529316878)  
**Dataset:** 2,200-row public crop recommendation benchmark, 22 classes, 7 numeric inputs  
**Split:** stratified 80% training / 20% held-out test; five-fold cross-validation is run only on the training portion  
**Random seed:** 42  
**Model:** Random Forest classifier; Decision Tree baseline

## Held-out results

| Metric | Random Forest | Decision Tree baseline |
|---|---:|---:|
| Accuracy | 99.32% | 97.95% |
| Macro precision | 99.35% | 98.06% |
| Macro recall | 99.32% | 97.95% |
| Macro F1 | 99.32% | 97.94% |

Random Forest five-fold training-set CV macro-F1: **99.49% ± 0.52 percentage points**.

## Reproducibility

- Model version: `crop-rf-b0fdf185ff79`
- Dataset SHA-256: `808e1d84a544647f1ab2fdae04f434b1842692d6be09eee18a5c2d43eb78d77c`
- Artifact SHA-256: `b0fdf185ff791e83b3f6121611533870626349ba1c23d102cc29f1e80344655b`
- Feature order and observed training ranges are recorded in the CI-generated `crop_model_manifest.json` artifact.

## Interpretation and limitations

These results show that the model fits and classifies the supplied benchmark well under the recorded random stratified split. They do **not** establish equivalent accuracy on Nepalese farms.

- The benchmark is not verified Nepal-specific field data and does not provide independent farm-level validation.
- The held-out set is drawn from the same benchmark distribution as the training set; it is not a geographic, seasonal or farm-held-out evaluation.
- Class scores are uncalibrated Random Forest probabilities, not calibrated confidence or crop-success probabilities.
- No yield prediction or guarantee of crop suitability is produced.
- Training-domain min/max checks prevent API extrapolation beyond the benchmark's observed numeric ranges, but being inside those ranges does not prove agronomic suitability.

## Decision

The crop model pipeline and artifact integrity checks pass CI, and the measured benchmark results are recorded. Keep the model labeled as a benchmark prototype until it is evaluated with independently sourced, rights-cleared Nepal-specific farm/soil/weather observations and reviewed by an agronomy specialist.
