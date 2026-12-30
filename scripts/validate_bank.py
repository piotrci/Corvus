#!/usr/bin/env python3
"""Zero-dependency validator for Corvus's JSON trivia bank and challenge sets.

Checks performed:
  - Valid JSON syntax for all files under data/ (including data/schema/*.json)
  - Manifest consistency (data/categories.json matches data/categories/*.json)
  - Precomputed category counts (auto-fixable with --sync-counts)
  - Puzzle schema, immutable ID format/prefix matching, and global ID uniqueness
  - Exactly 2 non-empty distinct truths and 1 non-empty distinct lie per puzzle
  - Exact duplicate lie detection (error) and near-duplicate lie detection (warning)
  - Exact duplicate truth detection across puzzles (warning)
  - Valid calendar dates (YYYY-MM-DD), URLs, tags, difficulties, and statuses
  - Challenge index consistency, unique challenge IDs, unique daily (date, categoryId)
  - Challenge puzzleIds referential integrity and status checks (no retired in active)
  - Minimum verified puzzle count per enabled category (>= 7 warning)
  - Statement readability & balance checks (> 145 chars, spread > 50, lie gap > 35 warnings)

Usage:
    python3 scripts/validate_bank.py
    python3 scripts/validate_bank.py --sync-counts
    python3 scripts/validate_bank.py --strict
    python3 scripts/validate_bank.py --require-sources
    python3 scripts/validate_bank.py --root /path/to/repo
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
from quality_guards import check_statement_quality  # noqa: E402

CAT_ID_RE = re.compile(r"^[a-z][a-z0-9-]*$")
PREFIX_RE = re.compile(r"^[a-z]{2,5}$")
PUZZLE_ID_RE = re.compile(r"^([a-z]{2,5})-([0-9]{4,})$")
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
CHAL_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
WORD_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "has", "have", "in", "is", "it", "its", "of", "on", "or",
    "than", "that", "the", "their", "them", "they", "this", "to", "was", "were",
    "will", "with", "only", "all", "no", "not", "into", "over", "under",
}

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
MAX_RECOMMENDED_STATEMENT_LEN = 145
MAX_RECOMMENDED_SPREAD = 50
MAX_RECOMMENDED_LIE_GAP = 35
NEAR_DUPE_JACCARD_THRESHOLD = 0.72


def norm(text: str) -> str:
    return " ".join(str(text).lower().strip().split())


def token_set(text: str) -> set[str]:
    return {w for w in WORD_RE.findall(text.lower()) if len(w) > 1 and w not in STOPWORDS}


def is_valid_date(date_str: object) -> bool:
    if not isinstance(date_str, str) or not DATE_RE.match(date_str):
        return False
    try:
        datetime.date.fromisoformat(date_str)
        return True
    except ValueError:
        return False


def load_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{path}: invalid JSON ({exc})")
        return None


def validate_repo(
    root: Path,
    sync_counts: bool = False,
    require_sources: bool = False,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    data_dir = root / "data"
    manifest_path = data_dir / "categories.json"
    cats_dir = data_dir / "categories"
    chals_dir = data_dir / "challenges"
    chal_index_path = chals_dir / "index.json"
    schema_dir = data_dir / "schema"

    if schema_dir.is_dir():
        for sp in sorted(schema_dir.glob("*.json")):
            load_json(sp, errors)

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
    global_puzzles: dict[str, dict] = {}  # puzzle_id -> {"cat": cat_id, "status": status}
    global_lies: dict[str, str] = {}      # norm(lie) -> puzzle_id
    global_truths: dict[str, str] = {}    # norm(truth) -> puzzle_id
    lie_tokens: list[tuple[str, set[str]]] = []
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
            status = p.get("status")
            if pid in global_puzzles:
                errors.append(f"{plabel}: duplicate puzzle id '{pid}' (already in '{global_puzzles[pid]['cat']}')")
            else:
                global_puzzles[pid] = {"cat": cid, "status": status}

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
                for t in truths:
                    tn = norm(t)
                    if tn in global_truths and global_truths[tn] != pid:
                        warnings.append(f"{plabel} ({pid}): truth repeats statement from '{global_truths[tn]}'")
                    else:
                        global_truths[tn] = pid
                    if len(t.strip()) > MAX_RECOMMENDED_STATEMENT_LEN and status != "retired":
                        warnings.append(
                            f"{plabel} ({pid}): truth is {len(t.strip())} chars "
                            f"(recommended <= {MAX_RECOMMENDED_STATEMENT_LEN} for timed play)"
                        )
                    if status != "retired":
                        for iss in check_statement_quality(t, is_prose_source=False, check_meta=True):
                            msg = f"{plabel} ({pid}): truth [{iss.code}] {iss.message}"
                            if iss.severity == "error":
                                errors.append(msg)
                            else:
                                warnings.append(msg)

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
                    ltoks = token_set(lie)
                    if len(ltoks) >= 4:
                        for prev_id, prev_toks in lie_tokens:
                            union = ltoks | prev_toks
                            if not union:
                                continue
                            score = len(ltoks & prev_toks) / len(union)
                            if score >= NEAR_DUPE_JACCARD_THRESHOLD:
                                warnings.append(
                                    f"{plabel} ({pid}): lie looks very similar ({score:.2f}) to '{prev_id}'"
                                )
                                break
                        lie_tokens.append((pid, ltoks))
                if len(lie.strip()) > MAX_RECOMMENDED_STATEMENT_LEN and status != "retired":
                    warnings.append(
                        f"{plabel} ({pid}): lie is {len(lie.strip())} chars "
                        f"(recommended <= {MAX_RECOMMENDED_STATEMENT_LEN} for timed play)"
                    )
                if status != "retired":
                    for iss in check_statement_quality(lie, is_prose_source=False, check_meta=True):
                        msg = f"{plabel} ({pid}): lie [{iss.code}] {iss.message}"
                        if iss.severity == "error":
                            errors.append(msg)
                        else:
                            warnings.append(msg)

            if status != "retired" and isinstance(truths, list) and len(truths) == 2 and all(
                isinstance(t, str) and len(t.strip()) >= 5 for t in truths
            ) and isinstance(lie, str) and len(lie.strip()) >= 5:
                t1_len, t2_len, lie_len = len(truths[0].strip()), len(truths[1].strip()), len(lie.strip())
                spread = max(t1_len, t2_len, lie_len) - min(t1_len, t2_len, lie_len)
                if spread > MAX_RECOMMENDED_SPREAD:
                    warnings.append(
                        f"{plabel} ({pid}): statement length spread is {spread} chars "
                        f"(T1={t1_len}, T2={t2_len}, L={lie_len}; recommended <= {MAX_RECOMMENDED_SPREAD})"
                    )
                lie_gap = abs(lie_len - (t1_len + t2_len) / 2)
                if lie_gap > MAX_RECOMMENDED_LIE_GAP:
                    warnings.append(
                        f"{plabel} ({pid}): lie length gap is {lie_gap:.1f} chars vs avg truth "
                        f"(T1={t1_len}, T2={t2_len}, L={lie_len}; recommended <= {MAX_RECOMMENDED_LIE_GAP})"
                    )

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

            if status not in VALID_STATUSES:
                errors.append(f"{plabel} ({pid}): invalid status '{status}'")
            else:
                counts["total"] += 1
                counts[status] += 1

            sources = p.get("sources")
            if sources is not None:
                if not isinstance(sources, list) or not all(
                    isinstance(s, str) and s.startswith(("http://", "https://")) for s in sources
                ):
                    errors.append(f"{plabel} ({pid}): 'sources' must be an array of http(s) URLs")
            if require_sources and status == "verified" and not sources:
                errors.append(f"{plabel} ({pid}): verified puzzle must include at least one citation in 'sources'")

            created = p.get("createdAt")
            if created is not None and not is_valid_date(created):
                errors.append(f"{plabel} ({pid}): 'createdAt' must be a valid YYYY-MM-DD calendar date")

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

    # Validate challenges/index.json and challenge files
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
                        validate_challenge_doc(
                            cdoc, cfile, global_puzzles, seen_cat_ids, errors, warnings, is_example=False
                        )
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
                        errors.append(
                            f"{fp.relative_to(root)}: orphan challenge file not listed in data/challenges/index.json"
                        )

        examples_dir = chals_dir / "examples"
        if examples_dir.is_dir():
            for fp in sorted(examples_dir.glob("*.json")):
                cdoc = load_json(fp, errors)
                if isinstance(cdoc, dict):
                    validate_challenge_doc(
                        cdoc, str(fp.relative_to(root)), global_puzzles, seen_cat_ids, errors, warnings, is_example=True
                    )

    return errors, warnings


def validate_challenge_doc(
    cdoc: dict,
    label: str,
    global_puzzles: dict[str, dict],
    seen_cat_ids: set[str],
    errors: list[str],
    warnings: list[str],
    is_example: bool = False,
):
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
    if ctype == "daily" and not is_valid_date(date):
        errors.append(f"{label}: daily challenge requires valid YYYY-MM-DD calendar 'date'")
    elif date is not None and not is_valid_date(date):
        errors.append(f"{label}: invalid 'date' calendar value '{date}'")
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
            continue
        meta = global_puzzles[pid]
        if cat_id != "mixed" and meta["cat"] != cat_id:
            errors.append(f"{label}: puzzleId '{pid}' belongs to '{meta['cat']}', not '{cat_id}'")
        if not is_example:
            if meta["status"] == "retired":
                errors.append(f"{label}: puzzleId '{pid}' is 'retired' and should not be scheduled in active challenges")
            elif ctype == "daily" and meta["status"] == "draft":
                warnings.append(f"{label}: daily challenge includes 'draft' puzzle '{pid}'")


def main():
    parser = argparse.ArgumentParser(description="Validate Corvus trivia bank JSON data.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--sync-counts", action="store_true", help="Update precomputed counts in data/categories.json")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors")
    parser.add_argument(
        "--require-sources",
        action="store_true",
        help="Require at least one source URL on every 'verified' puzzle",
    )
    args = parser.parse_args()

    errors, warnings = validate_repo(
        args.root,
        sync_counts=args.sync_counts,
        require_sources=args.require_sources,
    )
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    if errors or (args.strict and warnings):
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        total_fail = len(errors) + (len(warnings) if args.strict else 0)
        print(f"\nValidation FAILED ({len(errors)} error(s), {len(warnings)} warning(s)).", file=sys.stderr)
        if total_fail:
            sys.exit(1)
    print(f"Validation PASSED ({len(warnings)} warning(s)).")


if __name__ == "__main__":
    main()
