# Software requirements specification

## Purpose and scope

MeroKrishi supports crop planning and Kalimati wholesale price exploration for Nepali farmers. Its users are visitors who browse prices, registered farmers who receive and revisit recommendations, and administrators who manage the price dataset. The [proposal traceability matrix](REQUIREMENTS_TRACEABILITY.md) defines priority and acceptance evidence.

## Interfaces and acceptance

| ID | Interface | Acceptance |
|---|---|---|
| FR1 | Account | Valid registration creates a farmer. Sign-in issues an expiring token. Sign-out revokes the presented token. |
| FR2 | Crop inputs | All seven numeric soil and weather measurements are required and checked against the model training domain. |
| FR3 | Crop advice | Return up to three ranked crop labels with benchmark model scores and save the request with model provenance. |
| FR4 | Market history | Browse series by commodity and grade, filter dates and display unfilled observations in NPR/kg. |
| FR5 | Forecast | Return seven points from the latest observation only when sufficient history exists. Stale series require explicit historical demonstration. |
| FR6 | My history | Only the authenticated account's recommendations are returned. |
| FR7 | Language | Provide English and Nepali labels for primary screens and navigation. Source labels and API error details retain their original language. |
| FR8 | Price import | Restrict uploads to administrators. Validate the full file, preserve provenance and reject conflicts atomically. |
| FR9 | Model evaluation | Show the verified crop benchmark evaluation to administrators. Offline scripts train alternatives. In-app retraining and activation remain pending. |
| FR10 | Weather lookup | Optional. Manual input is the supported data entry path. |

## Non-functional verification

- Performance target is about three seconds per prediction under normal use. Record a repeatable workload, hardware, cold and warm timings, and percentiles before claiming the target is met.
- Security relies on Argon2 passwords, expiring and revocable bearer tokens, role checks, validation and owner-scoped history. Deployment uses environment-supplied secrets.
- Usability evidence covers the main browser journeys and mobile layout. Record usability feedback separately if the supervisor requests it.
- Reliability requires validation failures to preserve stored data and report an actionable error. Data and model provenance accompany generated results.
- Portability requires Docker Compose V2 for the local deployment and a modern browser for the web interface.
- Maintainability relies on API contracts, migration history, reproducible training, dataset provenance and independently runnable CI checks.
