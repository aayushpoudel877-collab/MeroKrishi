# Contributing

MeroKrishi is a final-year project. Keep changes easy to read and explain.

## Code

- Fix the problem at hand. Do not add extra layers or dependencies without a clear reason.
- Prefer small functions and names that explain what they do.
- Comments should explain why something is done, not repeat the code.
- Remove unused code, empty placeholders and sample data that could be mistaken for real data.
- Handle errors clearly. Do not catch exceptions just to hide them.
- Follow the style of nearby code unless there is a good reason to change it.

## Data and models

- Keep original files unchanged in `data/raw/` when the license allows it.
- Put cleaned files in `data/processed/` and keep the script that made them.
- Record the source, date, license and any changes made to a dataset.
- Do not invent records, labels, metrics or model results.
- Compare a model with a simple baseline before claiming it works well.
- Use chronological evaluation for price forecasts and prevent future data from leaking into features.
- Keep credentials and restricted data out of public Git.

## Documentation

- Use plain language and explain project terms when needed.
- Separate features that exist from features that are planned.
- Keep the README focused on what the project does and how to run it.
- Update existing documents instead of repeating the same information in new files.
- Do not add documents just to make the repository look larger.

## Before opening a pull request

Run these commands from `backend/`:

```bash
ruff check .
python -m pytest -q
```

For data or model changes, run the relevant preparation or training command and include its actual output. If it could not be run, say so. Keep commits focused and describe the change in ordinary words.
