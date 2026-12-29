#!/usr/bin/env python3
"""Generate static SEO-friendly category landing pages, categories index,
sitemap.xml entries, and the index.html footer category navigation.

Driven automatically by data/categories.json and data/categories/<id>.json.
Stdlib only — zero external dependencies.

Usage:
  python3 scripts/generate_category_pages.py          # write/update all outputs
  python3 scripts/generate_category_pages.py --check  # exit 1 if any output is stale
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
SITE_ORIGIN = "https://corvus.expert"
OG_IMAGE_URL = f"{SITE_ORIGIN}/assets/og-image.png"
UMAMI_WEBSITE_ID = "6a14abac-b34e-419b-971e-b1739fed72ce"
DEFAULT_LASTMOD = "2026-12-29"

FOOTER_START_MARKER = "<!-- GENERATED:CATEGORY_LINKS:START -->"
FOOTER_END_MARKER = "<!-- GENERATED:CATEGORY_LINKS:END -->"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def json_ld_script(payload: dict | list) -> str:
    raw = json.dumps(payload, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{raw}\n</script>'


def truncate_meta(text: str, max_len: int = 158) -> str:
    clean = " ".join(str(text).split())
    if len(clean) <= max_len:
        return clean
    clipped = clean[: max_len - 1].rsplit(" ", 1)[0].rstrip(",;:-—")
    return f"{clipped}…"


def clean_description(desc: str) -> tuple[str, bool]:
    """Strip inline 'Warning: all questions are hard.' suffix into a boolean flag."""
    text = " ".join(str(desc).split())
    marker = "Warning: all questions are hard."
    is_all_hard = marker.lower() in text.lower()
    if is_all_hard:
        text = re.sub(r"\s*Warning:\s*all questions are hard\.\s*", " ", text, flags=re.I).strip()
    return text, is_all_hard


def humanize_tag(tag: str) -> str:
    acronyms = {"ww2": "WW2", "wwii": "WWII", "nasa": "NASA", "ai": "AI", "uk": "UK", "us": "US", "usa": "USA"}
    parts = [acronyms.get(p.lower(), p.capitalize()) for p in tag.split("-") if p]
    return " ".join(parts)


def deterministic_shuffle_three(cat_id: str, puzzle_id: str, items: list[tuple[str, bool]]) -> list[tuple[str, bool]]:
    scored = []
    for idx, item in enumerate(items):
        digest = hashlib.sha256(f"{cat_id}:{puzzle_id}:{idx}".encode("utf-8")).digest()
        scored.append((digest, idx, item))
    scored.sort(key=lambda t: (t[0], t[1]))
    return [t[2] for t in scored]


def load_category_records(root: Path) -> list[dict]:
    manifest_path = root / "data" / "categories.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    records: list[dict] = []

    for cat in manifest.get("categories", []):
        if not cat.get("enabled"):
            continue
        cat_file = root / cat["file"]
        cat_data = json.loads(cat_file.read_text(encoding="utf-8"))
        verified = [p for p in cat_data.get("puzzles", []) if p.get("status") == "verified"]

        diff_counts: Counter[str] = Counter()
        tag_counts: Counter[str] = Counter()
        dates: list[str] = []
        for p in verified:
            diff = p.get("difficulty", "medium")
            diff_counts[diff] += 1
            for tag in p.get("tags", []):
                if isinstance(tag, str) and tag.strip():
                    tag_counts[tag.strip()] += 1
            ca = str(p.get("createdAt", ""))
            if DATE_RE.match(ca):
                dates.append(ca)

        # Pick 1 deterministic sample puzzle (prefer easy -> medium -> hard, concise, with explanation)
        diff_rank = {"easy": 0, "medium": 1, "hard": 2}
        candidates = [
            p for p in verified
            if isinstance(p.get("truths"), list)
            and len(p["truths"]) == 2
            and isinstance(p.get("lie"), str)
            and p.get("explanation")
        ]
        candidates.sort(
            key=lambda p: (
                diff_rank.get(p.get("difficulty", "medium"), 1),
                len(p["truths"][0]) + len(p["truths"][1]) + len(p["lie"]),
                str(p.get("id", "")),
            )
        )
        sample = None
        if candidates:
            sp = candidates[0]
            ordered = deterministic_shuffle_three(
                cat["id"],
                str(sp.get("id", "")),
                [(sp["truths"][0], False), (sp["truths"][1], False), (sp["lie"], True)],
            )
            sample = {
                "id": str(sp.get("id", "")),
                "difficulty": str(sp.get("difficulty", "medium")),
                "statements": [
                    {"letter": chr(65 + i), "text": txt, "isLie": is_lie}
                    for i, (txt, is_lie) in enumerate(ordered)
                ],
                "explanation": str(sp.get("explanation", "")),
            }

        desc_clean, is_all_hard = clean_description(cat.get("description", ""))
        top_tags = [tag for tag, _ in sorted(tag_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:8]]
        lastmod = max(dates) if dates else DEFAULT_LASTMOD

        records.append({
            "id": cat["id"],
            "name": cat["name"],
            "icon": cat.get("icon", "🐦‍⬛"),
            "description": desc_clean,
            "rawDescription": cat.get("description", ""),
            "isAllHard": is_all_hard,
            "verifiedCount": len(verified),
            "difficultyCounts": {
                "easy": diff_counts["easy"],
                "medium": diff_counts["medium"],
                "hard": diff_counts["hard"],
            },
            "topTags": top_tags,
            "sample": sample,
            "lastmod": lastmod,
            "url": f"{SITE_ORIGIN}/categories/{cat['id']}/",
        })
    return records


def render_category_page(rec: dict, all_records: list[dict]) -> str:
    name = rec["name"]
    cid = rec["id"]
    icon = rec["icon"]
    desc = rec["description"]
    count = rec["verifiedCount"]
    dc = rec["difficultyCounts"]

    # Keep title punchy & keyword-rich (<= 65 chars when possible)
    title_candidate = f"{name} Trivia — Two Truths & One Lie | CORVUS"
    if len(title_candidate) > 66:
        title_candidate = f"{name} Trivia — Spot the Lie | CORVUS"

    meta_desc = truncate_meta(
        f"Play {name} Two Truths & One Lie trivia free in your browser. "
        f"{desc} Explore {count} verified puzzles with daily flights and endless mode."
    )

    topic_pills_html = "\n          ".join(
        f'<span class="cl-tag">{esc(humanize_tag(t))}</span>' for t in rec["topTags"]
    )

    hard_badge = (
        '<span class="cl-badge cl-badge--hard">▲ ALL HARD</span>'
        if rec["isAllHard"]
        else '<span class="cl-badge cl-badge--count">DAILY 7 + ENDLESS</span>'
    )

    sample_html = ""
    sample = rec["sample"]
    if sample:
        stmt_rows = []
        lie_letter = "A"
        for st in sample["statements"]:
            if st["isLie"]:
                lie_letter = st["letter"]
            stmt_rows.append(
                f'          <li class="cl-stmt">'
                f'<span class="cl-stmt-letter">{esc(st["letter"])}</span>'
                f'<span>{esc(st["text"])}</span></li>'
            )
        stmts_joined = "\n".join(stmt_rows)
        sample_html = f"""
      <section class="cl-card cl-sample" aria-labelledby="sample-heading">
        <div class="cl-section-head">
          <h2 id="sample-heading">Sample {esc(name)} Round</h2>
          <span class="cl-sample-meta">{esc(sample["difficulty"].upper())} • {esc(sample["id"])}</span>
        </div>
        <p class="cl-sample-lead">Two of these statements are true and <strong>one is the lie</strong>. Can you spot it before opening the answer?</p>
        <ol class="cl-stmt-list">
{stmts_joined}
        </ol>
        <details class="cl-reveal">
          <summary>Reveal the Lie &amp; Explanation</summary>
          <div class="cl-reveal-body">
            <strong>Statement {esc(lie_letter)} is the lie.</strong> {esc(sample["explanation"])}
          </div>
        </details>
      </section>"""

    other_cards = []
    for other in all_records:
        if other["id"] == cid:
            continue
        other_cards.append(
            f'          <a class="cl-other-card" href="../{esc(other["id"])}/">'
            f'<span class="cl-other-icon" aria-hidden="true">{esc(other["icon"])}</span>'
            f'<span class="cl-other-body">'
            f'<span class="cl-other-name">{esc(other["name"])}</span>'
            f'<span class="cl-other-meta">{other["verifiedCount"]} verified puzzles</span>'
            f'</span></a>'
        )
    other_cards_html = "\n".join(other_cards)

    json_ld = json_ld_script([
        {
            "@context": "https://schema.org",
            "@type": "VideoGame",
            "name": f"CORVUS — {name} Trivia",
            "url": rec["url"],
            "description": meta_desc,
            "image": OG_IMAGE_URL,
            "genre": ["Trivia", "Educational", "Puzzle", name],
            "gamePlatform": "Web Browser",
            "applicationCategory": "Game",
            "operatingSystem": "Any",
            "playMode": "SinglePlayer",
            "inLanguage": "en",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "CORVUS", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Categories", "item": f"{SITE_ORIGIN}/categories/"},
                {"@type": "ListItem", "position": 3, "name": name, "item": rec["url"]},
            ],
        },
    ])

    difficulty_summary = (
        f"All {dc['hard']} puzzles are rated Hard for a serious challenge."
        if rec["isAllHard"]
        else f"Mix of {dc['easy']} easy, {dc['medium']} medium, and {dc['hard']} hard verified puzzles."
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title_candidate)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#0b0e1a" />
  <link rel="canonical" href="{esc(rec['url'])}" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="CORVUS" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:url" content="{esc(rec['url'])}" />
  <meta property="og:title" content="{esc(title_candidate)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:image" content="{OG_IMAGE_URL}" />
  <meta property="og:image:type" content="image/png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="CORVUS — {esc(name)} Two Truths &amp; One Lie browser trivia game" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title_candidate)}" />
  <meta name="twitter:description" content="{esc(meta_desc)}" />
  <meta name="twitter:image" content="{OG_IMAGE_URL}" />
  <meta name="twitter:image:alt" content="CORVUS — {esc(name)} Two Truths &amp; One Lie browser trivia game" />

  {json_ld}

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Silkscreen:wght@400;700&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="icon" href="../../favicon.ico" sizes="32x32" />
  <link rel="icon" type="image/svg+xml" href="../../assets/favicon.svg" />
  <link rel="icon" type="image/png" sizes="32x32" href="../../assets/favicon-32x32.png" />
  <link rel="apple-touch-icon" sizes="180x180" href="../../assets/apple-touch-icon.png" />
  <link rel="manifest" href="../../site.webmanifest" />
  <link rel="stylesheet" href="../../css/styles.css" />
  <script defer src="https://cloud.umami.is/script.js" data-website-id="{UMAMI_WEBSITE_ID}" data-domains="corvus.expert"></script>
</head>
<body class="cl-body">
  <div class="scanlines"></div>
  <div class="app-shell cl-shell">
    <header class="topbar">
      <a class="brand cl-brand-link" href="../../" title="Return to CORVUS Home">
        <span style="font-size:1.35rem;" aria-hidden="true">🐦‍⬛</span>
        <div>
          <div class="brand-title">CORVUS</div>
          <div class="brand-sub">Daily Spot-the-Lie Telemetry</div>
        </div>
      </a>
      <div class="topbar-actions">
        <a class="icon-btn cl-nav-link" href="../">📚 ALL CATEGORIES</a>
        <a class="icon-btn cl-nav-link" href="../../?category={esc(cid)}">▶ PLAY NOW</a>
      </div>
    </header>

    <main class="cl-main">
      <nav class="cl-breadcrumb" aria-label="Breadcrumb">
        <a href="../../">Home</a>
        <span aria-hidden="true">/</span>
        <a href="../">Categories</a>
        <span aria-hidden="true">/</span>
        <span aria-current="page">{esc(name)}</span>
      </nav>

      <section class="cl-card cl-hero">
        <div class="cl-hero-top">
          <div class="cl-icon" aria-hidden="true">{esc(icon)}</div>
          <div class="cl-badges">
            <span class="cl-badge cl-badge--count">📚 {count} VERIFIED PUZZLES</span>
            {hard_badge}
          </div>
        </div>
        <h1 class="cl-title">{esc(name)} — Two Truths &amp; One Lie Trivia</h1>
        <p class="cl-desc">{esc(desc)}</p>
        <p class="cl-submeta">{esc(difficulty_summary)} Free to play in your browser with no sign-up required.</p>
        <div class="cl-cta-row">
          <a class="btn btn-primary cl-cta" href="../../?category={esc(cid)}">▶ PLAY {esc(name.upper())} DAILY FLIGHT</a>
          <a class="btn btn-violet cl-cta" href="../../?category={esc(cid)}&amp;mode=endless">∞ ENDLESS PRACTICE</a>
        </div>
      </section>

      <section class="cl-card cl-info-grid" aria-labelledby="topics-heading">
        <div>
          <h2 id="topics-heading">What You'll Spot in {esc(name)}</h2>
          <p class="cl-body-text">
            Each round gives you <strong>3 statements</strong> and <strong>45 seconds</strong> to find the one false claim.
            Answer correctly within the first <strong>15 seconds</strong> for a <strong>⭐ Perfect 100</strong>, climb altitude from
            Library Rooftops to Starlight Apex, and aim for a Clean Sheet (7/7) or Ultimate Flight (700/700).
          </p>
          <div class="cl-tags" aria-label="Featured topics">
          {topic_pills_html}
          </div>
        </div>
      </section>
{sample_html}
      <section class="cl-other-section" aria-labelledby="more-cats-heading">
        <div class="section-header">
          <h2 class="section-title" id="more-cats-heading">EXPLORE MORE CATEGORIES</h2>
          <a class="cl-all-link" href="../">View all {len(all_records)} →</a>
        </div>
        <div class="cl-other-grid">
{other_cards_html}
        </div>
      </section>
    </main>

    <footer class="site-footer">
      <div class="site-footer-inner">
        <a class="cl-footer-link" href="../../">Play CORVUS</a>
        <span class="site-footer-sep" aria-hidden="true">•</span>
        <a class="cl-footer-link" href="../">All Trivia Categories</a>
        <span class="site-footer-sep" aria-hidden="true">•</span>
        <a class="cl-footer-link" href="../../data/SOURCES.md">Open Sources &amp; Licenses</a>
      </div>
    </footer>
  </div>
</body>
</html>
"""


def render_categories_index(records: list[dict]) -> str:
    total_verified = sum(r["verifiedCount"] for r in records)
    title = "Trivia Categories — Two Truths & One Lie | CORVUS"
    meta_desc = truncate_meta(
        f"Browse all {len(records)} free CORVUS trivia categories and {total_verified} verified "
        f"Two Truths & One Lie puzzles. Play daily flights or endless practice with no account."
    )

    cards_html = []
    for r in records:
        hard_chip = ' <span class="cl-badge cl-badge--hard">▲ ALL HARD</span>' if r["isAllHard"] else ""
        cards_html.append(
            f"""        <article class="cl-card cl-dir-card">
          <div class="cl-dir-top">
            <span class="cl-dir-icon" aria-hidden="true">{esc(r["icon"])}</span>
            <span class="cl-badge cl-badge--count">{r["verifiedCount"]} PUZZLES</span>{hard_chip}
          </div>
          <h2 class="cl-dir-name"><a href="{esc(r["id"])}/">{esc(r["name"])}</a></h2>
          <p class="cl-dir-desc">{esc(r["description"])}</p>
          <div class="cl-dir-actions">
            <a class="btn btn-primary cl-dir-btn" href="../?category={esc(r["id"])}">▶ PLAY</a>
            <a class="btn btn-secondary cl-dir-btn" href="{esc(r["id"])}/">EXPLORE →</a>
          </div>
        </article>"""
        )

    item_list = [
        {"@type": "ListItem", "position": i + 1, "name": r["name"], "url": r["url"]}
        for i, r in enumerate(records)
    ]
    json_ld = json_ld_script([
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": "CORVUS Trivia Categories",
            "url": f"{SITE_ORIGIN}/categories/",
            "description": meta_desc,
            "mainEntity": {"@type": "ItemList", "itemListElement": item_list},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "CORVUS", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Categories", "item": f"{SITE_ORIGIN}/categories/"},
            ],
        },
    ])

    joined_cards = "\n".join(cards_html)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#0b0e1a" />
  <link rel="canonical" href="{SITE_ORIGIN}/categories/" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="CORVUS" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:url" content="{SITE_ORIGIN}/categories/" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:image" content="{OG_IMAGE_URL}" />
  <meta property="og:image:type" content="image/png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="CORVUS — Browse all free Two Truths &amp; One Lie trivia categories" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(meta_desc)}" />
  <meta name="twitter:image" content="{OG_IMAGE_URL}" />

  {json_ld}

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Silkscreen:wght@400;700&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="icon" href="../favicon.ico" sizes="32x32" />
  <link rel="icon" type="image/svg+xml" href="../assets/favicon.svg" />
  <link rel="icon" type="image/png" sizes="32x32" href="../assets/favicon-32x32.png" />
  <link rel="apple-touch-icon" sizes="180x180" href="../assets/apple-touch-icon.png" />
  <link rel="manifest" href="../site.webmanifest" />
  <link rel="stylesheet" href="../css/styles.css" />
  <script defer src="https://cloud.umami.is/script.js" data-website-id="{UMAMI_WEBSITE_ID}" data-domains="corvus.expert"></script>
</head>
<body class="cl-body">
  <div class="scanlines"></div>
  <div class="app-shell cl-shell">
    <header class="topbar">
      <a class="brand cl-brand-link" href="../" title="Return to CORVUS Home">
        <span style="font-size:1.35rem;" aria-hidden="true">🐦‍⬛</span>
        <div>
          <div class="brand-title">CORVUS</div>
          <div class="brand-sub">Daily Spot-the-Lie Telemetry</div>
        </div>
      </a>
      <div class="topbar-actions">
        <a class="icon-btn cl-nav-link" href="../">← HOME</a>
      </div>
    </header>

    <main class="cl-main">
      <nav class="cl-breadcrumb" aria-label="Breadcrumb">
        <a href="../">Home</a>
        <span aria-hidden="true">/</span>
        <span aria-current="page">Categories</span>
      </nav>

      <section class="cl-card cl-hero">
        <h1 class="cl-title">All Trivia Categories</h1>
        <p class="cl-desc">
          Choose from <strong>{len(records)} curated Two Truths &amp; One Lie categories</strong> featuring
          <strong>{total_verified} verified puzzles</strong>. Every category includes a deterministic Daily Flight
          plus unlimited Endless Practice—free in your browser with no sign-up required.
        </p>
      </section>

      <section class="cl-dir-grid" aria-label="Category directory">
{joined_cards}
      </section>
    </main>

    <footer class="site-footer">
      <div class="site-footer-inner">
        <a class="cl-footer-link" href="../">Play CORVUS</a>
        <span class="site-footer-sep" aria-hidden="true">•</span>
        <a class="cl-footer-link" href="../data/SOURCES.md">Open Sources &amp; Licenses</a>
      </div>
    </footer>
  </div>
</body>
</html>
"""


def render_sitemap(records: list[dict]) -> str:
    latest = max((r["lastmod"] for r in records), default=DEFAULT_LASTMOD)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        "  <url>",
        f"    <loc>{SITE_ORIGIN}/</loc>",
        f"    <lastmod>{latest}</lastmod>",
        "    <changefreq>daily</changefreq>",
        "    <priority>1.0</priority>",
        "  </url>",
        "  <url>",
        f"    <loc>{SITE_ORIGIN}/categories/</loc>",
        f"    <lastmod>{latest}</lastmod>",
        "    <changefreq>weekly</changefreq>",
        "    <priority>0.8</priority>",
        "  </url>",
    ]
    for r in records:
        lines.extend([
            "  <url>",
            f"    <loc>{esc(r['url'])}</loc>",
            f"    <lastmod>{r['lastmod']}</lastmod>",
            "    <changefreq>weekly</changefreq>",
            "    <priority>0.8</priority>",
            "  </url>",
        ])
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def render_footer_nav_block(records: list[dict]) -> str:
    links = [f'<a href="categories/">All Categories</a>']
    for r in records:
        links.append(f'<a href="categories/{esc(r["id"])}/">{esc(r["name"])}</a>')
    joined = '\n        '.join(links)
    return (
        f"{FOOTER_START_MARKER}\n"
        f'      <nav class="site-footer-cats" aria-label="Trivia categories">\n'
        f"        {joined}\n"
        f"      </nav>\n"
        f"      {FOOTER_END_MARKER}"
    )


def update_index_footer(index_html: str, records: list[dict]) -> str:
    block = render_footer_nav_block(records)
    pattern = re.compile(
        re.escape(FOOTER_START_MARKER) + r".*?" + re.escape(FOOTER_END_MARKER),
        re.S,
    )
    if not pattern.search(index_html):
        raise ValueError(
            f"index.html is missing required markers: {FOOTER_START_MARKER} ... {FOOTER_END_MARKER}"
        )
    return pattern.sub(block, index_html, count=1)


def generate(root: Path, check_only: bool = False) -> list[str]:
    records = load_category_records(root)
    enabled_ids = {r["id"] for r in records}
    cat_dir = root / "categories"

    expected_files: dict[Path, str] = {
        cat_dir / "index.html": render_categories_index(records),
        root / "sitemap.xml": render_sitemap(records),
    }
    for r in records:
        expected_files[cat_dir / r["id"] / "index.html"] = render_category_page(r, records)

    index_path = root / "index.html"
    orig_index = index_path.read_text(encoding="utf-8")
    expected_files[index_path] = update_index_footer(orig_index, records)

    stale: list[str] = []
    for path, content in sorted(expected_files.items()):
        rel = str(path.relative_to(root))
        current = path.read_text(encoding="utf-8") if path.is_file() else None
        if current != content:
            stale.append(rel)
            if not check_only:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")

    # Detect / remove stale subdirectories for disabled or deleted categories
    if cat_dir.is_dir():
        for child in sorted(cat_dir.iterdir()):
            if child.is_dir() and child.name not in enabled_ids:
                stale.append(f"categories/{child.name}/ (stale)")
                if not check_only:
                    shutil.rmtree(child)

    return stale


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate static category landing pages, sitemap & footer links.")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--check", action="store_true", help="Exit non-zero if any generated file is out of date.")
    args = parser.parse_args()

    stale = generate(args.root, check_only=args.check)
    if args.check:
        if stale:
            print("Category landing pages are out of date:", file=sys.stderr)
            for rel in stale:
                print(f"  - {rel}", file=sys.stderr)
            print("\nRun: python3 scripts/generate_category_pages.py", file=sys.stderr)
            return 1
        print("Category landing pages check PASSED (all pages, sitemap & footer nav are up to date).")
        return 0

    if stale:
        print(f"Updated {len(stale)} file(s):")
        for rel in stale:
            print(f"  - {rel}")
    else:
        print("All category landing pages, sitemap.xml & index.html footer nav are already up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
