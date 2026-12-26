#!/usr/bin/env python3
"""Shared, zero-dependency content quality & junk-text guardrails for Corvus.

Used by:
  - scripts/fetch_sources.py  (blocks junk from entering staging from any source)
  - scripts/curate_sets.py    (enforces quality, meaningfulness reflection & fair scoring)
  - scripts/validate_bank.py  (audits published data/categories/*.json)
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# 1. Hard Wikipedia / editorial navigation & markup leaks
WIKI_NAV_RE = re.compile(
    r"(?:^for\s+[^.;]{3,90},?\s+see\b|"
    r"\bfor\s+(?:more|other|further|details|a\s+list|information|technologies|examples)\s+[^.;]{0,80},?\s*see\b|"
    r"\bsee\s+(?:the\s+)?(?:infobox|also|table|figure|diagram|chart|below|above|main\s+article)\b|"
    r"\b(?:main\s+article|further\s+information|may\s+refer\s+to|disambiguation)\b|"
    r"\b(?:is\s+a\s+list\s+of|is\s+an\s+index\s+of)\b|"
    r"\bthis\s+(?:article|section|page|list|entry|table)\b|"
    r"\bcitation\s+needed\b|"
    r"\[\s*\d+\s*\]|\{\{|\}\}|\[\[|\]\]|==|<ref\b|&nbsp;)",
    re.I,
)

# 2. Stray markup / formatting artifacts
STRAY_MARKUP_RE = re.compile(r"(?:\{\{|\}\}|\[\[|\]\]|<\/?[a-z][^>]*>|\|(?!\s*$)|&[a-z]+;)", re.I)
TRAILING_BAD_PUNCT_RE = re.compile(r"[,;:]$")
TRUNCATED_ABBREV_RE = re.compile(r"(?:\b(?:c|ca|approx|e\.g|i\.e|vs|vol|fig|B\.\s*m))\.$")
KNOWN_LOWER_STARTS = ("iPhone", "iPad", "iPod", "iMac", "macOS", "iOS", "eBay", "pH", "kW", "mRNA", "tRNA", "cDNA")

# 3. Meta-language leaking trivia framing
META_PHRASE_RE = re.compile(
    r"\b(misconception|myth|commonly believed|popularly believed|contrary to|"
    r"according to|false statement|is false|is true|no scientific evidence|"
    r"widely believed|urban legend|actually)\b",
    re.I,
)

# 4. Dangling / anaphoric / contextless fragments
DANGLING_OPEN_RE = re.compile(
    r"^(?:It|Its|This|These|That|Those(?!\s+(?:who|[a-z]+(?:ed|ing))\b)|They|Their|"
    r"He|She|His|Her|Such|However|Moreover|Furthermore|Therefore|Thus|Hence|"
    r"Additionally|Meanwhile|Similarly|Otherwise|Instead|Nevertheless|Consequently|"
    r"For\s+example|For\s+instance|In\s+addition|In\s+contrast|As\s+a\s+result|"
    r"The\s+relation|This\s+characteristic|The\s+former|The\s+latter|"
    r"In\s+this\s+(?:case|way|manner|regard|era|period))\b"
)
DANGLING_CLAUSE_PRON_RE = re.compile(
    r"^(?:In|During|At|On|By|For|From|After|Before|Within|Without|Under|Over|"
    r"Originally|Described|Having|Founded|Built|Located|Named|Discovered|"
    r"Announced|Seeking|Considered|Lacking|A\s+remake|A\s+member)\s+"
    r"[^.;]{2,90},\s+(?:this|these|it|they|he|she|its|their|such(?!\s+as\b))\b"
)
DANGLING_MID_RE = re.compile(
    r"\b(?:this\s+(?:era|period|characteristic|phenomenon|effect|process|property|"
    r"feature|method|system|concept|mechanism|technique|approach|structure|material|"
    r"device|event|war|term|idea|case)|"
    r"these\s+(?:devices|systems|processes|effects|methods|features|events|materials|"
    r"organisms|species|animals|birds|stars|planets|waves|particles|structures)|"
    r"the\s+(?:aforementioned|above-mentioned|below-mentioned|former|latter)|"
    r"in\s+this\s+(?:way|manner|case|regard)|for\s+this\s+reason|"
    r"as\s+shown\s+(?:above|below)|in\s+the\s+(?:infobox|figure))\b",
    re.I,
)

# 5. Low-information / generic / promotional wiki boilerplate
LOW_INFO_RE = re.compile(
    r"\b(?:cohesive\s+platform|interoperable\s+content|is\s+a\s+general\s+term|"
    r"is\s+generic\s+and\s+there\s+are|there\s+are\s+many\s+other|"
    r"various\s+types\s+of\s+.*?\bexist|has\s+a\s+long\s+history)\b",
    re.I,
)

# 6. Tautological / self-referential copula definitions
COPULA_RE = re.compile(
    r"^(?:(?:A|An|The)\s+)?([A-Za-z0-9\-\u2013\u2014 ']{3,60}?)\s+"
    r"(?:is|are|was|were)\s+(?:a|an|the)\s+([A-Za-z0-9\-]+)\b(.*)$"
)
# Exclude generic words that don't make a definition circular when repeated
TAUTOLOGY_IGNORE_HEADS = {
    "part", "type", "form", "kind", "name", "term", "body", "unit", "line",
    "band", "time", "area", "site", "city", "town", "year", "work", "play",
    "film", "book", "game", "song", "show", "star", "home", "plan", "base",
    "code", "data", "rule", "word", "fact", "case", "role", "side", "rate",
    "size", "mass", "load", "mode", "node", "page", "port", "mark", "item",
    "point", "field", "power", "force", "light", "sound", "water", "earth",
    "world", "state", "place", "group", "class", "order", "level", "stage",
    "value", "model", "layer", "space", "study",
}


def _stem_noun(word: str) -> str:
    w = word.lower()
    if len(w) > 5 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 5 and w.endswith("es") and w[:-2].endswith(("s", "x", "z", "ch", "sh")):
        return w[:-2]
    if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def detect_tautology(text: str) -> str | None:
    """Return a concise description if a statement repeats its subject noun as its definition head."""
    s = text.strip()
    m = COPULA_RE.match(s)
    if not m:
        return None
    subj, pred_head = m.group(1).strip(), m.group(2).strip()
    p_stem = _stem_noun(pred_head)
    if len(p_stem) < 5 or p_stem in TAUTOLOGY_IGNORE_HEADS:
        return None
    # Skip "or"-joined scientific aliases only when the head itself is NOT repeated?
    # Actually "An exoplanet or extrasolar planet is a planet..." IS a classic Wikipedia stub def.
    s_words = [_stem_noun(w) for w in re.findall(r"[A-Za-z]+", subj) if len(w) >= 4]
    if not s_words:
        return None
    if p_stem in s_words or any(len(p_stem) >= 5 and sw.endswith(p_stem) for sw in s_words):
        return f"circular definition ('{subj}' defined as '{pred_head}')"
    return None


@dataclass(frozen=True)
class QualityIssue:
    code: str       # wiki_nav | formatting | dangling_context | tautology | low_info | meta_language
    severity: str   # "error" | "warn"
    message: str


def check_statement_quality(
    text: str,
    *,
    is_prose_source: bool = False,
    check_meta: bool = True,
) -> list[QualityIssue]:
    """Inspect a single statement for junk, wiki artifacts, dangling context, tautology, or low info."""
    issues: list[QualityIssue] = []
    s = (text or "").strip()
    if not s:
        issues.append(QualityIssue("formatting", "error", "empty statement"))
        return issues

    nav_m = WIKI_NAV_RE.search(s)
    if nav_m:
        issues.append(QualityIssue("wiki_nav", "error", f"wiki/navigation leak ('{nav_m.group(0)}')"))

    if not is_prose_source:
        mk_m = STRAY_MARKUP_RE.search(s)
        if mk_m:
            issues.append(QualityIssue("formatting", "error", f"stray markup/entity ('{mk_m.group(0)}')"))
        if s.count("(") != s.count(")") or s.count("[") != s.count("]"):
            issues.append(QualityIssue("formatting", "error", "unbalanced parentheses or brackets"))
        if "  " in s:
            issues.append(QualityIssue("formatting", "warn", "contains double spaces"))
        if TRAILING_BAD_PUNCT_RE.search(s):
            issues.append(QualityIssue("formatting", "warn", "ends with incomplete punctuation"))
        if TRUNCATED_ABBREV_RE.search(s):
            issues.append(QualityIssue("formatting", "warn", f"appears truncated at abbreviation ('{TRUNCATED_ABBREV_RE.search(s).group(0)}')"))
        if s[0].islower() and not s.startswith(KNOWN_LOWER_STARTS):
            issues.append(QualityIssue("formatting", "warn", "starts with lowercase letter"))

        dang_m = DANGLING_OPEN_RE.search(s) or DANGLING_CLAUSE_PRON_RE.search(s) or DANGLING_MID_RE.search(s)
        if dang_m:
            issues.append(QualityIssue("dangling_context", "warn", f"dangling/contextless reference ('{dang_m.group(0)}')"))

        taut = detect_tautology(s)
        if taut:
            issues.append(QualityIssue("tautology", "warn", taut))

        low_m = LOW_INFO_RE.search(s)
        if low_m:
            issues.append(QualityIssue("low_info", "warn", f"low-info/boilerplate phrasing ('{low_m.group(0)}')"))

        if check_meta:
            meta_m = META_PHRASE_RE.search(s)
            if meta_m:
                issues.append(QualityIssue("meta_language", "warn", f"meta-language ('{meta_m.group(0)}')"))
    else:
        mk_m = STRAY_MARKUP_RE.search(s)
        if mk_m:
            issues.append(QualityIssue("formatting", "warn", f"stray markup/entity ('{mk_m.group(0)}')"))

    return issues


def has_blocking_source_issue(text: str, *, is_prose_source: bool = False) -> tuple[bool, str | None]:
    """Return (blocked, reason) for fetch_sources.py ingestion filtering across all datasets."""
    issues = check_statement_quality(text, is_prose_source=is_prose_source, check_meta=not is_prose_source)
    for iss in issues:
        if iss.code in ("wiki_nav", "formatting") and iss.severity == "error":
            return True, iss.message
        if not is_prose_source and iss.code in ("dangling_context", "tautology", "low_info"):
            return True, iss.message
    return False, None
