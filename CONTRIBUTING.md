# Contributing

Contributions are welcome. Before opening a pull request, please review the guidelines below.

## Development Setup

```bash
git clone https://github.com/azalsaab/saudi-validators.git
cd saudi-validators
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Checks

```bash
ruff check .
pytest
```

## Data Accuracy Policy

All regulatory rates, bank codes, and fee presets live under `src/saudi_validators/data/`.
Every value added or updated in `data/` must include:

1. An official primary source URL.
2. The verification date in `YYYY-MM-DD` format.

Do not add unpublished, estimated, or unverified defaults. Rates or terms that depend on private contracts (such as BNPL providers) must remain user-supplied inputs.

## Pull Requests

- Work on a dedicated feature branch (never commit directly to `main`).
- Include unit tests covering valid, invalid, and boundary cases.
- Keep runtime dependencies minimal; do not introduce new runtime dependencies without discussion.
