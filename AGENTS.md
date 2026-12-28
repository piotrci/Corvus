# AGENTS.md — Corvus Repository Guide

Instructions for AI coding agents working in this repository.

## Project Overview

**Corvus** is a zero-build static **Two Truths & One Lie** daily trivia web game hosted on **GitHub Pages** (no bundler, no Node.js, no backend required).

```text
index.html                     # App shell & modal markup
css/styles.css                 # Theme tokens, layout, animations
assets/favicon.svg             # Favicon
js/
  app.js                       # Controller: UI, vault, optional Firestore, live forge, events
  trivia-store.js              # Async JSON loader for categories, puzzlesById & challenges
  rng.js                       # Deterministic UTC daily RNG (FNV-1a + Mulberry32)
  scoring.js                   # Points, tiers, altitude zones, ranks, quotes
  audio.js                     # Web Audio synthesized SFX
  mascot.js                    # Professor Corvus SVG mascot generator
  visuals.js                   # Starfield & particle canvas animations
data/
  categories.json              # Master manifest (category metadata, prefix, counts)
  categories/<id>.json         # Per-category puzzle banks (immutable IDs)
  challenges/index.json        # Registry of curated fixed challenges
  challenges/<id>.json         # Fixed challenge sets referencing puzzle IDs
  challenges/examples/         # Template examples (validated by CI, ignored at runtime)
  schema/*.schema.json         # Draft 2020-12 JSON Schemas
  CONTRIBUTING.md              # Human-oriented authoring guide
  SOURCES.md                   # Approved open sources, licenses & attribution registry
  review/                      # Human review batches (JSON + Markdown) prior to merging
  staging/                     # Gitignored staging dir for fetched raw candidates
scripts/
  validate_bank.py             # Offline validator (schema, IDs, dupes, similarity, refs)
  bank_tool.py                 # Helper CLI (stats, next-id, search, check-links, check-app)
  fetch_sources.py             # Fetcher for Wikipedia misconceptions/facts, TruthfulQA & BIG-bench
  curate_sets.py               # Anti-spoiler compiler, review queue manager & merger
  migrate_bank.py              # Historical one-time script (do not re-run; js/trivia-bank.js removed)
.github/workflows/
  pages.yml                    # Deploys static site to GitHub Pages on push to main
  validate-data.yml            # CI validation on PRs/pushes touching data, scripts, or app
```

---

## Mandatory Validation Commands

All scripts use **Python 3 standard library only** (no `pip install` needed). Run these from the repository root after making changes:

```bash
# 1. Validate trivia bank JSON, IDs, duplicates, dates, challenges & manifest counts
python3 scripts/validate_bank.py

# 2. Same as above, auto-updating precomputed counts in data/categories.json
python3 scripts/validate_bank.py --sync-counts

# 3. Strict mode (warnings become errors; catches duplicate truths, near-dupe lies, long statements, draft puzzles in dailies)
python3 scripts/validate_bank.py --strict

# 4. Require every 'verified' puzzle to have at least one URL in 'sources'
python3 scripts/validate_bank.py --require-sources

# 5. Static app check (index.html refs, ES module imports/exports, CSS braces, secret scan, workflow YAML)
python3 scripts/bank_tool.py check-app
```

### Helper Commands for Exploring & Authoring Data

```bash
# Overview of categories, statuses, difficulties, citation coverage, and tags
python3 scripts/bank_tool.py stats

# Print the next unused immutable puzzle ID for a category (e.g., phy-0015)
python3 scripts/bank_tool.py next-id physics

# Search truths, lies, explanations, and tags before writing new puzzles
python3 scripts/bank_tool.py search "boils"

# Live HTTP check of all URLs in puzzle 'sources' arrays (requires network)
python3 scripts/bank_tool.py check-links --timeout 8
```

---

## Rules & Invariants

1. **Never reuse, renumber, or delete published puzzle IDs.** To remove a bad/outdated puzzle without breaking historical challenges, change its `"status"` to `"retired"`.
2. **Never duplicate puzzle text inside `data/challenges/*.json`.** Challenges only reference immutable IDs in `"puzzleIds"`.
3. **Always use UTC for daily dates.** `date` fields in `data/challenges/` and `getTodayKey()` / `getDailyPuzzleNumber()` in `js/rng.js` are UTC (`YYYY-MM-DD`).
4. **Daily Flights must remain deterministic and curated.** Do **not** let browser `localStorage` forged entries (`corvus_forged_bank_v1` / `corvus_daily_archive_v1`) override Daily Flights in `js/app.js`.
5. **Never commit API keys or secrets.** The empty `const apiKey = ""` placeholder in `js/app.js` is intentional; users supply optional Gemini keys via **Vault → API Settings** (browser `localStorage` only).
6. **Do not break zero-build compatibility.** No bundlers, transpilers, or npm dependencies required to serve the site on GitHub Pages.
7. **Always run `validate_bank.py` (and `bank_tool.py check-app` when editing `index.html`, `css/`, `js/`, or workflows) before finishing.**
8. **For all major changes affecting the UI or layout, test the end result against a local HTTP server deployment on both desktop and mobile viewports.** See **Runbook E** below for required rendering checks.

---

## Runbooks

### A. Add Puzzles to an Existing Category

1. Inspect the bank and avoid duplicating topics/myths:
   ```bash
   python3 scripts/bank_tool.py stats
   python3 scripts/bank_tool.py search "<topic keyword>"
   python3 scripts/bank_tool.py next-id <category-id>
   ```
2. Read `data/categories/<category-id>.json` and match the schema in `data/schema/category.schema.json`:
   ```json
   {
     "id": "phy-0015",
     "truths": [
       "Concise, unambiguously true statement #1.",
       "Concise, unambiguously true statement #2."
     ],
     "lie": "Plausible-sounding, unambiguously FALSE statement.",
     "explanation": "1–2 concise sentences debunking the lie with accurate context.",
     "tags": ["optics", "waves"],
     "difficulty": "medium",
     "status": "draft",
     "sources": ["https://en.wikipedia.org/wiki/..."],
     "author": "agent-or-name",
     "createdAt": "YYYY-MM-DD"
   }
   ```
3. Quality guidelines:
   - Keep each statement under **220 characters** (45-second timed gameplay).
   - Ensure `truths` has **2 distinct true facts** and `lie` is **objectively false** with no caveat that makes it "technically true".
   - Set `"status": "draft"` unless the user explicitly asks you to mark entries `"verified"`.
   - Include at least one authoritative `http(s)` URL in `"sources"`.
4. Sync manifest counts and validate:
   ```bash
   python3 scripts/validate_bank.py --sync-counts
   ```

### B. Verify, Edit, or Retire an Existing Puzzle

- **Fact-checking / promoting `draft` → `verified`:** Confirm both `truths` and the `lie` against authoritative sources, add URLs to `"sources"`, refine `difficulty` (`easy` / `medium` / `hard`) and lowercase hyphenated `tags`, then set `"status": "verified"`.
- **Fixing typos/clarity:** Edit text in place, keeping the existing `id` unchanged.
- **Retiring a puzzle:** Set `"status": "retired"` (keeps the `id` resolvable for past challenges while excluding it from random daily/endless picks). Make sure no active challenge in `data/challenges/` still references the retired ID.
- Always finish with:
  ```bash
  python3 scripts/validate_bank.py --sync-counts
  ```

### C. Add a New Category

1. Choose a unique slug `id` (`^[a-z][a-z0-9-]*$`, e.g., `mythology`) and a unique 2–5 letter lowercase `prefix` (e.g., `myt`).
2. Create `data/categories/<id>.json`:
   ```json
   {
     "schemaVersion": 1,
     "categoryId": "mythology",
     "puzzles": [ ... ]
   }
   ```
   Include at least **7 `verified` puzzles** if setting `"enabled": true` (otherwise keep `"enabled": false` while drafting).
3. Register the category in `data/categories.json` (`id`, `prefix`, `name`, `icon`, `description`, `file`, `enabled`, `counts`).
4. Run:
   ```bash
   python3 scripts/validate_bank.py --sync-counts
   ```
   No JS code changes are required—`js/trivia-store.js` loads enabled categories dynamically from `data/categories.json`.

### D. Create a Curated Fixed Challenge Set

1. Confirm all chosen puzzle IDs exist and are `"verified"` (never `"retired"`).
2. Create `data/challenges/<challenge-id>.json` following `data/schema/challenge.schema.json`:
   ```json
   {
     "schemaVersion": 1,
     "id": "daily-2026-12-28-physics",
     "type": "daily",
     "date": "2026-12-28",
     "categoryId": "physics",
     "title": "Daily Flight — Physics",
     "shuffleSeed": "daily-2026-12-28-physics",
     "puzzleIds": ["phy-0001", "phy-0003", "phy-0005", "phy-0007", "phy-0009", "phy-0011", "phy-0014"],
     "createdBy": "curator"
   }
   ```
   - Use `"categoryId": "mixed"` to combine puzzle IDs across multiple categories.
   - Use `"type": "event"` or `"pack"` for non-daily curated sets (`date` optional).
   - `shuffleSeed` guarantees every contestant sees the same question and statement order.
3. Add an entry to `data/challenges/index.json` (`id`, `type`, `date`, `categoryId`, `file`).
4. Run:
   ```bash
   python3 scripts/validate_bank.py --strict
   ```
5. Test locally with `python3 -m http.server 8000` and open `http://localhost:8000/?challenge=<challenge-id>`.

### E. Modifying Frontend Code (`index.html`, `css/`, `js/`)

- Run `python3 scripts/bank_tool.py check-app` after any edit.
- Remember `js/trivia-store.js` normalizes both new JSON keys (`truths`/`lie`/`explanation`) and legacy `localStorage` forged keys (`t`/`f`/`e`). Keep that backward compatibility when editing `normalizePuzzle()`.
- Preview locally over HTTP (`python3 -m http.server 8000`), never `file://`, because ES modules and `fetch('data/...')` require HTTP.
- **Required visual & functional verification for major UI/layout changes:**
  1. Serve the repository over a local HTTP server (e.g., `python3 -m http.server 8000`) and open the served URL (`http://localhost:8000`). Stop the temporary server when finished.
  2. Check **desktop rendering** (e.g., `1280×800` or `1440×900` viewport) across the affected views and modals (Hub, Gameplay, Summary, Vault, Rules, and any new UI).
  3. Check **mobile rendering** (e.g., `390×844` or `375×812` portrait viewport) across the same affected views and modals.
  4. On both desktop and mobile, verify:
     - No clipped text, overlapping elements, or unintended horizontal overflow/scrolling.
     - Responsive wrapping, spacing, alignment, and legible contrast.
     - Buttons, inputs, and modals fit within the viewport and remain clickable/tappable.
     - Clean browser console and network log (no JS errors, failed module imports, or missing asset 404s).
  5. Note both the desktop and mobile checks performed (and any viewport sizes used) in your final summary. If a headless browser/UI preview tool is unavailable in the environment, explicitly report that limitation so the user can verify visually.

### F. Source & Curate New Puzzles from Open Datasets

For the full repeatable **fetch → compile → human review → merge** workflow (including anti-spoiler pairing rules), follow **[CURATOR_AGENT.md](CURATOR_AGENT.md)** and [data/SOURCES.md](data/SOURCES.md) (**do not** commit questions from The Trivia API because it is `CC BY-NC 4.0`).

Quick commands (replace `physics` with any category):
```bash
python3 scripts/fetch_sources.py all --category physics --limit 60
python3 scripts/curate_sets.py compile --category physics --count 7
python3 scripts/curate_sets.py status
python3 scripts/curate_sets.py check-batch data/review/physics/<batch>.json
# After explicit human approval:
python3 scripts/curate_sets.py merge data/review/physics/<batch>.json
python3 scripts/validate_bank.py --strict
```

---

## Git & Deployment Notes

- Do **not** commit/push, change repository visibility, or enable GitHub Pages unless explicitly asked by the user.
- GitHub Actions runs automatically on PRs/pushes:
  - `.github/workflows/validate-data.yml` — runs `validate_bank.py` and `bank_tool.py check-app`.
  - `.github/workflows/pages.yml` — deploys the static site to GitHub Pages on push to `main`.
