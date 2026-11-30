# Contributing

## Workflow
1. Read the roadmap and identify the current phase.
2. Create a focused branch using `feature/<short-name>`, `fix/<short-name>` or `docs/<short-name>`.
3. Keep changes small and describe the reason in the commit.
4. Add or update tests for behavior changes.
5. From `backend/`, install development dependencies with `pip install -r requirements-dev.txt`.
6. Run `ruff check .` and `python -m pytest -q` from `backend/`.
7. Open a pull request to `main` with a summary, testing evidence and any limitations.

## Commit convention
Use concise conventional commits, for example:
- `feat(crop): add validated recommendation input`
- `fix(price): prevent future values in lag features`
- `test(api): cover invalid forecast requests`
- `docs(ml): record baseline evaluation`

## Data and security
- Never commit secrets, credentials, personal farmer data or unreviewed large datasets.
- Document dataset provenance and license/terms.
- Do not report model metrics unless the evaluation script produced them.
- Do not replace an active model without validating the candidate and recording its metrics.
