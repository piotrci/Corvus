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

## Post-Publication Context Audit (`context-audit-review.json`)

Published puzzles flagged as missing standalone context or needing human review are stored grouped by category in `data/review/context-audit-review.json` (`reviewType: "context-audit"`). Review them interactively with:

```bash
python3 scripts/review_batch.py --audit
python3 scripts/review_batch.py --audit --category <id>
python3 scripts/review_batch.py --audit --include-reviewed
```

Flagged statements are visually highlighted (`>> [FLAGGED]`). Actions:
- **`[a]` Approve** — keeps the puzzle active in the bank.
- **`[r]` Retire** — immediately sets `status: "retired"` in `data/categories/<id>.json` (preserving its immutable ID and syncing `data/categories.json`).
- **`[f]` Research** — marks the puzzle `"research"` for follow-up verification against its primary sources.

`scripts/curate_sets.py status` summarizes both curation batches and `context-audit` files.

Nothing inside `data/review/` is loaded by the live Corvus web game.
