# Trivia Review Queue

Compiled candidate sets produced by `scripts/curate_sets.py compile` live here grouped by category (`data/review/<category>/<batch-id>.json` + `.md`) for human review **before** they are merged into `data/categories/*.json`.

## Lifecycle

1. **Compiled (`pending`)** — Created by `curate_sets.py compile --category <id>`.
2. **Reviewed (`approved` / `rejected` / `needs_edit`)** — Review interactively one set at a time with:
   ```bash
   python3 scripts/review_batch.py              # scrollable menu of files needing review
   python3 scripts/review_batch.py --list       # numbered list prompt
   python3 scripts/review_batch.py data/review/<category>/<batch-id>.json
   ```
   *(Or mark items non-interactively via `curate_sets.py decide`.)*
3. **Merged (`mergedPuzzleId`)** — Merged into `data/categories/<id>.json` by `curate_sets.py merge <batch.json>` (defaults to `"status": "draft"`; pass `--mark-verified` when the human reviewer has explicitly approved publication).

Nothing inside `data/review/` is loaded by the live Corvus web game.
