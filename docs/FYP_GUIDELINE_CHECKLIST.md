# FYP guideline checklist

This checklist follows the uploaded BIT FYP guidelines. A planned item is not marked complete just because it is described in a document.

## Project rules

- [x] Individual project scope; custom web application.
- [x] Frontend, backend and PostgreSQL integrated in the local demo.
- [x] Crop Random Forest and price candidates trained and evaluated on the committed datasets.
- [ ] Deploy the working system.
- [ ] Complete testing and documentation.

## Technology choice

| Part | Project choice | Guideline fit |
|---|---|---|
| Backend | Python + FastAPI | Allowed |
| Frontend | React + CSS + Chart.js | Allowed |
| Database | PostgreSQL | Recommended |
| ML | scikit-learn | Supports listed ML algorithms |

PostgreSQL is the web database. The interface uses React and CSS with Chart.js.

## Required system components

- [x] Responsive React UI with English and Nepali navigation.
- [ ] Secure API and authentication.
- [x] PostgreSQL migrations and [ERD](ARCHITECTURE.md).
- [x] Crop dataset, validation and training pipeline added.
- [x] [Crop model benchmark evaluation](../backend/reports/crop_model_evaluation.md).
- [x] Kalimati historical price extract and validation added.
- [x] Seven-day historical price baseline with evaluation by calendar horizon.
- [ ] Current verified daily data and independent evaluation.
- [x] Admin CSV import and crop model evaluation view.
- [ ] Admin-managed retraining and model promotion.
- [ ] Unit and integration test coverage for all main flows.
- [ ] Deployment.
- [x] Local demo walkthrough and [deployment instructions](DEPLOYMENT.md).

## GitHub requirements

- [x] Repository and backend CI.
- [ ] Invite supervisor as collaborator.
- [ ] Maintain 3–5 meaningful commits weekly.
- [ ] Use focused branches and PRs.
- [ ] Keep README current with implementation, model, screenshots and deployment.
- [ ] Avoid last-minute code pushes.

## Required documentation

- [x] Proposal/design notes and requirements traceability.
- [ ] SRS document.
- [ ] UML, DFD and ERD.
- [ ] Model training/evaluation report with actual full-run metrics.
- [x] Initial dataset provenance and quality report.
- [ ] Full test report.
- [ ] APA final report. A [chapter draft](FYP_REPORT_DRAFT.md) is available.
- [ ] User and deployment guides.
- [ ] Presentation slides.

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
