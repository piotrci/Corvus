#!/usr/bin/env python3
"""Stamp deployed static assets with ?v=<shortSha> and write version.json.

Operates solely on the staged GitHub Pages output directory (e.g. _site/) so
source files in the repository stay completely unchanged and zero-build.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

LOCAL_HTML_ASSET_RE = re.compile(
    r'((?:href|src)=")((?:css/styles\.css|js/app\.js|assets/favicon\.svg|assets/favicon-32x32\.png|assets/apple-touch-icon\.png|favicon\.ico|site\.webmanifest))(?:\?v=[0-9a-fA-F]+)?(")'
)

RELATIVE_JS_IMPORT_RE = re.compile(
    r"""((?:from\s+|import\s*\(\s*|import\s+)(['"]))(\./[^'"?]+\.js)(?:\?v=[0-9a-fA-F]+)?(\2)"""
)


def stamp_site(
    site_dir: Path,
    sha: str,
    run_id: str = "",
    run_number: str = "",
    built_at: str | None = None,
) -> dict:
    clean_sha = sha.strip()
    if not clean_sha:
        raise ValueError("sha must be non-empty")
    short_sha = clean_sha[:7].lower()

    # 1. Stamp index.html local asset references
    index_path = site_dir / "index.html"
    if index_path.is_file():
        html = index_path.read_text(encoding="utf-8")
        updated_html = LOCAL_HTML_ASSET_RE.sub(rf"\g<1>\g<2>?v={short_sha}\g<3>", html)
        index_path.write_text(updated_html, encoding="utf-8")

    # 2. Stamp CSS/icon/manifest references inside generated categories/**/*.html
    categories_dir = site_dir / "categories"
    if categories_dir.is_dir():
        cat_asset_re = re.compile(
            r'((?:href|src)=")((?:\.\./)+(?:css/styles\.css|assets/favicon\.svg|assets/favicon-32x32\.png|assets/apple-touch-icon\.png|favicon\.ico|site\.webmanifest))(?:\?v=[0-9a-fA-F]+)?(")'
        )
        for hp in sorted(categories_dir.rglob("*.html")):
            cat_html = hp.read_text(encoding="utf-8")
            updated_cat_html = cat_asset_re.sub(rf"\g<1>\g<2>?v={short_sha}\g<3>", cat_html)
            if updated_cat_html != cat_html:
                hp.write_text(updated_cat_html, encoding="utf-8")

    # 3. Stamp relative ES module imports inside js/*.js
    js_dir = site_dir / "js"
    stamped_js_files = 0
    if js_dir.is_dir():
        for jp in sorted(js_dir.glob("*.js")):
            src = jp.read_text(encoding="utf-8")
            updated = RELATIVE_JS_IMPORT_RE.sub(rf"\g<1>\g<3>?v={short_sha}\g<4>", src)
            if updated != src:
                jp.write_text(updated, encoding="utf-8")
                stamped_js_files += 1

    # 3. Write version.json
    payload = {
        "sha": clean_sha,
        "shortSha": short_sha,
        "builtAt": built_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "runId": run_id.strip(),
        "runNumber": run_number.strip(),
    }
    version_path = site_dir / "version.json"
    version_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return {"version": payload, "stampedJsFiles": stamped_js_files}


def main() -> int:
    parser = argparse.ArgumentParser(description="Stamp _site assets with ?v=<shortSha> and generate version.json.")
    parser.add_argument("site_dir", type=Path, help="Staged site directory (e.g., _site)")
    parser.add_argument("--sha", required=True, help="Full git commit SHA")
    parser.add_argument("--run-id", default="", help="GitHub Actions run ID")
    parser.add_argument("--run-number", default="", help="GitHub Actions run number")
    args = parser.parse_args()

    result = stamp_site(
        args.site_dir,
        sha=args.sha,
        run_id=args.run_id,
        run_number=args.run_number,
    )
    print(f"Stamped _site ({result['stampedJsFiles']} JS module(s)) & generated version.json:", result["version"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
