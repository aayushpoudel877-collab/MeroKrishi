# Requirements Traceability Matrix

Source of truth: submitted proposal, sections 1.3–1.5.1.3 and Tables 1.1, 1.3 and 1.4. This matrix preserves proposal priorities; it does not mark requirements implemented.

| ID | Proposal requirement | Priority | Planned component | Acceptance evidence |
|---|---|---|---|---|
| FR1 | Register, log in and log out securely | Must | Auth API/UI | Auth tests; password hashes; session/token logout behavior verified |
| FR2 | Enter N, P, K, pH, temperature, humidity and rainfall | Must | Crop form/API | Required fields validated; valid request accepted; invalid request gives readable error |
| FR3 | Recommend top three crops with confidence score | Must | Crop ML/API/UI | Ranked up-to-3 outputs from model; scores documented as model estimates; tested against trained artifact |
| FR4 | Select vegetable and view historical prices | Must | Price API/UI | Supported vegetable list and dated historical records shown with units/source |
| FR5 | Forecast selected vegetable price for next 7 days | Must | Price ML/API/UI | Seven dated future points when data supports it; no future leakage; unavailable state for insufficient history |
| FR6 | View previous recommendations | Should | History API/UI/DB | Authenticated user sees own records only; access isolation tested |
| FR7 | English and Nepali labels | Should | Frontend i18n | Main interface labels switch correctly in both languages |
| FR8 | Admin uploads new price data as CSV | Must | Admin API/UI | Admin-only upload; schema/row validation; clear import report |
| FR9 | Admin retrains models and views evaluation scores | Should | Admin ML/API/UI | Candidate training runs; metrics persisted and viewable; invalid candidate not activated |
| FR10 | Optionally fetch weather values by location | Could | Weather integration | Optional; requires provider/terms/consent; manual input remains available |

## Non-functional requirements from Table 1.4

| ID | Category | Proposal requirement | Verification approach |
|---|---|---|---|
| NFR1 | Performance | Predictions within about 3 seconds under normal use | Measure API inference latency with documented hardware, dataset/model and test load |
| NFR2 | Security | Password hashes, token authentication (JWT), input validation | Security tests; verify hashes; validate authorization and malformed inputs |
| NFR3 | Usability | Simple forms, clear results and visible labels for limited technical experience | Task-based usability check with sample users; record feedback |
| NFR4 | Reliability | Invalid input/missing data handled with clear errors; no crash | Negative tests and error-path integration tests |
| NFR5 | Portability | Common browsers and mobile screens | Browser and responsive-layout checks |
| NFR6 | Maintainability | Modular code; models/data separated for updates | Code structure review and model/data replacement test |

## Objective-to-evidence mapping (Table 1.1)

1. Data: cleaned datasets, source documentation, recorded transformations and quality report.
2. Crop model: held-out metrics and 5-fold CV.
3. Price model: time-based MAE/RMSE compared with previous-day baseline.
4. API: endpoint tests and measured response time.
5. Web UI: functional page tests and sample-user usability check.
6. System: test cases, pass rate and defect log.

## Scope control

Out of scope per proposal: native mobile application, image-based disease detection, IoT soil sensors, satellite data, marketplace/orders/payments, and all-commodity price forecasting. Any change requires an explicit scope-change note.
