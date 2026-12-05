# Changelog

## Unreleased
- Reject NaN and infinite crop recommendation inputs.
- Record per-feature training-domain ranges in the crop model manifest and reject requests outside those observed ranges.
- Extend CI to train all supported Kalimati price models and publish their evaluation metrics.
- Correct API, architecture, roadmap, crop recommendation and phase-review documentation to distinguish implemented features from planned work.
- Configure an explicit Alembic path separator to remove legacy configuration ambiguity.

## Earlier implementation milestones
- Add PostgreSQL schema, Alembic migrations and database readiness checks.
- Add farmer registration/login, Argon2 password hashing, signed access tokens and role-based authorization.
- Add authenticated crop recommendation API, persistence, model provenance and artifact integrity checks.
- Add historical Kalimati data preparation, validation and source provenance.
