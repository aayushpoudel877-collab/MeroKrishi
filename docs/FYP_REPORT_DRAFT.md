# MEROKRISHI

A Web-Based Crop Recommendation and Vegetable Price Forecasting System for Nepali Farmers Using Machine Learning

[Student name]  
(LCID [Student LCID])

Final year project report submitted in partial fulfilment for the degree of Bachelor (Honours) of Information Technology

Faculty of Computer Science in Multimedia  
Lincoln University College, Malaysia  
[Submission month and year]

## Preliminary pages

Insert the resource centre's recommendation and certification forms. Add the signed declaration of authenticity, acknowledgements, automatic table of contents, list of figures, list of tables, and abbreviations. Insert confirmed student and supervisor details before formatting the cover.

## Executive summary

MeroKrishi is a web application that helps Nepali farmers compare crops and follow wholesale vegetable prices from Kalimati, Kathmandu. It combines a React dashboard, a FastAPI service, a PostgreSQL database, and a trained crop recommendation model. A farmer enters seven soil and weather measurements to receive up to three ranked crop labels. Signed-in users can retrieve their previous recommendations. The market view groups observed prices by commodity and grade, supports date filters, and shows the observation dates and sources. A scheduled job collects the official bulletin and rebuilds a next-day prediction and a seven-day outlook with an 80% range. On prices the models never saw, the range held 81% of real prices seven days ahead. The mean absolute error was Rs 12.48 per kg, against Rs 12.53 for repeating the last price. The Random Forest crop model achieved 99.32% accuracy on its stratified benchmark holdout. The benchmark needs independent validation on Nepalese farms. The project includes reproducible training scripts, a PostgreSQL migration, backend tests and a containerized local demonstration.

## CHAPTER 1 INTRODUCTION

This project addresses two planning tasks. Farmers need a way to relate soil and weather measurements to candidate crops and inspect wholesale prices with their market and date context. The objectives are to train and evaluate a crop model, collect daily prices, forecast them and compare the forecasts with a baseline, and deliver both through a tested web application. The study covers soil values typed by the farmer, optional district weather, and Kalimati prices sold by the kilogram. It excludes native mobile applications, marketplace transactions and disease detection.

## CHAPTER 2 LITERATURE REVIEW

The crop study uses a published recommendation benchmark with seven numeric features (Nalluri, n.d.). The database and price experiments use selected Kalimati wholesale observations (Open Data Nepal, n.d.). Random Forest combines predictions from randomized decision trees (Breiman, 2001). For prices, a persistence baseline estimates future prices from the latest observed value. Its chronological comparison provides a reference for testing whether additional model complexity improves validation error. The main gap for future fieldwork is independent observations from Nepali farms.

## CHAPTER 3 METHODOLOGY

Development proceeded through requirements, source data preparation, evaluation, backend implementation and interface integration. The [software requirements specification](SRS.md) and [requirements matrix](REQUIREMENTS_TRACEABILITY.md) cover functional requirements FR1–FR13 and non-functional requirements NFR1–NFR5. PostgreSQL stores persistent application records. Both models use Python and scikit-learn. The design can run locally using Docker Compose. A public deployment for many users would also need account recovery, abuse controls and tested backups.

## CHAPTER 4 SYSTEM DESIGN

The [architecture](ARCHITECTURE.md) contains the system data-flow overview, schema relationships and crop recommendation sequence. Use cases include browsing observed prices, requesting a forecast, creating an account, submitting measurements, viewing saved results and importing price observations as an administrator. The system design includes DFD levels 0–2, a class diagram and a use-case diagram. Insert the [interface screenshots](screenshots) with numbered captions in the final report.

## CHAPTER 5 SYSTEM IMPLEMENTATION

The React dashboard connects to FastAPI endpoints for authentication, crop recommendations, recommendation history and prices. PostgreSQL tracks users, prediction records, model versions and imports. Crop training uses an 80/20 stratified split and five-fold cross-validation within the training portion. The first price study used chronological 70/15/15 splits, and persistence beat the Random Forest for all four grades. The current forecasts use gradient boosting: one set of models for the next market day and one for each of the next seven days. The local Docker image builds the web interface and trains and verifies the crop artifact. Follow the [deployment guide](DEPLOYMENT.md) to reproduce the demonstration.

## CHAPTER 6 TESTING AND RESULT ANALYSIS

See the [test report](TEST_REPORT.md), [crop evaluation](../backend/reports/crop_model_evaluation.md), [outlook evaluation](../backend/reports/outlook_evaluation.md) and [first price study](../backend/reports/price_model_evaluation.md). The reported 99.32% crop accuracy covers the benchmark holdout. On MAE the price models are about level with persistence. The seven-day outlook has a lower RMSE on every day ahead. All automated tests passed, and each measured request took less than 0.2 seconds on the test computer. Add the results of the farmer feedback before submission.

## CHAPTER 7 CONCLUSION AND RECOMMENDATIONS

The system integrates a trained crop model, daily market prices, short-term forecasts with a range, two user roles and a relational database. The crop result is a benchmark result, and the price forecasts are only about as accurate as the last price. Future work includes testing on Nepali farms, adding vegetables to the crop model, and covering more markets.

## References

Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324

Nalluri, V. (n.d.). *Crop recommendation dataset* [Data set]. Kaggle. https://www.kaggle.com/datasets/varshitanalluri/crop-recommendation-dataset

Open Data Nepal. (n.d.). *Kalimati Tarkari dataset* [Data set]. https://opendatanepal.com/dataset/kalimati-tarkari-dataset

## Appendices

Include the GitHub repository link, data provenance, sample source rows, deployment and user instructions, CI results, and screenshots from an actual demonstration. Apply Times New Roman 12 pt, a 1.5-inch left margin and 1-inch remaining margins, 1.5 or double body line spacing, Roman preliminary and Arabic chapter page numbers, and the guideline's caption and heading styles in the final word-processing file.
