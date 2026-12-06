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

MeroKrishi is a web application that helps Nepali farmers examine crop options and explore historical wholesale prices from Kalimati, Kathmandu. It combines a React dashboard, a FastAPI service, a PostgreSQL database, and a trained crop recommendation model. A farmer enters seven soil and weather measurements to receive up to three ranked crop labels. Signed-in users can retrieve their previous recommendations. The market view groups observed prices by commodity and grade, supports date filters, and shows the observation dates and sources. The project compares a Random Forest price candidate against a previous-observation baseline using chronological validation. The baseline had lower validation mean absolute error for all four commodity grades. The Random Forest crop model achieved 99.32% accuracy on its stratified benchmark holdout. The benchmark needs independent validation on Nepalese farms. The seed price archive ends in May 2021, so the interface labels forecasts from that archive as historical demonstrations. The project includes reproducible training scripts, a PostgreSQL migration, backend tests and a containerized local demonstration.

## CHAPTER 1 INTRODUCTION

This project addresses two planning tasks. Farmers need a way to relate soil and weather measurements to candidate crops and inspect wholesale prices with their market and date context. The objectives are to train and evaluate a crop model, compare price forecasting approaches with a baseline, and deliver both through a tested web application. The study covers manual measurements and the selected Kalimati grades. It excludes native mobile applications, marketplace transactions and disease detection.

## CHAPTER 2 LITERATURE REVIEW

The crop study uses a published recommendation benchmark with seven numeric features (Nalluri, n.d.). The database and price experiments use selected Kalimati wholesale observations (Open Data Nepal, n.d.). Random Forest combines predictions from randomized decision trees (Breiman, 2001). For prices, a persistence baseline estimates future prices from the latest observed value. Its chronological comparison provides a reference for testing whether additional model complexity improves validation error. The current evidence leaves two gaps for future fieldwork, independent Nepal farm observations and a verified recent daily market series.

## CHAPTER 3 METHODOLOGY

Development proceeded through requirements, source data preparation, evaluation, backend implementation and interface integration. The [software requirements specification](SRS.md) and [requirements matrix](REQUIREMENTS_TRACEABILITY.md) cover functional requirements FR1–FR10 and non-functional requirements NFR1–NFR6. PostgreSQL stores persistent application records. Both models use Python and scikit-learn. The design can run locally using Docker Compose. A public deployment would require a current price source, production operations and additional account controls.

## CHAPTER 4 SYSTEM DESIGN

The [architecture](ARCHITECTURE.md) contains the system data-flow overview, schema relationships and crop recommendation sequence. Use cases include browsing observed prices, requesting a forecast, creating an account, submitting measurements, viewing saved results and importing price observations as an administrator. The system design includes DFD levels 0–2, a class diagram and a use-case diagram. Insert the interface screenshots with numbered captions in the final report.

## CHAPTER 5 SYSTEM IMPLEMENTATION

The React dashboard connects to FastAPI endpoints for authentication, crop recommendations, recommendation history and prices. PostgreSQL tracks users, prediction records, model versions and imports. Crop training uses an 80/20 stratified split and five-fold cross-validation within the training portion. Kalimati experiments use chronological 70/15/15 splits and compare the Random Forest candidate with persistence. The local Docker image builds the web interface and trains and verifies the crop artifact. Follow the [deployment guide](DEPLOYMENT.md) to reproduce the demonstration.

## CHAPTER 6 TESTING AND RESULT ANALYSIS

See the [test plan](DEPLOYMENT.md#test-evidence), [crop evaluation](../backend/reports/crop_model_evaluation.md), and [price evaluation](../backend/reports/price_model_evaluation.md). The reported 99.32% crop accuracy covers the benchmark holdout. The recorded price evaluation selected persistence for all four grades using validation MAE. Attach the latest actual test totals and run links, browser and responsiveness checks, any defects with resolutions, and deployment and inference-time measurements before submission.

## CHAPTER 7 CONCLUSION AND RECOMMENDATIONS

The system integrates a trained crop model, market price history, baseline forecasts, two user roles and a relational database. The current model evidence supports a benchmark and historical demonstration. Future work includes local farm validation, a current verified source for daily prices, and extending the administrator evaluation and model release workflow.

## References

Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324

Nalluri, V. (n.d.). *Crop recommendation dataset* [Data set]. Kaggle. https://www.kaggle.com/datasets/varshitanalluri/crop-recommendation-dataset

Open Data Nepal. (n.d.). *Kalimati Tarkari dataset* [Data set]. https://opendatanepal.com/dataset/kalimati-tarkari-dataset

## Appendices

Include the GitHub repository link, data provenance, sample source rows, deployment and user instructions, CI results, and screenshots from an actual demonstration. Apply Times New Roman 12 pt, a 1.5-inch left margin and 1-inch remaining margins, 1.5 or double body line spacing, Roman preliminary and Arabic chapter page numbers, and the guideline's caption and heading styles in the final word-processing file.
