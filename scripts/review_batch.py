#!/usr/bin/env python3
"""Interactive terminal reviewer for Corvus trivia review batches.

Displays each puzzle set one by one and lets you Approve, Reject, or Skip.
Progress is saved immediately to both the batch JSON and its Markdown sheet.

Usage:
    python3 scripts/review_batch.py data/review/physics/physics-2026-12-26.json
    python3 scripts/review_batch.py data/review/physics/physics-2026-12-26.json --include-reviewed
"""

import argparse
import json
import sys
import textwrap
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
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
        print(f"  # or publish directly as verified:")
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
    parser = argparse.ArgumentParser(description="Interactively approve, reject, or skip sets in a review JSON file.")
    parser.add_argument("batch", type=Path, help="Path to data/review/<category>/<batch>.json")
    parser.add_argument(
        "--include-reviewed",
        action="store_true",
        help="Also show items already marked approved or rejected (merged items are always skipped)",
    )
    args = parser.parse_args()
    sys.exit(review_batch(args.batch, include_reviewed=args.include_reviewed))


if __name__ == "__main__":
    main()
