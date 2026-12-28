# Software requirements specification

## Purpose and scope

MeroKrishi helps Nepali farmers compare crops for their soil and weather, and follow Kalimati wholesale prices. Visitors browse prices and forecasts. Registered farmers also get crop advice, saved history and the soil check. Administrators import price files and view the crop model evaluation. A scheduled job collects the daily bulletin.

The requirements and priorities below are those of the project proposal, Table 1.3. The [traceability matrix](REQUIREMENTS_TRACEABILITY.md) links each one to its code and tests.

## Functional requirements

| ID | Requirement | Priority | Acceptance |
|---|---|---|---|
| FR1 | Accounts | Must | Registration creates a farmer. Sign-in issues an expiring token. Sign-out revokes it. |
| FR2 | Crop inputs | Must | All seven soil and weather values are required and must lie inside the model's training range. The form shows each range. |
| FR3 | Crop advice | Must | Up to three ranked crops are returned and saved with the model version. |
| FR4 | Price history | Must | Observed prices can be browsed by produce, grade and date in NPR/kg. Missing days are not filled in. |
| FR5 | Price forecasts | Must | Each produce has a next-day and a seven-day estimate, an 80% range and the chance of a rise or fall. The data date is shown, and a forecast whose days have all passed is hidden. |
| FR6 | Daily bulletins | Must | Bulletins are collected and checked on a schedule. Corrections replace the stored price, and gaps of up to 30 days are filled. |
| FR7 | Forecast comparison | Must | For a chosen date, show the change since the previous market day and the forecast beside the real price. |
| FR8 | Own history only | Must | An account can read only its own recommendations. |
| FR9 | Two languages | Should | Navigation, forms and results are in English and Nepali. Source names and some API error details keep their original language. |
| FR10 | CSV import | Should | Only administrators can import. One invalid or conflicting row rejects the whole file. |
| FR11 | Model evaluation | Should | Administrators can view the crop model's test results against the Decision Tree. |
| FR12 | Soil check | Should | A signed-in farmer screens a photo on the phone and follows a squeeze test. The photo is not uploaded. |
| FR13 | District weather | Should | A chosen district fills in temperature, humidity and 30-day rainfall. The farmer can change them. A reading outside the model's range is reported and left empty. |

Retraining models from the website is not part of the project proposal. Models are trained with the scripts in `backend/scripts`.

## Non-functional requirements

| ID | Requirement | How it is checked |
|---|---|---|
| NFR1 Performance | Crop and saved forecast requests return within about three seconds | `python -m scripts.measure_latency` |
| NFR2 Security | Argon2 passwords, expiring and revocable tokens, role checks, input validation, secrets from the environment, soil photos kept on the device | Backend tests |
| NFR3 Usability | Simple forms with units, mobile layout, two languages, readable ranges | Browser test. Feedback from farmers has still to be collected. |
| NFR4 Reliability | A bad import changes nothing. A failed download keeps the last valid prices. Five days without a bulletin opens a GitHub issue. | Backend tests |
| NFR5 Maintainability | Documented API, migrations, repeatable training, pinned job dependencies, automated tests | CI |

Results are in the [test report](TEST_REPORT.md).
