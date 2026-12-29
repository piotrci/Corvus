#!/usr/bin/env python3
"""Zero-dependency management & verification helper for the Corvus trivia bank.

Subcommands:
    stats                       Summary table of categories, statuses, difficulties, tags & citations
    next-id <category>          Print the next unused immutable puzzle ID for a category
    search <query>              Search truths, lies, explanations, and tags to prevent duplicates
    check-links [--timeout 8]   Live HTTP check for all URLs in puzzle 'sources' arrays
    check-app                   Static check for index.html, ES modules, secrets, category allowlists & workflow YAML
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
PUZZLE_ID_RE = re.compile(r"^([a-z]{2,5})-([0-9]{4,})$")
SECRET_PATTERNS = [
    ("Google/Gemini API key", re.compile(r"AIza[0-9A-Za-z_\-]{30,}")),
    ("GitHub token", re.compile(r"gh[pousr]_[0-9A-Za-z]{30,}")),
    ("OpenAI-style key", re.compile(r"sk-[0-9A-Za-z]{32,}")),
]


def load_manifest(root: Path) -> dict:
    return json.loads((root / "data" / "categories.json").read_text(encoding="utf-8"))


def iter_category_puzzles(root: Path):
    manifest = load_manifest(root)
    for cat in manifest["categories"]:
        doc = json.loads((root / cat["file"]).read_text(encoding="utf-8"))
        yield cat, doc["puzzles"]


def cmd_stats(root: Path) -> int:
    print(f"{'CATEGORY':<14} {'PFX':<5} {'TOTAL':>5} {'VER':>5} {'DRF':>5} {'RET':>5} {'CITED':>6}  DIFFICULTY (E/M/H)")
    print("-" * 78)
    totals = Counter()
    all_tags = Counter()
    for cat, puzzles in iter_category_puzzles(root):
        st = Counter(p.get("status", "?") for p in puzzles)
        df = Counter(p.get("difficulty", "?") for p in puzzles)
        cited = sum(1 for p in puzzles if p.get("sources"))
        for p in puzzles:
            for t in p.get("tags", []):
                all_tags[t] += 1
        totals["total"] += len(puzzles)
        totals["verified"] += st["verified"]
        totals["draft"] += st["draft"]
        totals["retired"] += st["retired"]
        totals["cited"] += cited
        print(
            f"{cat['id']:<14} {cat['prefix']:<5} {len(puzzles):>5} "
            f"{st['verified']:>5} {st['draft']:>5} {st['retired']:>5} {cited:>6}  "
            f"{df['easy']}/{df['medium']}/{df['hard']}"
        )
    print("-" * 78)
    print(
        f"{'TOTAL':<14} {'':<5} {totals['total']:>5} "
        f"{totals['verified']:>5} {totals['draft']:>5} {totals['retired']:>5} {totals['cited']:>6}"
    )
    if all_tags:
        top = ", ".join(f"{k} ({v})" for k, v in all_tags.most_common(10))
        print(f"Top tags: {top}")
    else:
        print("Top tags: (none assigned yet)")
    chal_idx = json.loads((root / "data" / "challenges" / "index.json").read_text(encoding="utf-8"))
    print(f"Active curated challenges: {len(chal_idx.get('challenges', []))}")
    return 0


def cmd_next_id(root: Path, category_id: str) -> int:
    manifest = load_manifest(root)
    cat = next((c for c in manifest["categories"] if c["id"] == category_id), None)
    if not cat:
        valid = ", ".join(c["id"] for c in manifest["categories"])
        print(f"ERROR: unknown category '{category_id}'. Valid categories: {valid}", file=sys.stderr)
        return 1
    doc = json.loads((root / cat["file"]).read_text(encoding="utf-8"))
    prefix = cat["prefix"]
    max_num = 0
    for p in doc.get("puzzles", []):
        m = PUZZLE_ID_RE.match(p.get("id", ""))
        if m and m.group(1) == prefix:
            max_num = max(max_num, int(m.group(2)))
    print(f"{prefix}-{max_num + 1:04d}")
    return 0


def cmd_search(root: Path, query: str) -> int:
    q = query.lower().strip()
    if not q:
        print("ERROR: empty search query", file=sys.stderr)
        return 1
    hits = 0
    for cat, puzzles in iter_category_puzzles(root):
        for p in puzzles:
            hay = " ".join([
                p.get("id", ""),
                " ".join(p.get("truths", [])),
                p.get("lie", ""),
                p.get("explanation", ""),
                " ".join(p.get("tags", [])),
            ]).lower()
            if q in hay:
                hits += 1
                print(f"[{p['id']}] ({cat['id']}, {p['status']}/{p['difficulty']})")
                print(f"  LIE: {p['lie']}")
                print(f"  EXP: {p['explanation']}")
    print(f"\nFound {hits} matching puzzle(s).")
    return 0


def cmd_check_links(root: Path, timeout: float) -> int:
    urls: dict[str, list[str]] = {}
    for _cat, puzzles in iter_category_puzzles(root):
        for p in puzzles:
            for u in p.get("sources", []) or []:
                urls.setdefault(u, []).append(p["id"])

    if not urls:
        print("No source URLs found in data/categories/*.json (0 checked).")
        return 0

    broken = 0
    for url, pids in sorted(urls.items()):
        ok = False
        reason = ""
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(
                url,
                method=method,
                headers={"User-Agent": "CorvusTriviaValidator/1.0"},
            )
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    if 200 <= resp.status < 400:
                        ok = True
                        break
                    reason = f"HTTP {resp.status}"
            except urllib.error.HTTPError as exc:
                reason = f"HTTP {exc.code}"
                if method == "HEAD" and exc.code in (403, 405, 501):
                    continue
                break
            except Exception as exc:
                reason = str(exc)
                break
        if ok:
            print(f"OK   {url} ({', '.join(pids)})")
        else:
            broken += 1
            print(f"FAIL {url} ({', '.join(pids)}) -> {reason}", file=sys.stderr)

    print(f"\nChecked {len(urls)} unique URL(s): {len(urls) - broken} OK, {broken} failed.")
    return 1 if broken else 0


# Pseudo-categories accepted by the stats backend that are not entries in data/categories.json.
CLOUD_PSEUDO_CATEGORIES = frozenset({"mixed", "custom"})
CLOUD_ALLOWLISTS = (
    ("cloudflare/worker.js", "ALLOWED_CATEGORIES"),
    ("js/cloud-stats.js", "KNOWN_CLOUD_CATEGORIES"),
)


def parse_js_string_set(text: str, const_name: str) -> set[str] | None:
    """Extract string literals from `const NAME = new Set([...]);` in JS source."""
    m = re.search(rf"\bconst\s+{re.escape(const_name)}\s*=\s*new\s+Set\(\s*\[(.*?)\]\s*\)", text, re.S)
    if not m:
        return None
    return set(re.findall(r"['\"]([^'\"]+)['\"]", m.group(1)))


def check_category_allowlists(root: Path) -> list[str]:
    """Ensure the Worker and client cloud-stats allowlists match each other and the manifest.

    Rules:
      * Both allowlists must be parseable and contain identical entries.
      * Every *enabled* category in data/categories.json must be in both lists
        (otherwise the live Worker rejects its stats with HTTP 400).
      * Both lists must contain the pseudo-categories 'mixed' and 'custom'.
      * Every other entry must be a category defined in data/categories.json
        (disabled categories may be pre-registered before launch).
    """
    errors: list[str] = []
    try:
        manifest = load_manifest(root)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"data/categories.json: cannot load manifest for allowlist check ({exc})"]
    all_ids = {c["id"] for c in manifest.get("categories", [])}
    enabled_ids = {c["id"] for c in manifest.get("categories", []) if c.get("enabled")}

    parsed: dict[str, set[str]] = {}
    for rel, const_name in CLOUD_ALLOWLISTS:
        fp = root / rel
        if not fp.is_file():
            errors.append(f"{rel}: missing (required for category allowlist check)")
            continue
        entries = parse_js_string_set(fp.read_text(encoding="utf-8"), const_name)
        if entries is None:
            errors.append(f"{rel}: could not find `const {const_name} = new Set([...])`")
            continue
        parsed[rel] = entries
        for cid in sorted(enabled_ids - entries):
            errors.append(f"{rel}: {const_name} is missing enabled category '{cid}'")
        for cid in sorted(CLOUD_PSEUDO_CATEGORIES - entries):
            errors.append(f"{rel}: {const_name} is missing pseudo-category '{cid}'")
        for cid in sorted(entries - all_ids - CLOUD_PSEUDO_CATEGORIES):
            errors.append(f"{rel}: {const_name} contains '{cid}', which is not defined in data/categories.json")

    if len(parsed) == len(CLOUD_ALLOWLISTS):
        (rel_a, name_a), (rel_b, name_b) = CLOUD_ALLOWLISTS
        a, b = parsed[rel_a], parsed[rel_b]
        for cid in sorted(a - b):
            errors.append(f"'{cid}' is in {rel_a} {name_a} but not in {rel_b} {name_b}")
        for cid in sorted(b - a):
            errors.append(f"'{cid}' is in {rel_b} {name_b} but not in {rel_a} {name_a}")
    return errors


def cmd_check_app(root: Path) -> int:
    errors: list[str] = []

    # 1. Check local href/src in index.html
    html_path = root / "index.html"
    if not html_path.is_file():
        errors.append("index.html is missing")
    else:
        html = html_path.read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src)="([^"]+)"', html):
            if ref.startswith(("http://", "https://", "data:", "#")):
                continue
            target = root / ref
            if not (target.is_file() or (ref.endswith("/") and (target / "index.html").is_file())):
                errors.append(f"index.html references missing local file '{ref}'")
        if "trivia-bank" in html:
            errors.append("index.html contains stale reference to 'trivia-bank'")

    # 2. Check ES module imports/exports across js/*.js
    js_dir = root / "js"
    exports_map: dict[str, set[str]] = {}
    js_files = sorted(js_dir.glob("*.js")) if js_dir.is_dir() else []
    for jp in js_files:
        txt = jp.read_text(encoding="utf-8")
        exports_map[jp.name] = set(
            re.findall(r"^export\s+(?:async\s+)?(?:function|const|let|var)\s+(\w+)", txt, re.M)
        )
    for jp in js_files:
        txt = jp.read_text(encoding="utf-8")
        for imps, src in re.findall(r"import\s+\{([^}]+)\}\s+from\s+['\"](\./[^'\"]+)['\"]", txt):
            target = Path(src).name
            if target not in exports_map:
                errors.append(f"js/{jp.name}: imports missing module '{src}'")
                continue
            for raw_sym in imps.split(","):
                sym = raw_sym.strip().split(" as ")[0].strip()
                if sym and sym not in exports_map[target]:
                    errors.append(f"js/{jp.name}: imports '{sym}' not exported by js/{target}")

    # 3. Scan source & data files for accidentally hardcoded secrets
    for pattern_name, pat in SECRET_PATTERNS:
        for fp in list(root.glob("js/*.js")) + [root / "index.html"] + list((root / "data").rglob("*.json")):
            if not fp.is_file():
                continue
            txt = fp.read_text(encoding="utf-8", errors="ignore")
            if pat.search(txt):
                errors.append(f"{fp.relative_to(root)}: possible hardcoded {pattern_name}")

    # 4. Validate CSS brace balance
    css_path = root / "css" / "styles.css"
    if css_path.is_file():
        css = css_path.read_text(encoding="utf-8")
        if css.count("{") != css.count("}"):
            errors.append(f"css/styles.css: unbalanced braces ({css.count('{')} open vs {css.count('}')} close)")

    # 5. Worker / client cloud-stats category allowlists must match each other and the manifest
    errors.extend(check_category_allowlists(root))

    # 6. Validate GitHub Actions YAML if PyYAML is installed
    try:
        import yaml  # type: ignore
        for wf in sorted((root / ".github" / "workflows").glob("*.yml")):
            doc = yaml.safe_load(wf.read_text(encoding="utf-8"))
            if not isinstance(doc, dict) or "jobs" not in doc:
                errors.append(f"{wf.relative_to(root)}: invalid workflow YAML (missing 'jobs')")
    except ImportError:
        pass

    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        print(f"\nApp check FAILED with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(
        f"App check PASSED ({len(js_files)} JS modules, HTML refs, CSS braces, secret scan, "
        "category allowlists)."
    )
    return 0


def main():
    parser = argparse.ArgumentParser(description="Corvus trivia bank management helper.")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("stats", help="Show summary statistics for the trivia bank")

    p_next = sub.add_parser("next-id", help="Print next unused puzzle ID for a category")
    p_next.add_argument("category", help="Category slug (e.g., physics, animals)")

    p_search = sub.add_parser("search", help="Search puzzles to avoid duplicates")
    p_search.add_argument("query", help="Case-insensitive substring to search")

    p_links = sub.add_parser("check-links", help="Verify HTTP reachability of source URLs")
    p_links.add_argument("--timeout", type=float, default=8.0, help="Per-request timeout in seconds")

    sub.add_parser("check-app", help="Static check for HTML, ES modules, CSS, secrets, and workflows")

    args = parser.parse_args()
    if args.command == "stats":
        sys.exit(cmd_stats(args.root))
    elif args.command == "next-id":
        sys.exit(cmd_next_id(args.root, args.category))
    elif args.command == "search":
        sys.exit(cmd_search(args.root, args.query))
    elif args.command == "check-links":
        sys.exit(cmd_check_links(args.root, args.timeout))
    elif args.command == "check-app":
        sys.exit(cmd_check_app(args.root))


if __name__ == "__main__":
    main()
