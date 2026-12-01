# Dataset provenance

The raw files below are included for reproducible development and evaluation. Source files are preserved in their original column structure where practical; do not silently change or overwrite them.

## Crop recommendation benchmark

- File: `raw/crop_recommendation.csv`
- Original dataset listing: [Kaggle Crop Recommendation Dataset by Varshita Nalluri](https://www.kaggle.com/datasets/varshitanalluri/crop-recommendation-dataset)
- Downloaded copy: [PAIshanMadusha/crop-recommendation-model](https://github.com/PAIshanMadusha/crop-recommendation-model/blob/main/dataset/Crop_recommendation.csv)
- SHA-256 of downloaded copy: `24a8cf484bace37f4f628ed1b627d28f9e00aa21` (Git blob SHA-1, not a cryptographic file checksum)
- Records: 2,200; features: N, P, K, temperature, humidity, ph, rainfall; target: label; 22 crop classes.
- The public benchmark is commonly used for crop recommendation research. It is **not verified farm-level measurements from Nepal**, and it should not be described as locally validated advice. Its class balance and data generation/collection method need to be discussed in the FYP report.
- Dataset listing is reported as MIT licensed in third-party catalogues; confirm the Kaggle dataset's current license and include required attribution before final submission.

## Kalimati wholesale prices

- File: `raw/kalimati_prices_selected_2013_2021.csv`
- Market source: Kalimati Fruits and Vegetable Market Development Board, Kathmandu.
- Dataset portal: [Open Data Nepal — Kalimati Tarkari Dataset](https://opendatanepal.com/dataset/kalimati-tarkari-dataset)
- Source data mirror used to obtain the public CSV: [Falsegen1288/SIH_PROJECT dataset copy](https://github.com/Falsegen1288/SIH_PROJECT/blob/2b90f7ae64f6a7c37a1fc1367620f58cc50a4af5/data/kalimati_tarkari_dataset.csv)
- The included file is a filtered extract of four commodities from the public market dataset: Tomato Big (Nepali), Onion Dry (Indian), Carrot (Local), and Cabbage (Local).
- Records: 10,734; date coverage: 2013-06-16 to 2021-05-13; unit: Kg; prices are the market's reported minimum, maximum and average values in NPR.
- The source dataset is reported to cover daily records from 2013 to 2023. This repository extract ends in 2021 because that is the coverage of the selected mirror file. It is not live or current market data.
- Kalimati is a wholesale market in Kathmandu. These records are not retail prices and should not be generalized to all of Nepal.
- Attribution and redistribution terms must be checked against the dataset's specific record on Open Data Nepal. The portal itself states CC BY 4.0 for portal content; do not assume that statement automatically overrides a dataset-specific license.

## Reproduce and validate

Run from `backend/`:

```bash
python -m app.ml.datasets
```

The validation report prints row counts, class counts, price date range and commodity counts. It does not train a model or claim model performance.
