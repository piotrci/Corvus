#!/usr/bin/env python3
"""Interactive terminal reviewer for Corvus trivia review batches.

Modes:
  1. Scrollable menu / numbered selector (no batch argument, or --menu):
       python3 scripts/review_batch.py
       python3 scripts/review_batch.py --menu
  2. Numbered list selector (no curses, type number to pick):
       python3 scripts/review_batch.py --list
  3. Direct review of a single batch JSON:
       python3 scripts/review_batch.py data/review/physics/physics-batch2-2026-12-26.json
       python3 scripts/review_batch.py data/review/physics/physics-batch2-2026-12-26.json --include-reviewed

Progress is saved immediately to both the batch JSON and its Markdown sheet.
"""

import argparse
import curses
import json
import sys
import textwrap
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from curate_sets import save_batch_files  # noqa: E402


def wrap_field(label: str, text: str, width: int = 86) -> str:
    indent = " " * (len(label) + 1)
    wrapped = textwrap.wrap(str(text), width=max(40, width - len(label) - 1)) or [""]
    lines = [f"{label} {wrapped[0]}"]
    for extra in wrapped[1:]:
        lines.append(f"{indent}{extra}")
    return "\n".join(lines)


def display_item(item: dict, idx: int, total: int, batch_cat: str) -> None:
    rev = item.get("review", {})
    chk = rev.get("checks", {})
    status = rev.get("decision", "pending").upper()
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
        rev = item.get("review", {})
        if rev.get("mergedPuzzleId"):
            counts["merged"] += 1
        else:
            d = rev.get("decision", "pending")
            counts[d] = counts.get(d, 0) + 1
    return counts


def discover_review_files(root: Path, include_reviewed: bool = False) -> list[dict]:
    review_dir = root / "data" / "review"
    if not review_dir.is_dir():
        return []
    entries: list[dict] = []
    for fp in sorted(review_dir.rglob("*.json")):
        try:
            batch = json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(batch, dict) or not isinstance(batch.get("candidates"), list):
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
            "categoryId": batch.get("categoryId", "?"),
            "needsReview": needs_review,
            "unmerged": unmerged,
            "counts": c,
        })
    return entries


def format_entry_line(entry: dict, num: int, include_reviewed: bool = False) -> str:
    c = entry["counts"]
    cnt = entry["unmerged"] if include_reviewed else entry["needsReview"]
    noun = "item" if cnt == 1 else "items"
    detail = f"pending={c['pending']}"
    if c["needs_edit"]:
        detail += f" edit={c['needs_edit']}"
    if c["approved"]:
        detail += f" appr={c['approved']}"
    if c["rejected"]:
        detail += f" rej={c['rejected']}"
    if c["merged"]:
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


def review_batch(batch_path: Path, include_reviewed: bool = False) -> int:
    if not batch_path.is_file():
        print(f"ERROR: review file not found: {batch_path}", file=sys.stderr)
        return 1

    try:
        batch = json.loads(batch_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: invalid JSON in {batch_path}: {exc}", file=sys.stderr)
        return 1

    candidates = batch.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        print(f"ERROR: no candidates found in {batch_path}", file=sys.stderr)
        return 1

    queue = []
    for item in candidates:
        rev = item.setdefault("review", {"decision": "pending", "notes": ""})
        if rev.get("mergedPuzzleId"):
            continue
        if include_reviewed or rev.get("decision", "pending") in ("pending", "needs_edit"):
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
        description="Interactively select a review batch and approve, reject, or skip sets."
    )
    parser.add_argument(
        "batch",
        nargs="?",
        type=Path,
        default=None,
        help="Optional path to data/review/<category>/<batch>.json (omit to pick from a menu)",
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
        help="Also include items already marked approved or rejected (merged items are always skipped)",
    )
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()

    if args.batch is not None and not (args.list or args.menu):
        sys.exit(review_batch(args.batch, include_reviewed=args.include_reviewed))

    while True:
        chosen = select_batch_interactive(
            args.root,
            include_reviewed=args.include_reviewed,
            force_prompt=bool(args.list and not args.menu),
        )
        if chosen is None:
            sys.exit(0)
        rc = review_batch(chosen, include_reviewed=args.include_reviewed)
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
