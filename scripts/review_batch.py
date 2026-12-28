#!/usr/bin/env python3
"""Interactive terminal reviewer for Corvus trivia review batches & context audits.

Modes:
  1. Scrollable menu / numbered selector (no batch argument, or --menu):
       python3 scripts/review_batch.py
       python3 scripts/review_batch.py --menu
  2. Numbered list selector (no curses, type number to pick):
       python3 scripts/review_batch.py --list
  3. Direct review of a single batch or context-audit JSON:
       python3 scripts/review_batch.py data/review/physics/physics-batch2-2026-12-26.json
       python3 scripts/review_batch.py --audit
       python3 scripts/review_batch.py --audit --category history --include-reviewed

Progress is saved immediately to disk after every decision.
"""

import argparse
import curses
import datetime
import json
import sys
import textwrap
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from curate_sets import save_batch_files  # noqa: E402
from validate_bank import validate_repo  # noqa: E402

ANSI_RESET = "\033[0m"
ANSI_BOLD = "\033[1m"
ANSI_RED_BOLD = "\033[1;31m"
ANSI_YELLOW_BOLD = "\033[1;33m"
ANSI_YELLOW = "\033[33m"
ANSI_CYAN_BOLD = "\033[1;36m"
ANSI_DIM = "\033[2m"


def utc_date_str() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


def utc_iso_str() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_color(mode: str) -> bool:
    if mode == "always":
        return True
    if mode == "never":
        return False
    return sys.stdout.isatty()


def is_context_audit(doc: object) -> bool:
    if not isinstance(doc, dict):
        return False
    if doc.get("reviewType") == "context-audit":
        return True
    return isinstance(doc.get("categories"), dict) and "candidates" not in doc


def wrap_field(label: str, text: str, width: int = 86, ansi_prefix: str = "") -> str:
    indent = " " * (len(label) + 1)
    wrapped = textwrap.wrap(str(text), width=max(40, width - len(label) - 1)) or [""]
    lines = [f"{label} {wrapped[0]}"]
    for extra in wrapped[1:]:
        lines.append(f"{indent}{extra}")
    if ansi_prefix:
        lines = [f"{ansi_prefix}{ln}{ANSI_RESET}" for ln in lines]
    return "\n".join(lines)


def display_item(item: dict, idx: int, total: int, batch_cat: str) -> None:
    raw_rev = item.get("review")
    rev = raw_rev if isinstance(raw_rev, dict) else {}
    raw_chk = rev.get("checks")
    chk = raw_chk if isinstance(raw_chk, dict) else {}
    status = str(rev.get("decision") or "pending").upper()
    score = rev.get("pairingScore", "?")
    spoiler = "PASS" if chk.get("antiSpoilerPassed", True) else "FAIL"
    jacc = chk.get("maxPairJaccard", "?")
    gap = chk.get("lengthGap", "?")

    print()
    print("=" * 86)
    print(
        f"[{idx}/{total}] {item['reviewId']}  |  Category: {batch_cat}  |  "
        f"Score: {score}/100  |  Current: {status}"
    )
    print("-" * 86)
    print(wrap_field("  TRUTH 1:", item["truths"][0]))
    print(wrap_field("  TRUTH 2:", item["truths"][1]))
    print(wrap_field("  LIE:    ", item["lie"]))
    print()
    print(wrap_field("  EXPLAIN:", item["explanation"]))
    print()
    tags = ", ".join(item.get("tags", [])) or "(none)"
    print(
        f"  META:    difficulty={item.get('difficulty', 'medium')}  tags=[{tags}]  "
        f"author={item.get('author', '?')}"
    )
    sources = item.get("sources") or []
    if sources:
        print(f"  SOURCES: {sources[0]}")
        for s in sources[1:]:
            print(f"           {s}")
    else:
        print("  SOURCES: (none)")
    print(f"  CHECKS:  anti-spoiler={spoiler}  maxJaccard={jacc}  lengthGap={gap} chars")
    subs = chk.get("subdomains")
    if subs:
        print(f"  DOMAINS: T1={subs.get('truth1', '?')}  T2={subs.get('truth2', '?')}  LIE={subs.get('lie', '?')}")
    refl = chk.get("contentReflection")
    if refl:
        rstat = "PASS" if refl.get("passed") else "REVIEW"
        print(
            f"  REFLECT: {rstat}  meaningful={refl.get('allMeaningful')}  "
            f"category={refl.get('allCategoryRelevant')}  noNav={refl.get('noJunkOrNav')}  "
            f"noTaut={refl.get('noTautology')}  noDangling={refl.get('noDanglingContext')}"
        )
        if refl.get("issues"):
            print(wrap_field("  RFLAGS: ", "; ".join(refl["issues"])))
    if chk.get("hardIssues"):
        print(wrap_field("  ISSUES: ", "; ".join(chk["hardIssues"])))
    if chk.get("warnings"):
        print(wrap_field("  WARN:   ", "; ".join(chk["warnings"])))
    if rev.get("notes"):
        print(wrap_field("  NOTES:  ", rev["notes"]))
    print("=" * 86)


def count_statuses(batch: dict) -> dict[str, int]:
    counts = {"pending": 0, "approved": 0, "rejected": 0, "needs_edit": 0, "merged": 0}
    for item in batch.get("candidates", []):
        if not isinstance(item, dict):
            continue
        raw_rev = item.get("review")
        rev = raw_rev if isinstance(raw_rev, dict) else {}
        if rev.get("mergedPuzzleId"):
            counts["merged"] += 1
        else:
            d = rev.get("decision") or "pending"
            counts[d] = counts.get(d, 0) + 1
    return counts


def count_audit_statuses(doc: dict) -> dict[str, int]:
    counts = {"pending": 0, "approved": 0, "retired": 0, "research": 0}
    cats = doc.get("categories")
    if not isinstance(cats, dict):
        return counts
    for items in cats.values():
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            raw_rev = item.get("review")
            rev = raw_rev if isinstance(raw_rev, dict) else {}
            st = rev.get("status") or "pending"
            counts[st] = counts.get(st, 0) + 1
    return counts


def discover_review_files(root: Path, include_reviewed: bool = False) -> list[dict]:
    root = Path(root)
    review_dir = root / "data" / "review"
    if not review_dir.is_dir():
        return []
    entries: list[dict] = []
    for fp in sorted(review_dir.rglob("*.json")):
        try:
            batch = json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(batch, dict):
            continue
        if is_context_audit(batch):
            c = count_audit_statuses(batch)
            needs_review = c["pending"]
            unmerged = c["pending"] + c["research"] + c["approved"]
            shown_count = unmerged if include_reviewed else needs_review
            if shown_count <= 0:
                continue
            entries.append({
                "path": fp,
                "relPath": str(fp.relative_to(review_dir)),
                "reviewType": "context-audit",
                "categoryId": "all-audit",
                "needsReview": needs_review,
                "unmerged": unmerged,
                "counts": c,
            })
            continue
        if not isinstance(batch.get("candidates"), list):
            continue
        c = count_statuses(batch)
        needs_review = c["pending"] + c["needs_edit"]
        unmerged = needs_review + c["approved"] + c["rejected"]
        shown_count = unmerged if include_reviewed else needs_review
        if shown_count <= 0:
            continue
        entries.append({
            "path": fp,
            "relPath": str(fp.relative_to(review_dir)),
            "reviewType": "curation",
            "categoryId": batch.get("categoryId", "?"),
            "needsReview": needs_review,
            "unmerged": unmerged,
            "counts": c,
        })
    return entries


def format_entry_line(entry: dict, num: int, include_reviewed: bool = False) -> str:
    c = entry.get("counts", {})
    cnt = entry["unmerged"] if include_reviewed else entry["needsReview"]
    noun = "item" if cnt == 1 else "items"
    is_audit = entry.get("reviewType") == "context-audit" or (
        "research" in c and "needs_edit" not in c
    )
    if is_audit:
        detail = (
            f"pending={c.get('pending', 0)} research={c.get('research', 0)} "
            f"appr={c.get('approved', 0)} ret={c.get('retired', 0)}"
        )
    else:
        detail = f"pending={c.get('pending', 0)}"
        if c.get("needs_edit", 0):
            detail += f" edit={c['needs_edit']}"
        if c.get("approved", 0):
            detail += f" appr={c['approved']}"
        if c.get("rejected", 0):
            detail += f" rej={c['rejected']}"
        if c.get("merged", 0):
            detail += f" merged={c['merged']}"
    return f"{num:2d}. {entry['relPath']:<38} [{entry['categoryId']:<10}]  {cnt:2d} {noun:<5}  ({detail})"


def select_with_prompt(entries: list[dict], include_reviewed: bool = False) -> Path | None:
    heading = "Files with unmerged items:" if include_reviewed else "Files requiring review:"
    print(f"\n{heading}")
    print("-" * 92)
    for idx, entry in enumerate(entries, 1):
        print("  " + format_entry_line(entry, idx, include_reviewed=include_reviewed))
    print("-" * 92)
    while True:
        try:
            raw = input(f"Select file [1-{len(entries)}] (or q to quit): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if raw in ("q", "quit", ""):
            return None
        if raw.isdigit():
            choice = int(raw)
            if 1 <= choice <= len(entries):
                return entries[choice - 1]["path"]
        print(f"  Please enter a number from 1 to {len(entries)}, or q to quit.")


def _curses_menu(stdscr, entries: list[dict], include_reviewed: bool) -> Path | None:
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    stdscr.keypad(True)
    if curses.has_colors():
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)
        curses.init_pair(2, curses.COLOR_CYAN, -1)

    selected = 0
    scroll = 0
    num_buf = ""

    while True:
        stdscr.erase()
        max_y, max_x = stdscr.getmaxyx()
        if max_y < 6 or max_x < 30:
            raise curses.error("Terminal too small for interactive menu")

        title = (
            "CORVUS TRIVIA REVIEW — SELECT A BATCH (unmerged)"
            if include_reviewed
            else "CORVUS TRIVIA REVIEW — FILES REQUIRING REVIEW"
        )
        help_line = "↑/↓ or j/k: Move   PgUp/PgDn: Scroll   1-N: Jump   Enter: Review   q: Quit"
        stdscr.addnstr(0, 0, title, max_x - 1, curses.A_BOLD | (curses.color_pair(2) if curses.has_colors() else 0))
        stdscr.addnstr(1, 0, help_line, max_x - 1, curses.A_DIM)
        stdscr.addnstr(2, 0, "-" * min(max_x - 1, 92), max_x - 1)

        list_top = 3
        footer_y = max_y - 1
        visible_rows = max(1, footer_y - list_top - 1)

        if selected < scroll:
            scroll = selected
        elif selected >= scroll + visible_rows:
            scroll = selected - visible_rows + 1

        end = min(len(entries), scroll + visible_rows)
        for row_idx, entry_idx in enumerate(range(scroll, end)):
            prefix = "▸ " if entry_idx == selected else "  "
            line = prefix + format_entry_line(entries[entry_idx], entry_idx + 1, include_reviewed=include_reviewed)
            attr = (curses.color_pair(1) | curses.A_BOLD) if (entry_idx == selected and curses.has_colors()) else (
                curses.A_REVERSE if entry_idx == selected else 0
            )
            stdscr.addnstr(list_top + row_idx, 0, line.ljust(min(max_x - 1, 96)), max_x - 1, attr)

        scroll_hint = f"Showing {scroll + 1}-{end} of {len(entries)}"
        if num_buf:
            scroll_hint += f"   |   Jump: {num_buf}"
        stdscr.addnstr(footer_y, 0, scroll_hint, max_x - 1, curses.A_DIM)
        stdscr.refresh()

        ch = stdscr.getch()
        if ch in (ord("q"), ord("Q"), 27):  # q or Esc
            return None
        elif ch in (curses.KEY_UP, ord("k"), ord("K")):
            num_buf = ""
            selected = (selected - 1) % len(entries)
        elif ch in (curses.KEY_DOWN, ord("j"), ord("J")):
            num_buf = ""
            selected = (selected + 1) % len(entries)
        elif ch == curses.KEY_PPAGE:
            num_buf = ""
            selected = max(0, selected - visible_rows)
        elif ch == curses.KEY_NPAGE:
            num_buf = ""
            selected = min(len(entries) - 1, selected + visible_rows)
        elif ch == curses.KEY_HOME:
            num_buf = ""
            selected = 0
        elif ch == curses.KEY_END:
            num_buf = ""
            selected = len(entries) - 1
        elif ch in (curses.KEY_BACKSPACE, 127, 8):
            num_buf = num_buf[:-1]
            if num_buf.isdigit() and 1 <= int(num_buf) <= len(entries):
                selected = int(num_buf) - 1
        elif ord("0") <= ch <= ord("9"):
            candidate_buf = num_buf + chr(ch)
            val = int(candidate_buf)
            if 1 <= val <= len(entries):
                num_buf = candidate_buf
                selected = val - 1
            elif 1 <= int(chr(ch)) <= len(entries):
                num_buf = chr(ch)
                selected = int(num_buf) - 1
        elif ch in (curses.KEY_ENTER, 10, 13):
            return entries[selected]["path"]


def select_batch_interactive(root: Path, include_reviewed: bool = False, force_prompt: bool = False) -> Path | None:
    entries = discover_review_files(root, include_reviewed=include_reviewed)
    if not entries:
        msg = "No unmerged review files found" if include_reviewed else "No files currently have items requiring review"
        print(f"{msg} in {root / 'data' / 'review'}.")
        return None

    if not force_prompt and sys.stdin.isatty() and sys.stdout.isatty():
        try:
            return curses.wrapper(_curses_menu, entries, include_reviewed)
        except Exception:
            pass
    return select_with_prompt(entries, include_reviewed=include_reviewed)


def print_summary(batch_path: Path, batch: dict) -> None:
    c = count_statuses(batch)
    print()
    print(
        f"Summary for {batch_path.name}: "
        f"approved={c['approved']}  rejected={c['rejected']}  "
        f"pending={c['pending']}  needs_edit={c['needs_edit']}  merged={c['merged']}"
    )
    if c["approved"] > 0:
        print("\nReady to merge approved sets with:")
        print(f"  python3 scripts/curate_sets.py merge {batch_path}")
        print("  # or publish directly as verified:")
        print(f"  python3 scripts/curate_sets.py merge {batch_path} --mark-verified")


def save_audit_file(json_path: Path, doc: dict) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def print_audit_summary(batch_path: Path, doc: dict) -> None:
    c = count_audit_statuses(doc)
    print()
    print(
        f"Summary for {batch_path.name}: "
        f"approved={c['approved']}  retired={c['retired']}  "
        f"research={c['research']}  pending={c['pending']}"
    )


def _ensure_audit_review(item: dict) -> dict:
    rev = item.get("review")
    if not isinstance(rev, dict):
        rev = {"status": "pending", "reviewedAt": None, "notes": ""}
        item["review"] = rev
    else:
        if rev.get("status") is None:
            rev["status"] = "pending"
        rev.setdefault("reviewedAt", None)
        if rev.get("notes") is None:
            rev["notes"] = ""
    return rev


def display_audit_item(item: dict, idx: int, total: int, cat_id: str, color_enabled: bool = False) -> None:
    raw_rev = item.get("review")
    rev = raw_rev if isinstance(raw_rev, dict) else {}
    rev_status = str(rev.get("status") or "pending").upper()
    puzzle_status = item.get("puzzleStatus", "?")
    puzzle_id = item.get("puzzleId", "?")

    flags_by_field: dict[str, list[dict]] = {}
    raw_flags = item.get("flaggedStatements")
    if isinstance(raw_flags, list):
        for flag in raw_flags:
            if isinstance(flag, dict):
                flags_by_field.setdefault(str(flag.get("field", "")), []).append(flag)

    print()
    print("=" * 86)
    header = (
        f"[{idx}/{total}] {puzzle_id}  |  Category: {cat_id}  |  "
        f"Puzzle: {puzzle_status}  |  Review: {rev_status}"
    )
    if color_enabled:
        print(f"{ANSI_CYAN_BOLD}{header}{ANSI_RESET}")
    else:
        print(header)
    print("-" * 86)

    truths = item.get("truths") or ["", ""]
    t1 = truths[0] if len(truths) > 0 else ""
    t2 = truths[1] if len(truths) > 1 else ""
    lie = item.get("lie", "")

    stmt_rows = (
        ("truths[0]", "TRUTH 1:", t1),
        ("truths[1]", "TRUTH 2:", t2),
        ("lie", "LIE:    ", lie),
    )
    for field_key, label_name, text in stmt_rows:
        flags = flags_by_field.get(field_key, [])
        if flags:
            label = f">> [FLAGGED] {label_name}"
            ansi = ANSI_RED_BOLD if color_enabled else ""
            print(wrap_field(label, text, ansi_prefix=ansi))
            for f in flags:
                f_field = f.get("field", field_key)
                f_type = f.get("issueType", "other")
                f_reason = f.get("reason", "")
                reason_ansi = ANSI_YELLOW if color_enabled else ""
                print(
                    wrap_field(
                        "   -> REASON:",
                        f"[{f_field}] ({f_type}) {f_reason}",
                        ansi_prefix=reason_ansi,
                    )
                )
        else:
            label = f"             {label_name}"
            print(wrap_field(label, text))

    print()
    print(wrap_field("  EXPLAIN:", item.get("explanation", "")))
    print()
    tags = ", ".join(item.get("tags") or []) or "(none)"
    print(
        f"  META:    difficulty={item.get('difficulty', 'medium')}  tags=[{tags}]  "
        f"author={item.get('author', '?')}"
    )
    sources = item.get("sources") or []
    if sources:
        print(f"  SOURCES: {sources[0]}")
        for s in sources[1:]:
            print(f"           {s}")
    else:
        print("  SOURCES: (none)")
    notes = rev.get("notes", "")
    print(wrap_field("  NOTES:  ", notes if notes else "(none)"))
    print("=" * 86)


def _load_manifest_and_live_statuses(root: Path) -> tuple[set[str], dict[str, dict[str, str]], dict[str, Path]]:
    manifest_path = root / "data" / "categories.json"
    manifest_cats: set[str] = set()
    live_statuses: dict[str, dict[str, str]] = {}
    cat_files: dict[str, Path] = {}
    if not manifest_path.is_file():
        return manifest_cats, live_statuses, cat_files
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:
        return manifest_cats, live_statuses, cat_files
    for cat in manifest.get("categories", []):
        if not isinstance(cat, dict) or not isinstance(cat.get("id"), str):
            continue
        cid = cat["id"]
        manifest_cats.add(cid)
        rel_file = cat.get("file")
        if not isinstance(rel_file, str):
            continue
        cpath = root / rel_file
        cat_files[cid] = cpath
        if cpath.is_file():
            try:
                cdoc = json.loads(cpath.read_text(encoding="utf-8"))
                live_statuses[cid] = {
                    p["id"]: p.get("status", "")
                    for p in cdoc.get("puzzles", [])
                    if isinstance(p, dict) and isinstance(p.get("id"), str)
                }
            except Exception:
                live_statuses[cid] = {}
    return manifest_cats, live_statuses, cat_files


def retire_puzzle(root: Path, cat_id: str, puzzle_id: str) -> bool:
    manifest_path = root / "data" / "categories.json"
    if not manifest_path.is_file():
        print(f"ERROR: manifest not found: {manifest_path}", file=sys.stderr)
        return False
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: failed to read {manifest_path}: {exc}", file=sys.stderr)
        return False

    cat_entry = next(
        (c for c in manifest.get("categories", []) if isinstance(c, dict) and c.get("id") == cat_id),
        None,
    )
    if not cat_entry or not isinstance(cat_entry.get("file"), str):
        print(f"ERROR: category '{cat_id}' not found in {manifest_path}", file=sys.stderr)
        return False

    cat_path = root / cat_entry["file"]
    if not cat_path.is_file():
        print(f"ERROR: category file not found: {cat_path}", file=sys.stderr)
        return False
    try:
        cat_doc = json.loads(cat_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: invalid JSON in {cat_path}: {exc}", file=sys.stderr)
        return False

    puzzles = cat_doc.get("puzzles")
    if not isinstance(puzzles, list):
        print(f"ERROR: invalid puzzles array in {cat_path}", file=sys.stderr)
        return False

    puzzle = next((p for p in puzzles if isinstance(p, dict) and p.get("id") == puzzle_id), None)
    if puzzle is None:
        print(f"ERROR: puzzle '{puzzle_id}' not found in {cat_path}", file=sys.stderr)
        return False

    chals_dir = root / "data" / "challenges"
    if chals_dir.is_dir():
        for fp in sorted(chals_dir.glob("*.json")):
            if fp.name == "index.json":
                continue
            try:
                cdoc = json.loads(fp.read_text(encoding="utf-8"))
            except Exception:
                continue
            puzzle_ids = cdoc.get("puzzleIds") if isinstance(cdoc, dict) else None
            if isinstance(puzzle_ids, list) and puzzle_id in puzzle_ids:
                print(
                    f"WARN: puzzle '{puzzle_id}' is referenced by active challenge "
                    f"'{cdoc.get('id', fp.stem)}' ({fp.relative_to(root)})."
                )

    if puzzle.get("status") != "retired":
        puzzle["status"] = "retired"
        cat_path.write_text(json.dumps(cat_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    sync_errors, _warnings = validate_repo(root, sync_counts=True)
    if sync_errors:
        for err in sync_errors:
            print(f"WARN: count sync note: {err}")

    return True


def review_context_audit(
    batch_path: Path,
    doc: dict,
    include_reviewed: bool = False,
    root: Path = DEFAULT_ROOT,
    category: str | None = None,
    color: str = "auto",
) -> int:
    root = Path(root)
    cats_map = doc.get("categories")
    if not isinstance(cats_map, dict):
        print(f"ERROR: invalid context-audit categories map in {batch_path}", file=sys.stderr)
        return 1

    manifest_cats, live_statuses, _cat_files = _load_manifest_and_live_statuses(root)
    valid_cats = manifest_cats | set(cats_map.keys())
    if category is not None and category not in valid_cats:
        print(
            f"ERROR: unknown category '{category}'. Valid: {', '.join(sorted(valid_cats)) or '(none)'}",
            file=sys.stderr,
        )
        return 1

    color_enabled = resolve_color(color)
    queue: list[tuple[str, dict]] = []
    for cat_key, items in cats_map.items():
        if category is not None and cat_key != category:
            continue
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            rev = _ensure_audit_review(item)
            rev_status = rev.get("status") or "pending"
            cid = item.get("categoryId") or cat_key
            pid = item.get("puzzleId")
            live_status = live_statuses.get(cid, {}).get(pid)
            if rev_status == "retired" or live_status == "retired":
                continue
            if include_reviewed or rev_status == "pending":
                queue.append((cid, item))

    if not queue:
        cat_note = f" for category '{category}'" if category else ""
        print(
            f"Nothing to review in {batch_path.name}{cat_note} "
            "(pass --include-reviewed to revisit approved/research items; retired items are always skipped)."
        )
        print_audit_summary(batch_path, doc)
        return 0

    print(f"\nReviewing {len(queue)} flagged puzzle(s) in {batch_path}.")
    print("Controls: [a] Approve   [r] Retire   [f] Research   [n] Note   [s] Skip   [q] Quit & save")

    try:
        for idx, (cid, item) in enumerate(queue, 1):
            display_audit_item(item, idx, len(queue), cid, color_enabled=color_enabled)
            pid = item.get("puzzleId", "?")
            while True:
                try:
                    raw = input(
                        "Decision [a=Approve / r=Retire / f=Research / n=Note / s=Skip / q=Quit]: "
                    ).strip().lower()
                except EOFError:
                    print("\nInput closed; saving progress.")
                    print_audit_summary(batch_path, doc)
                    return 0

                if raw in ("a", "approve"):
                    rev = _ensure_audit_review(item)
                    rev["status"] = "approved"
                    rev["reviewedAt"] = utc_iso_str()
                    doc["updatedAt"] = utc_date_str()
                    save_audit_file(batch_path, doc)
                    print(f"  -> {pid} marked APPROVED (saved; kept active in {cid}).")
                    break
                elif raw in ("r", "retire"):
                    if not retire_puzzle(root, cid, pid):
                        print("  -> Retire failed; review file left unchanged. Choose another action.")
                        continue
                    rev = _ensure_audit_review(item)
                    item["puzzleStatus"] = "retired"
                    rev["status"] = "retired"
                    rev["reviewedAt"] = utc_iso_str()
                    doc["updatedAt"] = utc_date_str()
                    save_audit_file(batch_path, doc)
                    print(f"  -> {pid} marked RETIRED in {cid} and counts synced (saved).")
                    break
                elif raw in ("f", "research"):
                    rev = _ensure_audit_review(item)
                    rev["status"] = "research"
                    rev["reviewedAt"] = utc_iso_str()
                    doc["updatedAt"] = utc_date_str()
                    save_audit_file(batch_path, doc)
                    print(f"  -> {pid} marked RESEARCH (saved).")
                    break
                elif raw in ("n", "note"):
                    try:
                        note = input("  Enter note (blank to clear): ").strip()
                    except EOFError:
                        print_audit_summary(batch_path, doc)
                        return 0
                    rev = _ensure_audit_review(item)
                    rev["notes"] = note
                    doc["updatedAt"] = utc_date_str()
                    save_audit_file(batch_path, doc)
                    print("  -> Note saved.")
                    continue
                elif raw in ("s", "skip", ""):
                    print(f"  -> {pid} skipped (unchanged).")
                    break
                elif raw in ("q", "quit"):
                    print("Stopping review; all decisions so far have been saved.")
                    print_audit_summary(batch_path, doc)
                    return 0
                else:
                    print("  Please enter a (Approve), r (Retire), f (Research), n (Note), s (Skip), or q (Quit).")
    except KeyboardInterrupt:
        print("\nInterrupted; all prior decisions have been saved.")

    print_audit_summary(batch_path, doc)
    return 0


def review_batch(
    batch_path: Path,
    include_reviewed: bool = False,
    root: Path = DEFAULT_ROOT,
    category: str | None = None,
    color: str = "auto",
) -> int:
    batch_path = Path(batch_path)
    if not batch_path.is_file():
        print(f"ERROR: review file not found: {batch_path}", file=sys.stderr)
        return 1

    try:
        batch = json.loads(batch_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: invalid JSON in {batch_path}: {exc}", file=sys.stderr)
        return 1

    if is_context_audit(batch):
        return review_context_audit(
            batch_path,
            batch,
            include_reviewed=include_reviewed,
            root=root,
            category=category,
            color=color,
        )

    candidates = batch.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        print(f"ERROR: no candidates found in {batch_path}", file=sys.stderr)
        return 1

    queue = []
    for item in candidates:
        if not isinstance(item, dict):
            continue
        rev = item.get("review")
        if not isinstance(rev, dict):
            rev = {"decision": "pending", "notes": ""}
            item["review"] = rev
        if rev.get("mergedPuzzleId"):
            continue
        if include_reviewed or (rev.get("decision") or "pending") in ("pending", "needs_edit"):
            queue.append(item)

    if not queue:
        print(f"Nothing to review in {batch_path.name} (pass --include-reviewed to revisit decided items).")
        print_summary(batch_path, batch)
        return 0

    print(
        f"\nReviewing {len(queue)} set(s) in {batch_path} "
        f"(category: {batch.get('categoryId', '?')})."
    )
    print("Controls: [a] Approve   [r] Reject   [s] Skip   [n] Note   [q] Quit & save")

    try:
        for idx, item in enumerate(queue, 1):
            display_item(item, idx, len(queue), batch.get("categoryId", "?"))
            while True:
                try:
                    raw = input("Decision [a=Approve / r=Reject / s=Skip / n=Note / q=Quit]: ").strip().lower()
                except EOFError:
                    print("\nInput closed; saving progress.")
                    print_summary(batch_path, batch)
                    return 0

                if raw in ("a", "approve"):
                    item["review"]["decision"] = "approved"
                    save_batch_files(batch_path, batch)
                    print(f"  -> {item['reviewId']} marked APPROVED (saved).")
                    break
                elif raw in ("r", "reject"):
                    item["review"]["decision"] = "rejected"
                    save_batch_files(batch_path, batch)
                    print(f"  -> {item['reviewId']} marked REJECTED (saved).")
                    break
                elif raw in ("s", "skip", ""):
                    print(f"  -> {item['reviewId']} skipped (unchanged).")
                    break
                elif raw in ("n", "note"):
                    try:
                        note = input("  Enter note (blank to clear): ").strip()
                    except EOFError:
                        print_summary(batch_path, batch)
                        return 0
                    item["review"]["notes"] = note
                    save_batch_files(batch_path, batch)
                    print("  -> Note saved.")
                    continue
                elif raw in ("q", "quit"):
                    print("Stopping review; all decisions so far have been saved.")
                    print_summary(batch_path, batch)
                    return 0
                else:
                    print("  Please enter a (Approve), r (Reject), s (Skip), n (Note), or q (Quit).")
    except KeyboardInterrupt:
        print("\nInterrupted; all prior decisions have been saved.")

    print_summary(batch_path, batch)
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Interactively select a review batch or context audit and record decisions."
    )
    parser.add_argument(
        "batch",
        nargs="?",
        type=Path,
        default=None,
        help="Optional path to a review batch or context-audit JSON (omit to pick from a menu)",
    )
    parser.add_argument(
        "--audit",
        action="store_true",
        help="Open <root>/data/review/context-audit-review.json directly",
    )
    parser.add_argument(
        "--category",
        default=None,
        help="Optional category filter in context-audit mode (e.g., history)",
    )
    parser.add_argument(
        "--color",
        choices=["auto", "always", "never"],
        default="auto",
        help="Control ANSI color highlighting in context-audit mode (default: auto)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all files needing review as a numbered prompt and launch the selected file",
    )
    parser.add_argument(
        "--menu",
        action="store_true",
        help="Show a scrollable interactive menu of files needing review (default when batch is omitted)",
    )
    parser.add_argument(
        "--include-reviewed",
        action="store_true",
        help="Also include already reviewed items (merged/retired items are always skipped)",
    )
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()

    if args.audit and args.batch is not None:
        parser.error("--audit cannot be used together with a positional batch path")

    if args.audit:
        audit_path = args.root / "data" / "review" / "context-audit-review.json"
        sys.exit(
            review_batch(
                audit_path,
                include_reviewed=args.include_reviewed,
                root=args.root,
                category=args.category,
                color=args.color,
            )
        )

    if args.batch is not None and not (args.list or args.menu):
        sys.exit(
            review_batch(
                args.batch,
                include_reviewed=args.include_reviewed,
                root=args.root,
                category=args.category,
                color=args.color,
            )
        )

    while True:
        chosen = select_batch_interactive(
            args.root,
            include_reviewed=args.include_reviewed,
            force_prompt=bool(args.list and not args.menu),
        )
        if chosen is None:
            sys.exit(0)
        rc = review_batch(
            chosen,
            include_reviewed=args.include_reviewed,
            root=args.root,
            category=args.category,
            color=args.color,
        )
        if rc != 0:
            sys.exit(rc)
        try:
            again = input("\nPress Enter to return to the review menu (or q to quit): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(0)
        if again in ("q", "quit"):
            sys.exit(0)


if __name__ == "__main__":
    main()
