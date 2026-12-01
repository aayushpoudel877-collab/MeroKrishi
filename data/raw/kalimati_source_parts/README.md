# Kalimati source CSV archive

These 20 CSV files are sequential parts of one source file. Each part repeats the original header. The records are kept in source order and have not been cleaned or deduplicated.

- Source dataset: Kalimati Tarkari Dataset, published through Open Data Nepal.
- Market authority: Kalimati Fruits and Vegetable Market Development Board.
- Source copy used: [Falsegen1288/SIH_PROJECT](https://github.com/Falsegen1288/SIH_PROJECT/blob/2b90f7ae64f6a7c37a1fc1367620f58cc50a4af5/data/kalimati_tarkari_dataset.csv)
- Total records: 197,161; commodities: 132; original columns: `SN,Commodity,Date,Unit,Minimum,Maximum,Average`.
- The mirror copy covers the historical records available in that file through 2021-05-13. It is not a current price feed.
- Each part contains up to 10,000 data rows, plus the header.

Rebuild the original single CSV from the repository root or from `backend/`:

```bash
cd backend
python -m scripts.merge_kalimati_parts
```

The output is `data/raw/kalimati_tarkari_full_2013_2021.csv`. The four-commodity normalized extract used by the current validation and crop/price data tests is `data/raw/kalimati_prices_selected_2013_2021.csv`.

Check the specific dataset license on Open Data Nepal before redistributing outside this project. The portal's general CC BY 4.0 notice is not necessarily the dataset-specific license.
