# Phase 1 Review and Correction Log

## Review basis

Reviewed the initial repository foundation against the submitted project proposal (scope, objectives, FR1–FR10, NFRs, dataset plan, system flow and evaluation plan).

## Issues identified in the initial Phase 1 documentation

1. Requirements were described at a high level but lacked a traceability matrix and acceptance evidence.
2. API paths were not fully consistent: base-prefix notation could be read as double-prefixing, and endpoint access roles were not specified.
3. The API contract used illustrative crop/score values without clearly separating examples from real predictions.
4. Crop input units and ranges were not verified against the actual dataset; documenting arbitrary ranges would create incorrect validation.
5. The phrase “confidence score” could imply calibrated certainty. Random Forest class probabilities are not automatically calibrated confidence.
6. Price data normalization did not adequately account for market source units, grades and duplicate records.
7. The architecture did not clearly distinguish model candidate evaluation from safe model activation.
8. Optional location-based weather lookup risked becoming a dependency despite FR10 being a Could requirement.
9. User stories, acceptance criteria and objective-to-test mapping were missing.
10. Scope exclusions and proposal priorities needed to be made explicit to prevent feature drift.

## Corrections made in this branch

- Rewrote roadmap Phase 1 exit criteria and aligned later phases to the proposal.
- Standardized the API prefix and listed full paths, access roles and requirement IDs.
- Clarified that examples are placeholders and model scores are estimates.
- Added a data dictionary that requires source-unit verification and provenance.
- Updated architecture to reflect the proposal's modules, flows, scope and safe model promotion.
- Corrected the ML plan to preserve the proposed split/metrics and prevent time-series leakage.
- Added requirements traceability and user stories with acceptance criteria.

## Remaining decisions (must be resolved with actual data or supervisor review)

- Confirm exact downloaded crop dataset version, license/terms, units, row count and class count.
- Confirm selected vegetables, Kalimati data format, grade/unit handling and historical coverage.
- Define minimum history needed for a 7-day forecast after exploratory data analysis.
- Confirm token/session logout implementation details.
- Confirm whether FR10 weather integration is feasible and permitted.
- Review requirements and UI wording with the supervisor and, if possible, a farmer/adviser.

No model metrics, dataset quality results or completed-feature claims are made by this review.
