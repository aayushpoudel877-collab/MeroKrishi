# FYP guideline checklist

This checklist follows the uploaded BIT FYP guidelines. It tracks what is in the repository now and what still needs to be completed. A planned item is not counted as implemented.

## Project rules

- [x] Individual project scope; no group project.
- [x] Use a custom web application, not a no-code/low-code builder or copied template.
- [ ] Complete frontend, backend and database.
- [ ] Include a trained and evaluated AI/ML model or intelligent algorithm.
- [ ] Deploy the working system.
- [ ] Complete testing and documentation.

## Technology choice

| Part | Project choice | Guideline fit |
|---|---|---|
| Backend | Python + FastAPI | Allowed |
| Frontend | React + Tailwind CSS | Allowed |
| Database | PostgreSQL | Recommended |
| ML | scikit-learn | Supports listed ML algorithms |

PostgreSQL is the planned web database. The guideline only lists SQLite for mobile apps, so SQLite should not be used as the main database for this web project.

## Required system components

- [ ] Modern, responsive UI/UX.
- [ ] Secure backend API and authentication.
- [ ] PostgreSQL database and ERD.
- [ ] Crop recommendation model: training, testing and evaluation.
- [ ] Vegetable price forecasting model: training, testing and evaluation.
- [ ] Admin CSV import and model evaluation workflow.
- [ ] Unit and integration tests.
- [ ] Deployment to a cloud service or local server.
- [ ] User guide and setup/deployment instructions.

## GitHub requirements

- [x] Repository created and used during project setup.
- [x] Backend test workflow added.
- [ ] Invite the project supervisor as a repository collaborator.
- [ ] Keep a regular record of at least 3–5 meaningful commits each week.
- [ ] Use branches such as `main`, `dev`, and `feature/<name>`.
- [ ] Keep the README updated with overview, stack, setup, database schema, AI model, screenshots and deployment guide.
- [ ] Avoid last-minute code pushes; keep commits focused and explainable.

## Required documentation

- [x] Proposal/design notes are present.
- [ ] SRS document.
- [ ] System design: UML, ERD and architecture.
- [ ] AI model training and evaluation report.
- [ ] Test report.
- [ ] Final report in APA format.
- [ ] GitHub repository link.
- [ ] Deployment documentation.
- [ ] Presentation slides.

## Final report structure

Follow the guideline's chapter order:

1. **Chapter 1: Introduction** — background, problem, objectives, scope, significance, limitations and report organization.
2. **Chapter 2: Literature Review** — related work, theoretical framework, research gap and summary.
3. **Chapter 3: Methodology** — development method, SRS, tools, feasibility and architecture.
4. **Chapter 4: System Design** — use case, DFD levels 0–2, ERD/schema, class, sequence/activity and UI/UX.
5. **Chapter 5: System Implementation** — modules, frontend, backend, database, algorithms and screenshots.
6. **Chapter 6: Testing and Result Analysis** — test plan/cases, unit, integration, system and performance evaluation.
7. **Chapter 7: Conclusion and Recommendations** — summary, conclusion, limitations and future work.
8. References and appendices.

## Report formatting

- A4 or Letter; 1-inch margins, 1.5-inch left margin.
- Times New Roman; 12 pt main text.
- Chapter headings: 14 pt, bold, centered, uppercase.
- Subheadings: 12 pt, bold, left-aligned.
- 1.5 or double line spacing for main text; single spacing for executive summary and references.
- Roman page numbers for preliminary pages; Arabic numbers starting at Chapter 1.
- Figures centered near first mention, numbered sequentially; figure captions below and table captions above.
- APA latest edition for references, with author-date citations and hanging indents.

## Current implementation status

At the latest repository review, the backend has a FastAPI app with a health endpoint and automated tests. The frontend, PostgreSQL integration, ERD, authentication, ML training pipelines, model evaluation, deployment and full report are still pending. Update this checklist as each item is implemented and tested.
