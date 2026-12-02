# MeroKrishi data resource catalog

Last reviewed: 2026-12-01

This is the acquisition and rights register for the existing MeroKrishi project. It distinguishes source data, derived data and research-only resources. Do not commit a download until its source, license/terms, date range, checksum and transformation are recorded.

## Already committed in this repository

| Resource | Current repository location | Known scope | Intended use | Caveat |
|---|---|---|---|---|
| Crop recommendation benchmark | `data/raw/crop_recommendation.csv` | 2,200 rows; 22 labels; N/P/K, temperature, humidity, pH, rainfall | Reproducible baseline and pipeline testing | Not verified Nepal farm-level data; do not call it locally validated. License reported as MIT by third-party listings; verify original dataset license. |
| Kalimati market source mirror | `data/raw/kalimati_source_parts/part_01.csv` … `part_20.csv` | 197,161 records; 132 commodities; 2013–2021 mirror | Historical wholesale price research | Mirror ends 2021-05-13; retain unchanged. |
| Selected price extract | `data/raw/kalimati_prices_selected_2013_2021.csv` | 10,734 records; four grades | Existing validation and baseline | Not all commodities, not retail, not current prices. |

## Recently added: Nepal agriculture yearbook observations (2023/24–2024/25)

| Resource | Repository location | Coverage | Intended use | Caveat |
|---|---|---|---|---|
| Nepal MoALD yearbook crop observations | `data/raw/nepal_agriculture_yearbook_observations_2023_2025.csv` | 5,860 long-format observations across fiscal years 2010/11–2024/25; includes 2023/24 and 2024/25 | Nepal-specific crop area, production and yield context; district/province/national reference | Annual administrative statistics, not plot-level soil/weather records and not direct training labels for the existing crop recommendation benchmark. Check `qa_note` before using a value. |

- Official publications: [MoALD 2080/81 yearbook (2023/24)](https://moald.gov.np/content/307/statistics-information-on-nepalese-agriculture-2080-81/) and [MoALD 2081/82 yearbook (2024/25)](https://moald.gov.np/content/500/statistics-information-on-nepalese-agriculture-2081-82/).
- Compilation source: [Nepal Open Farm Data — observations.csv](https://github.com/ashiskharel/nepal-open-farm-data/blob/82f077ae5fb3a6dcf9edf4b3d75b674815db4763/data/observations.csv). The source compilation declares CC BY 4.0; attribution is included in `data/raw/NEPAL_AGRICULTURE_YEARBOOK_ATTRIBUTION.md`.
- The CSV preserves source table, PDF page, edition, fiscal year, administrative level, crop, indicator, value, unit and quality note. Blank cells were not converted to zero.
- This updates the crop-statistics section through FY 2024/25. It does **not** extend daily Kalimati price history beyond 2021. The public daily Kalimati archive identified in research ends in September 2023; it requires a separate source/license and schema audit before merging.

## High-value Nepal resources

### 1. NARC / Krishi Prabidhi digital soil map and APIs

- Portal: https://soil.narc.gov.np/
- Soil API docs: https://soil.narc.gov.np/soil/soilapidoc/
- API overview: https://soil.narc.gov.np/api
- Data access: https://soil.narc.gov.np/getdata
- Data described: soil pH, organic matter, total nitrogen, available phosphorus and potassium, texture (sand/silt/clay), zinc, boron and elevation.
- Coverage described by NARC: 23,273 soil samples from 56 districts across seven provinces; digital maps at 100 m resolution.
- API returns location-specific soil data; account/token is required for authenticated API access. Store tokens only in environment variables or GitHub Actions secrets, never in the repository.
- Rights note: API page describes free access, while the digital soil map terms include attribution, non-commercial and non-derivative conditions. Confirm the specific API terms and intended use before bulk extraction or committing derived map/raster data. Do not redistribute restricted raster layers.

### 2. NARC crop suitability / Best Management Practice (BMP) / Trouble Shooting Model (TSM)

- Portal and API entry: https://soil.narc.gov.np/api
- Get started: https://soil.narc.gov.np/getstarted
- Use as a domain-informed crop suitability or agronomic reference, not as measured harvest-yield labels.
- Authentication token is required. Obtain access and confirm data-sharing terms before saving responses in Git.
- Preserve the original API response, query location/date, API version and transformation metadata when permission allows.

### 3. Kalimati Fruits and Vegetables Market Development Board / Open Data Nepal

- Dataset portal: https://opendatanepal.com/dataset/kalimati-tarkari-dataset
- Official market price page: https://kalimatimarket.gov.np/price
- Annual market books (monthly prices and arrivals, FY 2078/79–2080/81): https://opendatanepal.com/dataset/kalimati-market-annual-books-monthly-prices-and-arrivals-of-fruits-and-vegetables-fy-2078-/3a63af3e-c850-40c9-ae28-022d6388d17d
- Existing archive in this repo is historical and stops in 2021. Annual books provide later monthly price/arrival context; newer daily mirrors may exist but must be checked for actual source date, schema, duplicate coverage and dataset-specific rights before merging.
- Keep wholesale price unit and commodity grade. Do not mix kg, dozen, piece, crate or other units. Do not describe wholesale prices as farm-gate or retail prices.

### 4. Open-Meteo Historical Weather API (reanalysis)

- Documentation: https://open-meteo.com/en/docs/historical-weather-api
- License: API data CC BY 4.0; cite Open-Meteo and underlying reanalysis source as required.
- Data: ERA5/ERA5-Land historical temperature, humidity, precipitation, soil moisture and evapotranspiration variables.
- Intended use: location/date weather features for price analysis or agronomic context, with coordinates and model dataset recorded.
- Important: reanalysis is a modelled grid estimate, not a local station observation. Keep model-source metadata and avoid calling it DHM station data.
- Do not request huge nationwide downloads without a defined station/district/municipality sampling plan.

### 5. Department of Hydrology and Meteorology (DHM)

- Data portal: https://dhm.gov.np/pages/data
- Data request: https://dhm.gov.np/request-data
- DHM meteorological observations are authoritative station data, but the published request terms restrict use to the named person/project, prohibit onward sharing without authorization and prohibit commercial use.
- Use DHM data only after approval. Do not commit a restricted raw station dataset or share it with third parties. Store any approved private copy outside public Git or in an access-controlled location, and commit only permitted derived summaries.

### 6. FAOSTAT and Nepal agricultural statistics

- FAOSTAT: https://www.fao.org/faostat/en/#data
- Nepal Ministry of Agriculture and Livestock Development: https://moald.gov.np/
- Use crop production, harvested area and yield statistics for national/regional context and to assess whether the crop list is relevant.
- These aggregate statistics are not individual farm soil/weather/crop labels. Do not join them to plot-level rows as if they were measured at the same location and time. Record the exact table, area level, year, units and license when downloading.

## Dataset acquisition rules

1. Preserve source files byte-for-byte in `data/raw/` when license permits.
2. Store cleaned/model-ready files in `data/processed/`; never overwrite raw files.
3. Every dataset version needs source URL, access date, license/terms, original filename, SHA-256, row count, schema and transformation script.
4. Quarantine invalid records with reason codes; do not silently drop them.
5. Do not impute missing market prices as observed values. Do not combine different commodity grades or units.
6. Remove exact duplicates only with a documented count. For repeated commodity/date records, keep the raw rows and document the chosen aggregation.
7. Keep credentials out of Git; use environment variables and repository secrets.
8. Check dataset-specific license and attribution before redistribution or final submission.
