#!/usr/bin/env python3
"""Zero-dependency validator for Corvus's JSON trivia bank and challenge sets.

Usage:
    python3 scripts/validate_bank.py
    python3 scripts/validate_bank.py --sync-counts
    python3 scripts/validate_bank.py --root /path/to/repo
"""

import argparse
import json
import re
import sys
from pathlib import Path

CAT_ID_RE = re.compile(r"^[a-z][a-z0-9-]*$")
PREFIX_RE = re.compile(r"^[a-z]{2,5}$")
PUZZLE_ID_RE = re.compile(r"^([a-z]{2,5})-([0-9]{4,})$")
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
CHAL_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")

VALID_DIFFICULTIES = {"easy", "medium", "hard"}
VALID_STATUSES = {"draft", "verified", "retired"}
VALID_CHALLENGE_TYPES = {"daily", "event", "pack"}
ALLOWED_PUZZLE_KEYS = {
    "id", "truths", "lie", "explanation", "tags",
    "difficulty", "status", "sources", "author", "createdAt",
}
REQUIRED_PUZZLE_KEYS = {"id", "truths", "lie", "explanation", "tags", "difficulty", "status"}
ALLOWED_CHAL_KEYS = {
    "schemaVersion", "id", "type", "date", "categoryId",
    "title", "description", "shuffleSeed", "puzzleIds", "createdBy",
}


def norm(text: str) -> str:
    return " ".join(str(text).lower().strip().split())


def load_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{path}: invalid JSON ({exc})")
        return None


def validate_repo(root: Path, sync_counts: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    data_dir = root / "data"
    manifest_path = data_dir / "categories.json"
    cats_dir = data_dir / "categories"
    chals_dir = data_dir / "challenges"
    chal_index_path = chals_dir / "index.json"
    schema_dir = data_dir / "schema"

    # Validate schema files parse cleanly
    if schema_dir.is_dir():
        for sp in sorted(schema_dir.glob("*.json")):
            load_json(sp, errors)

    # 1. Load & validate categories.json
    manifest = load_json(manifest_path, errors)
    if not isinstance(manifest, dict):
        return errors, warnings
    if manifest.get("schemaVersion") != 1:
        errors.append(f"{manifest_path}: schemaVersion must be 1")
    cats = manifest.get("categories")
    if not isinstance(cats, list) or not cats:
        errors.append(f"{manifest_path}: 'categories' must be a non-empty array")
        return errors, warnings

    seen_cat_ids: set[str] = set()
    seen_prefixes: set[str] = set()
    declared_files: set[Path] = set()
    global_puzzles: dict[str, str] = {}  # puzzle_id -> cat_id
    global_lies: dict[str, str] = {}     # norm(lie) -> puzzle_id
    manifest_dirty = False

    for idx, cat in enumerate(cats):
        label = f"categories[{idx}]"
        if not isinstance(cat, dict):
            errors.append(f"{manifest_path}: {label} must be an object")
            continue
        cid = cat.get("id")
        prefix = cat.get("prefix")
        rel_file = cat.get("file")

        if not isinstance(cid, str) or not CAT_ID_RE.match(cid):
            errors.append(f"{manifest_path}: {label}.id '{cid}' is invalid")
            continue
        if cid in seen_cat_ids:
            errors.append(f"{manifest_path}: duplicate category id '{cid}'")
        seen_cat_ids.add(cid)

        if not isinstance(prefix, str) or not PREFIX_RE.match(prefix):
            errors.append(f"{manifest_path}: {label}.prefix '{prefix}' must be 2-5 lowercase letters")
        elif prefix in seen_prefixes:
            errors.append(f"{manifest_path}: duplicate category prefix '{prefix}'")
        else:
            seen_prefixes.add(prefix)

        for req_str in ("name", "icon", "description", "file"):
            if not isinstance(cat.get(req_str), str) or not cat[req_str].strip():
                errors.append(f"{manifest_path}: {cid}.{req_str} must be a non-empty string")
        if not isinstance(cat.get("enabled"), bool):
            errors.append(f"{manifest_path}: {cid}.enabled must be a boolean")

        if not isinstance(rel_file, str):
            continue
        cat_path = (root / rel_file).resolve()
        declared_files.add(cat_path)
        if not cat_path.is_file():
            errors.append(f"{manifest_path}: category '{cid}' references missing file '{rel_file}'")
            continue

        # 2. Validate category JSON file
        cat_doc = load_json(cat_path, errors)
        if not isinstance(cat_doc, dict):
            continue
        if cat_doc.get("schemaVersion") != 1:
            errors.append(f"{rel_file}: schemaVersion must be 1")
        if cat_doc.get("categoryId") != cid:
            errors.append(f"{rel_file}: categoryId '{cat_doc.get('categoryId')}' does not match manifest id '{cid}'")

        puzzles = cat_doc.get("puzzles")
        if not isinstance(puzzles, list):
            errors.append(f"{rel_file}: 'puzzles' must be an array")
            continue

        counts = {"total": 0, "verified": 0, "draft": 0, "retired": 0}
        for p_idx, p in enumerate(puzzles):
            plabel = f"{rel_file}: puzzles[{p_idx}]"
            if not isinstance(p, dict):
                errors.append(f"{plabel} must be an object")
                continue

            missing = REQUIRED_PUZZLE_KEYS - set(p.keys())
            if missing:
                errors.append(f"{plabel}: missing required keys {sorted(missing)}")
            extra = set(p.keys()) - ALLOWED_PUZZLE_KEYS
            if extra:
                errors.append(f"{plabel}: unexpected keys {sorted(extra)}")

            pid = p.get("id")
            if not isinstance(pid, str):
                errors.append(f"{plabel}: 'id' must be a string")
                continue
            m = PUZZLE_ID_RE.match(pid)
            if not m:
                errors.append(f"{plabel}: invalid id format '{pid}' (expected <prefix>-<4+ digits>)")
            elif isinstance(prefix, str) and m.group(1) != prefix:
                errors.append(f"{plabel}: id '{pid}' prefix '{m.group(1)}' != category prefix '{prefix}'")
            if pid in global_puzzles:
                errors.append(f"{plabel}: duplicate puzzle id '{pid}' (already in '{global_puzzles[pid]}')")
            else:
                global_puzzles[pid] = cid

            truths = p.get("truths")
            if (
                not isinstance(truths, list)
                or len(truths) != 2
                or not all(isinstance(t, str) and len(t.strip()) >= 5 for t in truths)
            ):
                errors.append(f"{plabel} ({pid}): 'truths' must contain exactly 2 strings (min length 5)")
                truth_norms = set()
            else:
                truth_norms = {norm(t) for t in truths}
                if len(truth_norms) != 2:
                    errors.append(f"{plabel} ({pid}): 'truths' contains duplicate statements")

            lie = p.get("lie")
            if not isinstance(lie, str) or len(lie.strip()) < 5:
                errors.append(f"{plabel} ({pid}): 'lie' must be a string (min length 5)")
            else:
                lie_n = norm(lie)
                if lie_n in truth_norms:
                    errors.append(f"{plabel} ({pid}): 'lie' duplicates one of the 'truths'")
                if lie_n in global_lies:
                    errors.append(f"{plabel} ({pid}): duplicate lie text (matches '{global_lies[lie_n]}')")
                else:
                    global_lies[lie_n] = pid

            exp = p.get("explanation")
            if not isinstance(exp, str) or len(exp.strip()) < 5:
                errors.append(f"{plabel} ({pid}): 'explanation' must be a string (min length 5)")

            tags = p.get("tags")
            if not isinstance(tags, list) or not all(isinstance(t, str) and TAG_RE.match(t) for t in tags):
                errors.append(f"{plabel} ({pid}): 'tags' must be an array of lowercase slugs")
            elif len(set(tags)) != len(tags):
                errors.append(f"{plabel} ({pid}): 'tags' contains duplicates")

            diff = p.get("difficulty")
            if diff not in VALID_DIFFICULTIES:
                errors.append(f"{plabel} ({pid}): invalid difficulty '{diff}'")

            status = p.get("status")
            if status not in VALID_STATUSES:
                errors.append(f"{plabel} ({pid}): invalid status '{status}'")
            else:
                counts["total"] += 1
                counts[status] += 1

            sources = p.get("sources")
            if sources is not None:
                if not isinstance(sources, list) or not all(isinstance(s, str) and s.startswith(("http://", "https://")) for s in sources):
                    errors.append(f"{plabel} ({pid}): 'sources' must be an array of http(s) URLs")

            created = p.get("createdAt")
            if created is not None and (not isinstance(created, str) or not DATE_RE.match(created)):
                errors.append(f"{plabel} ({pid}): 'createdAt' must match YYYY-MM-DD")

        if cat.get("enabled") and counts["verified"] < 7:
            warnings.append(f"{rel_file}: only {counts['verified']} verified puzzles (need >= 7 for daily flight)")

        if cat.get("counts") != counts:
            if sync_counts:
                cat["counts"] = counts
                manifest_dirty = True
            else:
                errors.append(
                    f"{manifest_path}: {cid}.counts {cat.get('counts')} != actual {counts} "
                    f"(run with --sync-counts to update)"
                )

    if cats_dir.is_dir():
        for fp in sorted(cats_dir.glob("*.json")):
            if fp.resolve() not in declared_files:
                errors.append(f"{fp.relative_to(root)}: orphan category file not registered in data/categories.json")

    if manifest_dirty:
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Validate challenges/index.json and challenge files
    if chal_index_path.is_file():
        chal_index = load_json(chal_index_path, errors)
        if isinstance(chal_index, dict):
            if chal_index.get("schemaVersion") != 1:
                errors.append(f"{chal_index_path}: schemaVersion must be 1")
            entries = chal_index.get("challenges")
            if not isinstance(entries, list):
                errors.append(f"{chal_index_path}: 'challenges' must be an array")
            else:
                seen_chal_ids: set[str] = set()
                seen_daily_keys: set[tuple[str, str]] = set()
                indexed_files: set[Path] = set()
                for c_idx, entry in enumerate(entries):
                    elabel = f"{chal_index_path}: challenges[{c_idx}]"
                    if not isinstance(entry, dict):
                        errors.append(f"{elabel} must be an object")
                        continue
                    cid = entry.get("id")
                    cfile = entry.get("file")
                    if not isinstance(cid, str) or not CHAL_ID_RE.match(cid):
                        errors.append(f"{elabel}: invalid challenge id '{cid}'")
                        continue
                    if cid in seen_chal_ids:
                        errors.append(f"{elabel}: duplicate challenge id '{cid}'")
                    seen_chal_ids.add(cid)

                    if not isinstance(cfile, str):
                        errors.append(f"{elabel}: missing 'file'")
                        continue
                    cpath = (root / cfile).resolve()
                    indexed_files.add(cpath)
                    if not cpath.is_file():
                        errors.append(f"{elabel}: missing challenge file '{cfile}'")
                        continue

                    cdoc = load_json(cpath, errors)
                    if isinstance(cdoc, dict):
                        validate_challenge_doc(cdoc, cfile, global_puzzles, seen_cat_ids, errors)
                        if cdoc.get("id") != cid:
                            errors.append(f"{cfile}: id '{cdoc.get('id')}' != index id '{cid}'")
                        if cdoc.get("type") == "daily":
                            dk = (cdoc.get("date", ""), cdoc.get("categoryId", ""))
                            if dk in seen_daily_keys:
                                errors.append(f"{cfile}: duplicate daily challenge for {dk}")
                            seen_daily_keys.add(dk)

                for fp in sorted(chals_dir.glob("*.json")):
                    if fp.name == "index.json":
                        continue
                    if fp.resolve() not in indexed_files:
                        errors.append(f"{fp.relative_to(root)}: orphan challenge file not listed in data/challenges/index.json")

        # Also validate example challenge files if present
        examples_dir = chals_dir / "examples"
        if examples_dir.is_dir():
            for fp in sorted(examples_dir.glob("*.json")):
                cdoc = load_json(fp, errors)
                if isinstance(cdoc, dict):
                    validate_challenge_doc(cdoc, str(fp.relative_to(root)), global_puzzles, seen_cat_ids, errors)

    return errors, warnings


def validate_challenge_doc(cdoc, label, global_puzzles, seen_cat_ids, errors):
    if cdoc.get("schemaVersion") != 1:
        errors.append(f"{label}: schemaVersion must be 1")
    extra = set(cdoc.keys()) - ALLOWED_CHAL_KEYS
    if extra:
        errors.append(f"{label}: unexpected keys {sorted(extra)}")
    cid = cdoc.get("id")
    if not isinstance(cid, str) or not CHAL_ID_RE.match(cid):
        errors.append(f"{label}: invalid id '{cid}'")
    ctype = cdoc.get("type")
    if ctype not in VALID_CHALLENGE_TYPES:
        errors.append(f"{label}: invalid type '{ctype}'")
    date = cdoc.get("date")
    if ctype == "daily" and (not isinstance(date, str) or not DATE_RE.match(date)):
        errors.append(f"{label}: daily challenge requires valid YYYY-MM-DD 'date'")
    elif date is not None and (not isinstance(date, str) or not DATE_RE.match(date)):
        errors.append(f"{label}: invalid 'date' format '{date}'")
    cat_id = cdoc.get("categoryId")
    if not isinstance(cat_id, str) or (cat_id != "mixed" and cat_id not in seen_cat_ids):
        errors.append(f"{label}: unknown categoryId '{cat_id}' (use a category id or 'mixed')")
    if not isinstance(cdoc.get("title"), str) or not cdoc["title"].strip():
        errors.append(f"{label}: 'title' must be a non-empty string")
    pids = cdoc.get("puzzleIds")
    if not isinstance(pids, list) or not pids:
        errors.append(f"{label}: 'puzzleIds' must be a non-empty array")
        return
    if len(set(pids)) != len(pids):
        errors.append(f"{label}: 'puzzleIds' contains duplicate IDs")
    for pid in pids:
        if pid not in global_puzzles:
            errors.append(f"{label}: unknown puzzleId '{pid}'")
        elif cat_id != "mixed" and global_puzzles[pid] != cat_id:
            errors.append(f"{label}: puzzleId '{pid}' belongs to '{global_puzzles[pid]}', not '{cat_id}'")


def main():
    parser = argparse.ArgumentParser(description="Validate Corvus trivia bank JSON data.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--sync-counts", action="store_true", help="Update precomputed counts in data/categories.json")
    args = parser.parse_args()

    errors, warnings = validate_repo(args.root, sync_counts=args.sync_counts)
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        print(f"\nValidation FAILED with {len(errors)} error(s).", file=sys.stderr)
        sys.exit(1)
    print(f"Validation PASSED ({len(warnings)} warning(s)).")


if __name__ == "__main__":
    main()
