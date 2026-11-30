# Phase 1 Review

I compared the first project documents with my final-year proposal and the BIT FYP guideline before moving into implementation.

## What needed fixing

- The requirements were listed, but there was no clear link from each one to a user story or test.
- Some API paths could be interpreted in more than one way, and access permissions were missing.
- Example crop names and scores looked too much like real model output.
- Input units and ranges had not been checked against the actual dataset.
- Random Forest scores were described in a way that could be mistaken for reliable confidence.
- The price-data plan needed clearer handling of units, grades and duplicate records.
- The design did not explain how a newly trained model would be checked before becoming active.
- Weather lookup needed to stay optional, as stated in the proposal.
- The database plan used SQLite, but the FYP guideline lists SQLite only for mobile apps and recommends PostgreSQL. The web project now plans to use PostgreSQL.

## Changes made

The documents now include a requirements matrix, user stories, API paths and access roles. The data dictionary explains what needs to be checked when the real datasets are downloaded. The ML plan keeps the proposed crop-model evaluation and uses chronological testing for price forecasts. The architecture separates model evaluation from model activation. The roadmap and checklist now follow the FYP guideline, including required project components, GitHub use and final-report structure.

## Things to check later

- Exact crop dataset version, license, units and record/class counts.
- Which vegetables will be included and how Kalimati grades and units will be handled.
- How much price history is needed for a useful forecast.
- The final login/logout approach.
- PostgreSQL schema and ERD.
- Whether weather lookup can be used under a suitable provider's terms.
- Supervisor collaborator access and weekly commit review.

These points need the actual data or a supervisor's decision. No model results or dataset-quality findings are claimed here.
