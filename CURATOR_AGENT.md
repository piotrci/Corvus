# CURATOR_AGENT.md — Trivia Curation & Review Workflow

Dedicated instructions for AI agents tasked with building, polishing, reviewing, and merging **high-quality Two Truths & One Lie puzzle sets** into Corvus.

*(For general repository rules, frontend checks, and invariants, see [AGENTS.md](AGENTS.md). For approved sources & licenses, see [data/SOURCES.md](data/SOURCES.md).)*

---

## The 4-Stage Pipeline

```text
1. FETCH   → data/staging/<category>_candidates.json   (gitignored raw pool)
2. COMPILE → data/review/<category>/<batch-id>.json    (spoiler-free review batch + .md sheet)
3. REVIEW  → human marks approved / rejected / needs_edit (never self-approve for publication!)
4. MERGE   → data/categories/<category>.json           (immutable IDs + synced manifest counts)
```

---

## Stage 1 — Fetch Category-Scoped Candidates

Download both **misconception lies** (Wikipedia Misconceptions, TruthfulQA, BIG-bench) and **standalone verified facts** (`facts` — Wikipedia topic article intros) for the target category:

```bash
python3 scripts/fetch_sources.py all --category physics --limit 60
```

- Output lands in `data/staging/physics_candidates.json` (gitignored).
- Already-published myths are flagged `"alreadyCovered": true` automatically.
- To check existing bank coverage manually:
  ```bash
  python3 scripts/bank_tool.py stats
  python3 scripts/bank_tool.py search "<keyword>"
  ```

---

## Stage 2 — Compile Spoiler-Free Candidate Sets

Run the pairing engine to combine 1 fresh misconception `lie` with 2 distinct, non-spoiling `truths`:

```bash
python3 scripts/curate_sets.py compile --category physics --count 7
```

This creates **both**:
- `data/review/physics/physics-YYYY-MM-DD.json` (machine-readable batch)
- `data/review/physics/physics-YYYY-MM-DD.md` (human-friendly review sheet)

### Built-In Anti-Spoiler Rules (Enforced Automatically)

The compiler **rejects** any `(truth1, truth2, lie)` triple if:
1. **Same myth/explanation cluster** (e.g., TruthfulQA `bestAnswer` paired with its own `incorrectAnswer`, or adjacent BIG-bench myth/fact rows such as *"Twinkies last decades"* paired with *"Twinkies have a 45-day shelf life"*).
2. **Any shared salient topic stem** between the lie and either truth (or between the two truths) — e.g., both mentioning `glass`, `penny`, `boiling`, `lightning`, `magnet`, or `electron`.
3. **High token overlap** (`Jaccard >= 0.14`).
4. **Shared numeric values/years** (e.g., both mentioning `1947` or `100`).
5. **Direct negation clue** (one statement negated while sharing a subject word with another).
6. **Length violations** (`< 20` or `> 220` chars) or duplicate/near-duplicate lies already published in `data/categories/*.json`.

Pairs passing hard checks are ranked by `pairingScore` (0–100) using **deductions only** — bonuses never mask penalties (e.g., a large length gap, missing citation, missing category cue, or content warning permanently lowers the score).

### Content & Junk-Text Guardrails (`scripts/quality_guards.py`)

Shared across `fetch_sources.py`, `curate_sets.py`, and `validate_bank.py` to stop junk from any source:
1. **Wiki/editorial navigation & markup (`wiki_nav`, `formatting` — hard error):** rejects inline cross-references (`"For ..., see ..."`, `"see the infobox"`), `"main article"`, `"this article/section"`, `"citation needed"`, stray markup (`{{`, `[[`, HTML tags/entities), and unbalanced parens/brackets.
2. **Dangling / contextless fragments (`dangling_context` — blocked at fetch, flagged for review):** rejects sentences opening with unresolved pronouns/connectors (`"It ..."`, `"Additionally, ..."`, `"In astronomy, this characteristic..."`) or unresolved NPs (`"this era"`, `"this period"`, `"the former"`).
3. **Tautological definitions (`tautology` — blocked at fetch, flagged for review):** catches circular copula openings (`"X relations were the relations..."`, `"A Mars landing is a landing..."`, `"Medieval technology is the technology..."`).
4. **Low-info / boilerplate prose (`low_info`) & meta-language (`meta_language`):** catches stub/promotional wiki filler and trivia-framing leaks (`"misconception"`, `"according to"`, `"actually"`).
5. **Meaningfulness & category reflection (`contentReflection`):** every compiled/checked review entry asks explicitly:
   - Are all 3 statements substantive, standalone facts/claims?
   - Does every statement represent meaningful content about the target category (not just lacking a foreign leak, but carrying real category signal)?
   - Does the lie sound like a plausible misconception rather than an obviously absurd swap?

---

## Stage 3 — Agent Polish & Human Review

Before asking a human to review a batch:
1. Open `data/review/<category>/<batch-id>.json` (and `.md`).
2. Refine any rough/stilted phrasing from raw datasets:
   - Make `truths` and `lie` crisp, parallel-toned declarative sentences (`<= 220` chars).
   - Ensure `explanation` clearly debunks the lie in **1–2 concise sentences** (never leave placeholder notes).
   - Check that raw Wikipedia misconception prose (skipped automatically by `compile` when no declarative `lie` exists) can be manually crafted into additional high-value entries if desired.
   - Replace generic `["physics"]` tags with specific lowercase hyphenated tags (e.g., `["optics", "waves"]`) and tune `difficulty` (`easy` / `medium` / `hard`).
   - Verify every statement is genuinely **on-topic** for the target category (e.g., no food/law trivia inside `physics`!).
   - Keep `sources` populated with authoritative `http(s)` URLs and preserve dataset attribution in `author`.
3. Re-run the automated batch check after **every** edit:
   ```bash
   python3 scripts/curate_sets.py check-batch data/review/physics/physics-YYYY-MM-DD.json
   ```
4. Present the `.md` review sheet to the human reviewer. **Do NOT mark items `approved` or run `merge --mark-verified` without explicit human approval.**

### Recording Review Decisions

For interactive one-by-one human review in the terminal (Approve / Reject / Skip / Note, auto-saving JSON & Markdown):
```bash
# Scrollable menu of all files needing review (Arrow keys / j/k / number + Enter):
python3 scripts/review_batch.py
# Or numbered text prompt directly:
python3 scripts/review_batch.py --list
# Or jump straight into a specific batch:
python3 scripts/review_batch.py data/review/physics/physics-YYYY-MM-DD.json
# Revisit already-decided items:
python3 scripts/review_batch.py --include-reviewed
```

Or record decisions non-interactively:
```bash
# Inspect all batches across categories
python3 scripts/curate_sets.py status

# Mark individual items
python3 scripts/curate_sets.py decide data/review/physics/physics-YYYY-MM-DD.json --id rev-0001 approved --notes "Great pairing"
python3 scripts/curate_sets.py decide data/review/physics/physics-YYYY-MM-DD.json --id rev-0002 rejected --notes "Too obscure"

# Or mark all remaining unmerged items in a batch
python3 scripts/curate_sets.py decide data/review/physics/physics-YYYY-MM-DD.json --all approved
```

---

## Stage 4 — Merge Approved Sets into the Published Bank

Once a human reviewer has approved items:

```bash
# Safe default: merge as status="draft"
python3 scripts/curate_sets.py merge data/review/physics/physics-YYYY-MM-DD.json

# Only when explicitly approved for live Daily Flights:
python3 scripts/curate_sets.py merge data/review/physics/physics-YYYY-MM-DD.json --mark-verified
```

`merge` automatically:
- Assigns the next unused immutable `<prefix>-XXXX` IDs.
- Refuses to merge any item failing anti-spoiler checks or duplicating an existing lie.
- Records `mergedPuzzleId` in the review batch (so re-running `merge` is idempotent).
- Calls `scripts/validate_bank.py --sync-counts` to update `data/categories.json`.

Finish by running full validation:
```bash
python3 scripts/validate_bank.py --strict
python3 scripts/bank_tool.py check-links --timeout 8
```

---

## Quality Bar Checklist (Per Puzzle)

- [ ] **No spoiler coupling:** None of the 3 statements share subject nouns, numbers, or debunk each other.
- [ ] **On-category:** Both truths and the lie clearly belong to the target category.
- [ ] **Plausible lie:** Sounds like a real belief a smart person might pick under a 25-second timer.
- [ ] **Unambiguous truth values:** Zero caveats that make the lie "technically true" or a truth debatable.
- [ ] **Balanced lengths:** All 3 statements are roughly similar length so length doesn't give away the lie.
- [ ] **Proper explanation & citation:** Debunks the lie directly in 1–2 sentences with a real source URL.
- [ ] **Attribution intact:** `author` credits `wikipedia-misconceptions`, `truthfulqa`, or `bigbench-misconceptions` (never import from The Trivia API / `CC BY-NC 4.0`).
