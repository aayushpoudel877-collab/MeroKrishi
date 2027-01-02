# FYP guideline checklist

This checklist tracks the project against the BIT FYP guidelines. An item is ticked only when the work exists in the repository, not when it is only planned.

## Project rules

- [x] Individual project scope; custom web application.
- [x] Frontend, backend and PostgreSQL integrated in the local demo.
- [x] Crop Random Forest and price candidates trained and evaluated on the committed datasets.
- [x] Deployed on a local server (Docker Compose demo, or `run-local.ps1` on Windows).
- [x] Automated tests and technical documentation.
- [ ] Final report, farmer feedback and signed forms for submission.

## Technology choice

| Part | Project choice | Guideline fit |
|---|---|---|
| Backend | Python + FastAPI | Allowed |
| Frontend | React + CSS + Chart.js | Allowed |
| Database | PostgreSQL | Recommended |
| ML | scikit-learn | Supports listed ML algorithms |

## Required system components

- [x] Responsive React UI with English and Nepali navigation.
- [x] Secure API: Argon2 password hashing, expiring JWTs, token revocation on sign-out and role checks.
- [x] PostgreSQL migrations and [ERD](ARCHITECTURE.md).
- [x] Crop dataset, validation and training pipeline.
- [x] [Crop model benchmark evaluation](../backend/reports/crop_model_evaluation.md).
- [x] Kalimati historical price extract and validation.
- [x] Seven-day historical price baseline with evaluation by calendar horizon ([report](../backend/reports/price_model_evaluation.md)).
- [x] Daily prices from the official Kalimati bulletin, and an [outlook evaluation](../backend/reports/outlook_evaluation.md) on prices the models never saw.
- [ ] Crop model checked with field data from Nepal.
- [x] Admin CSV import and crop model evaluation view.
- [x] Unit and integration tests for the main flows (backend pytest suite, PostgreSQL integration test, HTTP smoke test, frontend unit tests, browser test).
- [x] Local demo walkthrough and [deployment instructions](DEPLOYMENT.md).

## GitHub requirements

- [x] Repository and backend CI.
- [ ] Invite supervisor as collaborator.
- [ ] Maintain 3–5 meaningful commits weekly.
- [x] Use focused branches and pull requests.
- [x] Add screenshots to the README.
- [ ] Avoid last-minute code pushes.

## Required documentation

- [x] Requirements traceability and [user stories](USER_STORIES.md).
- [x] [SRS document](SRS.md).
- [x] UML use case, DFD levels 0–2, ERD, class and sequence diagrams ([architecture](ARCHITECTURE.md)).
- [x] Model training and evaluation reports with measured metrics.
- [x] Dataset provenance and quality report.
- [x] [Test report](TEST_REPORT.md).
- [ ] APA final report. A [chapter draft](FYP_REPORT_DRAFT.md) is available.
- [x] [User guide](USER_GUIDE.md).
- [x] [Deployment guide](DEPLOYMENT.md).
- [ ] Presentation slides. A [draft outline](FYP_PRESENTATION.md) is available.

## Final report structure

1. Chapter 1: Introduction — background, problem, objectives, scope, significance, limitations and report organization.
2. Chapter 2: Literature Review — related work, theoretical framework, research gap and summary.
3. Chapter 3: Methodology — development method, SRS, tools, feasibility and architecture.
4. Chapter 4: System Design — use case, DFD levels 0–2, ERD/schema, class, sequence/activity and UI/UX.
5. Chapter 5: System Implementation — modules, frontend, backend, database, algorithms and screenshots.
6. Chapter 6: Testing and Result Analysis — test plan/cases, unit, integration, system and performance evaluation.
7. Chapter 7: Conclusion and Recommendations — summary, conclusion, limitations and future work.
8. References and appendices.

## Report formatting

- A4 or Letter; 1-inch margins, 1.5-inch left margin.
- Times New Roman; 12 pt main text.
- Chapter headings: 14 pt, bold, centered, uppercase.
- Subheadings: 12 pt, bold, left-aligned.
- 1.5 or double line spacing for main text; single spacing for executive summary and references.
- Roman page numbers for preliminary pages; Arabic numbers starting at Chapter 1.
- Figures centered near first mention, numbered sequentially; figure captions below and table captions above.
- APA latest edition for references, author-date citations and hanging indents.
