# Trivia Candidate Staging Directory

Temporary output directory for `scripts/fetch_sources.py`.

- Files matching `data/staging/*.json` are gitignored so raw fetched text does not bloat repository history.
- Nothing in this directory is loaded by the live Corvus web app.
- Curate selected items into `data/categories/<id>.json` with `"status": "draft"` and valid `"sources"` URLs, then run `python3 scripts/validate_bank.py --sync-counts --strict`.
