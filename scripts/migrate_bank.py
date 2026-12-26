#!/usr/bin/env python3
"""One-time migration script: js/trivia-bank.js -> data/categories.json + data/categories/*.json."""

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "js" / "trivia-bank.js"
OUT_DATA = ROOT / "data"
OUT_CATS = OUT_DATA / "categories"

PREFIXES = {
    "physics": "phy",
    "animals": "ani",
    "tech": "tec",
    "popculture": "pop",
    "history": "his",
    "space": "spa",
}

def extract_js_literal(text, export_name):
    marker = f"export const {export_name} ="
    idx = text.index(marker)
    start = idx + len(marker)
    while text[start].isspace():
        start += 1
    opener = text[start]
    closer = "]" if opener == "[" else "}"
    depth = 0
    in_str = None
    escaped = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == in_str:
                in_str = None
            continue
        if ch in ("'", '"'):
            in_str = ch
        elif ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise ValueError(f"Unclosed literal for {export_name}")

def js_obj_to_python(js_expr):
    """Safely convert the simple JS array/object literal in trivia-bank.js into Python data."""
    out = []
    i = 0
    n = len(js_expr)
    while i < n:
        ch = js_expr[i]
        if ch in ("'", '"'):
            quote = ch
            j = i + 1
            buf = []
            while j < n:
                c = js_expr[j]
                if c == "\\" and j + 1 < n:
                    nxt = js_expr[j + 1]
                    buf.append({"n": "\n", "t": "\t", "r": "\r", "\\": "\\", "'": "'", '"': '"'}.get(nxt, nxt))
                    j += 2
                    continue
                if c == quote:
                    break
                buf.append(c)
                j += 1
            out.append(json.dumps("".join(buf), ensure_ascii=False))
            i = j + 1
            continue
        # Quote unquoted object keys: foo:
        m = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*:", js_expr[i:])
        prev = "".join(out).rstrip()
        if m and (not prev or prev[-1] in ("{", ",")):
            out.append(f'"{m.group(1)}":')
            i += m.end()
            continue
        out.append(ch)
        i += 1
    return json.loads("".join(out))

def main():
    text = SRC.read_text(encoding="utf-8")
    categories_raw = js_obj_to_python(extract_js_literal(text, "CATEGORIES"))
    bank_raw = js_obj_to_python(extract_js_literal(text, "TRIVIA_BANK"))

    OUT_CATS.mkdir(parents=True, exist_ok=True)
    manifest_cats = []

    for cat in categories_raw:
        cid = cat["id"]
        prefix = PREFIXES[cid]
        raw_puzzles = bank_raw[cid]
        puzzles = []
        for idx, p in enumerate(raw_puzzles, 1):
            puzzles.append({
                "id": f"{prefix}-{idx:04d}",
                "truths": [p["t"][0], p["t"][1]],
                "lie": p["f"],
                "explanation": p["e"],
                "tags": [],
                "difficulty": "medium",
                "status": "verified",
                "sources": [],
                "author": "corvus-starter",
                "createdAt": "2026-12-26",
            })

        cat_file_rel = f"data/categories/{cid}.json"
        cat_payload = {
            "schemaVersion": 1,
            "categoryId": cid,
            "puzzles": puzzles,
        }
        (ROOT / cat_file_rel).write_text(
            json.dumps(cat_payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        manifest_cats.append({
            "id": cid,
            "prefix": prefix,
            "name": cat["name"],
            "icon": cat["icon"],
            "description": cat["desc"],
            "file": cat_file_rel,
            "enabled": True,
            "counts": {
                "total": len(puzzles),
                "verified": len(puzzles),
                "draft": 0,
                "retired": 0,
            },
        })

    manifest = {
        "schemaVersion": 1,
        "categories": manifest_cats,
    }
    (OUT_DATA / "categories.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    total = sum(c["counts"]["total"] for c in manifest_cats)
    print(f"Migrated {len(manifest_cats)} categories, {total} puzzles -> {OUT_DATA}")

if __name__ == "__main__":
    main()
