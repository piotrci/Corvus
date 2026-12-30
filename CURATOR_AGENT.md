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
6. **Length violations** (`< 20` or `> 160` chars at compile time; `validate_bank.py` warns at `> 145` chars, spread `> 50`, or lie gap `> 35`) or duplicate/near-duplicate lies already published in `data/categories/*.json`.

Pairs passing hard checks are ranked by `pairingScore` (0–100) using **deductions only** — bonuses never mask penalties (e.g., a large length gap, missing citation, missing category cue, or content warning permanently lowers the score).

### Content & Junk-Text Guardrails (`scripts/quality_guards.py` & `scripts/fetch_sources.py`)

Shared across `fetch_sources.py`, `curate_sets.py`, and `validate_bank.py` to stop junk from any source:
1. **Wiki/editorial navigation & markup (`wiki_nav`, `formatting` — hard error):** rejects inline cross-references (`"For ..., see ..."`, `"see the infobox"`), `"main article"`, `"this article/section"`, `"citation needed"`, stray markup (`{{`, `[[`, HTML tags/entities), and unbalanced parens/brackets.
2. **Dangling / contextless fragments (`dangling_context` — blocked at fetch, flagged for review):** rejects sentences opening with unresolved pronouns/connectors (`"It ..."`, `"Additionally, ..."`, `"In astronomy, this characteristic..."`), multi-clause trailing pronouns (`"In November 2006, after six months of aerobraking, it ..."`), or unresolved NPs (`"this era"`, `"this period"`, `"the former"`).
3. **Truncated abbreviations & incomplete punctuation (`formatting` — blocked at fetch, flagged for review):** catches sentences cut off mid-phrase (e.g., ending with `B. m.`, `c.`, `ca.`, `e.g.`, `,`, `;`, or `:`). Case-sensitive so units like `°C.` are not falsely flagged.
4. **Tautological definitions (`tautology` — blocked at fetch, flagged for review):** catches circular copula openings (`"X relations were the relations..."`, `"A Mars landing is a landing..."`, `"Medieval technology is the technology..."`).
5. **Low-info / boilerplate prose (`low_info`) & meta-language (`meta_language`):** catches stub/promotional wiki filler and trivia-framing leaks (`"misconception"`, `"according to"`, `"actually"`).
6. **Topic-mention requirement (`mentions_topic()` in `scripts/fetch_sources.py`):** every scraped Wikipedia intro sentence must explicitly name a distinctive token from its article title (ignoring trailing disambiguation parentheticals like `(planet)` or `(1960 film)` and generic words like `law`/`canal`/`empire`). This prevents mid-paragraph fragments like `"A third, wider lane of locks was constructed between September 2007 and May 2016."` (missing `"Panama Canal"`).
7. **Meaningfulness & category reflection (`contentReflection`):** every compiled/checked review entry asks explicitly:
   - Are all 3 statements substantive, standalone facts/claims?
   - Does every statement represent meaningful content about the target category (not just lacking a foreign leak, but carrying real category signal)?
   - Does the lie sound like a plausible misconception rather than an obviously absurd swap?

### Lessons Learned from Prior Bank Audits (Apply Manually Every Time!)

Automated regexes cannot catch every defect. During Stage 3 polish and review, explicitly check every puzzle for:
- **Unresolved definite/indefinite subjects:** Wikipedia sentence-2 scrapes like `"The film..."`, `"The empire..."`, `"The spacecraft..."`, `"The stone..."`, or `"A third, wider lane of locks..."` pass pronoun checks but make no sense alone. Always name the subject (e.g., `his-0027`, `his-0034`, `pop-0040`).
- **Undefined acronyms & corrupted formulas:** Expand obscure acronyms (`ED city-states`, `VIV`) and watch for stripped math slashes or symbols from HTML scraping (e.g., Ohm's law `I=VR` instead of `I = V/R` caught in `phy-0053`).
- **Wrong-category & promotional facts:** Reject off-topic search hits (e.g., video games in `history`, TV cartoons or aquarium promos in `animals`, book-edition blurbs in `physics`, modern geography in `history`).
- **Paraphrased cross-bank duplicates:** `validate_bank.py` catches exact duplicate truths and near-duplicate lies (`Jaccard >= 0.72`), so run `bank_tool.py search "<topic>"` to catch paraphrased duplicates across the whole bank (e.g., `his-0040` duplicating `his-0019` on Magna Carta).
- **No absurd/cartoonish lies to hit a quota:** When misconception lists run thin, **never** pad with preposterous swaps (*"Angkor Wat was an iron railway depot in China"*, *"Tchaikovsky wrote The Nutcracker as a silent trombone solo"*). Every lie must be a believable misconception a knowledgeable player might pick under a 45-second timer—with zero caveats that make it "technically true".
- **Verify every claim and URL:** Never guess or fabricate source URLs or missing context. Check dates, numbers, and scientific terminology directly against the cited source (e.g., catching `"heavy blue dwarfs"` vs. massive O-/B-type central zones in `gmc-0076`).
- **No auto-approving on raw score alone:** Even with deductions-only scoring, `pairingScore >= 95` does **not** guarantee semantic quality or plausibility—human review or explicit source-grounded inspection is always required.

---

## Stage 3 — Agent Polish & Human Review

Before asking a human to review a batch:
1. Open `data/review/<category>/<batch-id>.json` (and `.md`).
2. Refine any rough/stilted phrasing from raw datasets:
   - Make `truths` and `lie` crisp, parallel-toned declarative sentences (`<= 145` chars, ideally `<= 135`).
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
python3 scripts/validate_bank.py --strict --require-sources   # verify 0 citation errors in new/edited sets
python3 scripts/bank_tool.py check-links --timeout 8
```

---

## Stage 5 — Post-Publication Context Audit & Interactive Review (`--audit`)

When auditing already-published puzzles for missing standalone context, incomplete fragments, or ambiguous statements:

1. Store uncertain/ambiguous findings grouped by category in `data/review/context-audit-review.json` (`reviewType: "context-audit"`), marking each flagged statement (`truths[0]`, `truths[1]`, `lie`), `issueType`, and `reason`.
2. Auto-fix **only** unambiguous cases verified directly against cited `sources` or authoritative references (preserving immutable IDs). Never guess.
3. Let the human review flagged items interactively:
   ```bash
   python3 scripts/review_batch.py --audit
   python3 scripts/review_batch.py --audit --category <id>
   python3 scripts/review_batch.py --audit --include-reviewed
   ```
   Controls in `--audit` mode (flagged statements highlighted with `>> [FLAGGED]`):
   - `[a]` Approve as is (keeps puzzle active)
   - `[r]` Retire immediately (sets `status: "retired"` in category JSON, preserves ID, syncs `data/categories.json`, warns if referenced by active challenges)
   - `[f]` Mark for future research (persists `status: "research"` in `context-audit-review.json`)
   - `[n]` Note / `[s]` Skip / `[q]` Quit & save
4. When resolving `[f]` (`research`) items in a later session:
   - Read the actual cited/primary source (local corpus or authoritative reference) before rewriting.
   - Confirm zero stem/number/Jaccard overlap with the other two statements via `curate_sets.check_triple()` and zero paraphrased duplicates across the bank.
   - Update `review.status` to `"approved"` with a concise source-grounded note only when fully confident; otherwise leave `"pending"` for human review.
   - Run `python3 scripts/validate_bank.py --strict`, `python3 scripts/bank_tool.py check-app`, and `python3 -m unittest tests/test_review_batch.py -v`.

---

## Creating a Brand-New Category (End-to-End Checklist)

Use this checklist when starting a fresh session with any model to build a new category:

1. **Branch & hygiene:** Work on a dedicated local branch when requested. Keep all raw source packs, OCR outputs, and one-off scraping/generation scripts **outside** the git repo (never commit intermediate artifacts).
2. **Manifest registration:** Add `<id>` (slug, unique 2–5 letter `prefix`, `name`, `icon`, `description`, `file`, `counts` all `0`, **`"enabled": false`**) to `data/categories.json` and create an empty `data/categories/<id>.json`. Do not add extra keys outside `data/schema/categories.schema.json`.
3. **Define the premise & difficulty:** State clearly whether the category uses standard mainstream facts or a deliberate inverted/special-challenge premise, and whether all items share a difficulty (e.g., `"hard"`). Ensure `0` theme bleed or duplicate/near-duplicate overlap with existing categories.
4. **Build the review batch (`data/review/<id>/<batch-id>.json` + `.md`):**
   - Author or curate original, standalone, <= 145-char statements with balanced lengths (`spread <= 50`, `lengthGap <= 30` chars ideally; validator warns at `> 35`), crisp 1–2 sentence `explanation`s debunking the lie, specific lowercase hyphenated `tags`, and verbatim authoritative `https://` `sources` (never copy from `CC BY-NC 4.0` sources like The Trivia API).
   - Run `python3 scripts/curate_sets.py check-batch data/review/<id>/<batch-id>.json` until `0` hard issues and `0` warnings remain.
   - Run manual inspection for standalone context, scientific/factual accuracy, acronyms/equations, paraphrased cross-bank dupes, and lie plausibility.
   - Hold any uncertain or lower-scoring items as `pending` for human review.
5. **Human review & merge:** Only after explicit user approval, run `curate_sets.py decide` (if needed) and `curate_sets.py merge <batch.json>` (add `--mark-verified` only when explicitly approved). Flip `"enabled": true` in `data/categories.json` once `>= 7` verified puzzles exist.
6. **App & cloud stats integration (ask or check scope):**
   - Add `<id>` to `ALLOWED_CATEGORIES` in `cloudflare/worker.js` and `KNOWN_CLOUD_CATEGORIES` in `js/cloud-stats.js` if it should track separately instead of `"custom"`. **Deploy the Worker before or with the frontend change** (preserving live Worker variables).
   - Add `<id>` to `SPECIAL_CHALLENGE_ORDER` in `js/app.js` only if it should render as a full-width Special Challenge banner (ending description with `"Warning: all questions are hard."`).
7. **Final verification gate:**
   - `python3 scripts/validate_bank.py --sync-counts --strict` (`0` errors, `0` warnings)
   - `python3 scripts/validate_bank.py --strict --require-sources` (`0` errors on the new category)
   - `python3 scripts/bank_tool.py check-app`
   - `python3 -m unittest discover -s tests -p "test_*.py" -v`
   - `python3 scripts/curate_sets.py status`

---

## Quality Bar Checklist (Per Puzzle)

- [ ] **No spoiler coupling:** None of the 3 statements share subject nouns, numbers, or debunk each other (`check_triple()` passes with `0` hard issues).
- [ ] **Standalone context:** Every statement names its subject clearly (zero dangling pronouns, `"this period"`, `"the film"`, or mid-paragraph fragments like `his-0027`).
- [ ] **On-category:** Both truths and the lie clearly belong to the target category (no promo venues, book blurbs, or wrong-domain search hits).
- [ ] **Plausible lie:** Sounds like a real belief a smart person might pick under a 45-second timer (never cartoonish/absurd swaps).
- [ ] **Unambiguous truth values & accurate notation:** Zero caveats making the lie "technically true", no undefined acronyms, and intact formulas/units (e.g., `I = V/R`, not `I=VR`).
- [ ] **Balanced lengths:** All 3 statements are roughly similar length (`<= 145` chars; `spread <= 50` and `lengthGap` ideally `<= 30` chars, max `35`) so length doesn't give away the lie.
- [ ] **Proper explanation & real citation:** Debunks the lie directly in 1–2 sentences with verified, non-fabricated `http(s)` URLs.
- [ ] **Cross-bank uniqueness:** No exact or paraphrased duplicates against existing categories.
- [ ] **Attribution intact:** `author` credits the actual dataset/origin (never import from The Trivia API / `CC BY-NC 4.0`).
