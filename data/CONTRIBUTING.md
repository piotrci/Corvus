# Contributing to the Corvus Trivia Bank

This directory stores all built-in trivia categories, puzzles, and curated challenge sets as pure JSON so both humans and AI agents can safely expand and improve the bank. *(AI coding agents: see [AGENTS.md](../AGENTS.md) at the repo root for full runbooks and commands.)*

## Directory Layout

- `categories.json` — Master manifest of enabled categories, ID prefixes, and precomputed puzzle counts.
- `categories/<id>.json` — All puzzles for a single category.
- `challenges/index.json` — Registry of curated fixed challenges (daily, event, or pack).
- `challenges/<id>.json` — Individual fixed challenge definitions referencing immutable puzzle IDs.
- `challenges/examples/` — Reference templates (validated by CI, ignored by gameplay).
- `schema/*.schema.json` — Draft 2020-12 JSON Schemas for IDE validation and tooling.

## Puzzle Schema

Every puzzle inside `data/categories/<id>.json` must follow `data/schema/category.schema.json`:

```json
{
  "id": "phy-0015",
  "truths": [
    "Clear, verifiable true statement #1.",
    "Clear, verifiable true statement #2."
  ],
  "lie": "Plausible-sounding but demonstrably FALSE statement.",
  "explanation": "1–2 concise sentences debunking the lie with accurate context.",
  "tags": ["optics", "waves"],
  "difficulty": "medium",
  "status": "draft",
  "sources": ["https://en.wikipedia.org/wiki/Refractive_index"],
  "author": "your-name-or-agent",
  "createdAt": "2026-12-26"
}
```

### Field Rules

- **`id`**: Immutable, formatted as `<prefix>-<4+ digits>` matching the category's `prefix` in `categories.json`. Never reuse or renumber an existing ID.
- **`truths`**: Exactly **2** distinct, verifiable true statements.
- **`lie`**: Exactly **1** objectively false statement (not subjective, not ambiguous, not a trick wordplay question).
- **`explanation`**: Directly explains *why* the lie is false.
- **`tags`**: Lowercase hyphenated slugs (e.g., `["quantum", "nobel-prize"]`).
- **`difficulty`**: `"easy"`, `"medium"`, or `"hard"`.
- **`status`**:
  - `"draft"` — New unreviewed contribution (excluded from Daily Flights).
  - `"verified"` — Fact-checked and live in Daily and Endless rotation.
  - `"retired"` — Removed from random rotation while keeping the ID intact for historical challenges.
- **`sources`**: Array of `http://` / `https://` reference URLs supporting fact-checking.

## Adding Puzzles to an Existing Category

1. Open `data/categories/<id>.json` and find the highest existing numeric ID.
2. Append new puzzles using the next sequential IDs with `"status": "draft"` (unless already verified by a maintainer).
3. Run:
   ```bash
   python3 scripts/validate_bank.py --sync-counts
   ```
4. Confirm validation passes with `0` errors.

## Adding a New Category

1. Choose a unique slug (`id`, e.g., `mythology`) and a unique 2–5 letter lowercase `prefix` (e.g., `myt`).
2. Create `data/categories/mythology.json` with at least **7** verified puzzles (recommended).
3. Add an entry to `data/categories.json`.
4. Run `python3 scripts/validate_bank.py --sync-counts`.

## Creating a Curated Fixed Challenge Set

1. Create `data/challenges/<id>.json` following `data/schema/challenge.schema.json`.
   - For a daily challenge, set `"type": "daily"` and `"date": "YYYY-MM-DD"` (UTC).
   - For a cross-category challenge, set `"categoryId": "mixed"`.
   - Reference existing immutable puzzle IDs in `puzzleIds` (never duplicate puzzle text).
2. Register the file in `data/challenges/index.json`.
3. Run `python3 scripts/validate_bank.py`.
4. Share or test locally using `?challenge=<id>`.

## AI Agent Authoring Checklist

When asking an agent to add puzzles:
- [ ] Read `data/categories.json` and the target `data/categories/<id>.json` first.
- [ ] Check existing `lie` strings to avoid repeating myths already in the bank (e.g., goldfish memory, glass is liquid, bats are blind).
- [ ] Use the next unused `<prefix>-XXXX` IDs.
- [ ] Double-check that **both** `truths` are unambiguously true and `lie` is unambiguously false (no edge-case caveats that make the lie "technically true").
- [ ] Include at least one authoritative `sources` URL per puzzle.
- [ ] Set `"status": "draft"` unless instructed to mark `"verified"`.
- [ ] Run `python3 scripts/validate_bank.py --sync-counts` and fix any errors before finishing.
