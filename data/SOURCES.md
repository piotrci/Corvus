# Corvus Trivia Sources & Licensing Registry

This file tracks approved free, open online sources used to expand and fact-check the built-in trivia bank (`data/categories/*.json`), along with license compliance rules.

## Approved Sources for the Curated Bank

| Source | Best Used For | License | Attribution Requirement | Fetcher Command |
|---|---|---|---|---|
| [Wikipedia — Lists of common misconceptions](https://en.wikipedia.org/wiki/Lists_of_common_misconceptions) (`science, technology, and mathematics`, `history`, `arts and culture`) | Classic myths (`lie`), debunkings (`explanation`), and inline reference links (`sources`) | **CC BY-SA 4.0** | Credit Wikipedia, link to the source article/section, note changes, and share adapted text under CC BY-SA 4.0 | `python3 scripts/fetch_sources.py wikipedia` |
| [TruthfulQA](https://github.com/sylinrl/TruthfulQA) (`sylinrl/TruthfulQA`) | Plausible human falsehoods (`incorrect_answers`), corrections (`best_answer`), and citation URLs (`source`) | **Apache 2.0** | Credit `sylinrl/TruthfulQA` and retain license attribution | `python3 scripts/fetch_sources.py truthfulqa` |
| [BIG-bench `misconceptions`](https://github.com/google/BIG-bench/tree/main/bigbench/benchmark_tasks/misconceptions) (`google/BIG-bench`) | Additional true/false misconception statements | **Apache 2.0** | Credit `google/BIG-bench` and add an authoritative citation URL when promoting to `verified` | `python3 scripts/fetch_sources.py bigbench` |
| [Wikipedia](https://en.wikipedia.org/) & [Wikidata](https://www.wikidata.org/) | Surprising verifiable facts (`truths`) and primary citation URLs (`sources`) | **CC BY-SA 4.0** (Wikipedia) / **CC0** (Wikidata) | Link to article for Wikipedia facts; Wikidata facts are public domain (CC0) | Manual / MediaWiki API |

## Excluded from the Committed Bank

| Source | Reason |
|---|---|
| **The Trivia API** (`the-trivia-api.com`) | Licensed under **CC BY-NC 4.0** (non-commercial only) and lacks explanations/misconceptions. Kept only as an optional client-side runtime fallback in Endless mode; do **not** commit its questions into `data/categories/*.json`. |
| **Open Trivia DB** (`opentdb.com`) | Licensed under CC BY-SA 4.0, so legally reusable with attribution, but provides **no explanations** or citations and uses user-submitted Q&A. Avoid bulk-importing into the curated bank unless paired with manual fact-checking and written explanations. |

## Category Mapping (Wikipedia → Corvus)

- `List_of_common_misconceptions_about_science,_technology,_and_mathematics` → `physics`, `animals`, `tech`, `space` (inferred from section/keywords)
- `List_of_common_misconceptions_about_history` → `history`
- `List_of_common_misconceptions_about_arts_and_culture` → `popculture`

## Curation Workflow

1. Fetch raw candidates into `data/staging/candidates.json` (gitignored):
   ```bash
   python3 scripts/fetch_sources.py all --limit 40
   ```
2. Skip candidates marked `"alreadyCovered": true` and cross-check with `python3 scripts/bank_tool.py search "<keyword>"`.
3. Compose concise Two Truths & One Lie entries (each statement ≤ 220 characters) with `"status": "draft"` and at least one authoritative URL in `"sources"`.
4. Validate with `python3 scripts/validate_bank.py --sync-counts --strict` (and `python3 scripts/bank_tool.py check-links` when online) before promoting to `"verified"`.
