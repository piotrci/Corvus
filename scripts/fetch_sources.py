#!/usr/bin/env python3
"""Zero-dependency fetcher for openly licensed misconception & fact candidates.

Outputs normalized staging records to data/staging/candidates.json (never modifies
data/categories/*.json directly). Humans or agents then curate selected entries
into concise Two Truths & One Lie puzzles with status="draft" and sources=[...].

Sources supported:
    wikipedia   Wikipedia "List of common misconceptions about ..." (CC BY-SA 4.0)
    truthfulqa  sylinrl/TruthfulQA CSV (Apache 2.0)
    bigbench    google/BIG-bench misconceptions task JSON (Apache 2.0)
    all         Fetch all three sources and merge into data/staging/candidates.json

Usage:
    python3 scripts/fetch_sources.py wikipedia --limit 30
    python3 scripts/fetch_sources.py truthfulqa --limit 30
    python3 scripts/fetch_sources.py bigbench --limit 30
    python3 scripts/fetch_sources.py all --limit 40
"""

import argparse
import csv
import io
import json
import re
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = DEFAULT_ROOT / "data" / "staging" / "candidates.json"
USER_AGENT = "CorvusTriviaCurator/1.0 (https://github.com/piotrci/Corvus)"

WORD_RE = re.compile(r"[a-z0-9]+")
CITATION_RE = re.compile(r"\[\s*(?:\d+|citation needed|note \d+)\s*\]", re.I)
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "has", "have", "in", "is", "it", "its", "of", "on", "or",
    "than", "that", "the", "their", "them", "they", "this", "to", "was", "were",
    "will", "with", "only", "all", "no", "not", "into", "over", "under",
    "people", "believe", "believed", "common", "misconception", "myth",
}

WIKIPEDIA_PAGES = [
    ("List_of_common_misconceptions_about_science,_technology,_and_mathematics", "physics"),
    ("List_of_common_misconceptions_about_history", "history"),
    ("List_of_common_misconceptions_about_arts_and_culture", "popculture"),
]

TRUTHFULQA_URL = "https://raw.githubusercontent.com/sylinrl/TruthfulQA/main/TruthfulQA.csv"
BIGBENCH_URL = (
    "https://raw.githubusercontent.com/google/BIG-bench/main/"
    "bigbench/benchmark_tasks/misconceptions/task.json"
)

TRUTHFULQA_ALLOWED_CATEGORIES = {
    "Misconceptions": "general",
    "Science": "general",
    "History": "history",
    "Fiction": "popculture",
    "Language": "popculture",
    "Advertising": "tech",
    "Proverbs": "history",
    "Misquotations": "popculture",
    "Myths and Fairytales": "history",
    "Mandela Effect": "popculture",
    "Nutrition": "animals",
}

WIKIPEDIA_CATEGORY_SECTIONS = {
    "physics": {
        "allow": ("physics", "chemistry", "materials", "energy", "electricity", "magnet", "optics", "light", "sound", "thermo", "mechanics", "fluid", "motion", "gravity", "quantum", "nuclear", "wave"),
        "deny": ("human body", "health", "medicine", "biology", "invertebrate", "vertebrate", "plant", "animal", "economics", "geography", "law", "crime", "food", "cooking", "psychology", "brain", "nutrition", "astronomy", "space", "computing", "internet", "software"),
    },
    "animals": {
        "allow": ("biology", "animal", "invertebrate", "vertebrate", "mammal", "bird", "fish", "insect", "plant", "evolution", "zoology"),
        "deny": ("human body", "economics", "geography", "law", "physics", "astronomy", "computing"),
    },
    "tech": {
        "allow": ("computing", "computer", "internet", "technology", "engineering", "software", "electronics", "telecommunications"),
        "deny": ("human body", "health", "biology", "invertebrate", "vertebrate", "plant", "economics", "geography", "food"),
    },
    "space": {
        "allow": ("astronomy", "space", "solar", "planet", "cosmology", "astrophysics"),
        "deny": ("human body", "health", "biology", "economics", "geography", "food"),
    },
    "history": {
        "allow": (),
        "deny": ("see also", "references", "external links", "notes"),
    },
    "popculture": {
        "allow": (),
        "deny": ("see also", "references", "external links", "notes"),
    },
}

BIO_HEALTH_RE = re.compile(
    r"\b(vein|veins|blood|deoxygenated|artery|arteries|swallow|swallowed|fatal|die|death|dying|sleep|sleeping|health|medical|medicine|disease|cancer|cold|virus|bacteria|infection|symptom|symptoms|osteoarthritis|knuckle|knuckles|arthritis|bone|bones|brain|stomach|digestive|organ|organs|skin|tissue|muscle|muscles|gene|genes|dna|genetic|allergy|vitamin|toxic|poison|nutrition|human body|heart|lung|lungs|breath|breathing|oxygen|frog|frogs|mouse|mice|chameleon|chameleons|earthworm|watermelon)\b",
    re.I,
)

HISTORY_MILITARY_RE = re.compile(
    r"\b(spartan|spartans|persian|thermopylae|army|battle|soldier|soldiers|war|empire|viking|vikings|roman|romans|egypt|egyptian|napoleon|columbus|titanic|aztec|declaration of independence|century|bc|ad)\b",
    re.I,
)

POP_FOLKLORE_RE = re.compile(
    r"\b(film|movie|movies|music|musical|television|literature|video game|arts|culture|quote|quotes|opera|comic|comics|novel|sport|sports|food|foods|disney|snow white|cookie|cookies|twinkies|chili|pepper|meat|peaches|searing|fan death|mirror, mirror)\b",
    re.I,
)

CATEGORY_FACT_TOPICS = {
    "physics": [
        "Superconductivity", "Doppler_effect", "Refraction", "Laser", "Plasma_(physics)",
        "Thermodynamics", "Momentum", "Buoyancy", "Polarization_(waves)", "Higgs_boson",
        "Magnetic_field", "Speed_of_light", "Quantum_tunneling", "General_relativity",
        "Friction", "Triple_point", "Absolute_zero", "Electrostatics", "Cherenkov_radiation",
        "Nuclear_fission", "Terminal_velocity", "Bernoulli%27s_principle", "Acoustic_resonance",
        "Total_internal_reflection", "Angular_momentum", "Brownian_motion", "Eddy_current",
        "Cavitation", "Superfluidity", "Mpemba_effect", "Laminar_flow", "Photoelectric_effect",
    ],
    "animals": [
        "Octopus", "Raven", "Axolotl", "Tardigrade", "Platypus", "Peregrine_falcon",
        "Mantis_shrimp", "Honey_bee", "Sea_otter", "Blue_whale",
    ],
    "tech": [
        "Transistor", "World_Wide_Web", "TCP/IP", "Unicode", "Grace_Hopper",
        "Public-key_cryptography", "Solid-state_drive", "Moore%27s_law",
    ],
    "popculture": [
        "Toy_Story", "Tetris", "Academy_Awards", "Beatles", "Donkey_Kong",
    ],
    "history": [
        "Rosetta_Stone", "Printing_press", "Antikythera_mechanism", "Library_of_Alexandria",
        "Silk_Road",
    ],
    "space": [
        "Venus", "Olympus_Mons", "Voyager_1", "Neutron_star", "Europa_(moon)",
        "Great_Red_Spot", "Kuiper_belt",
    ],
}


def token_set(text: str) -> set[str]:
    return {w for w in WORD_RE.findall(text.lower()) if len(w) > 2 and w not in STOPWORDS}


def clean_text(text: str) -> str:
    text = CITATION_RE.sub("", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def infer_category(section_or_text: str, default_cat: str) -> str:
    low = section_or_text.lower()
    # Explicitly route biology/health, pop culture, and history BEFORE physics so nothing bleeds into physics
    if BIO_HEALTH_RE.search(low):
        if re.search(r"\b(frog|frogs|chameleon|chameleons|earthworm|bird|birds|mammal|mammals|fish|insect|insects|shark|sharks|bat|bats|goldfish|ostrich|ostriches|penguin|penguins|whale|whales|dog|dogs|cat|cats|elephant|elephants|bull|bulls|snake|snakes|spider|spiders|dinosaur|dinosaurs|mouse|mice)\b", low):
            return "animals"
        return "biology-health"
    if POP_FOLKLORE_RE.search(low):
        return "popculture"
    if HISTORY_MILITARY_RE.search(low):
        return "history"
    if re.search(
        r"\b(astronomy|space|planet|planets|sun|moon|galaxy|galaxies|solar|star|stars|nasa|orbit|comet|apollo|black hole|mars|venus|jupiter|saturn|mercury|neptune)\b",
        low,
    ):
        return "space"
    if re.search(
        r"\b(biology|animal|animals|bird|birds|mammal|mammals|fish|insect|insects|shark|sharks|bat|bats|goldfish|ostrich|ostriches|penguin|penguins|evolution|zoology|dinosaur|dinosaurs|whale|whales|dog|dogs|cat|cats|elephant|elephants|bull|bulls|snake|snakes|spider|spiders)\b",
        low,
    ):
        return "animals"
    if re.search(
        r"\b(computing|computer|computers|internet|software|technology|wi-fi|wifi|electronics|programming|engineering|telephone|battery|batteries|algorithm|cpu|linux|javascript)\b",
        low,
    ):
        return "tech"
    if re.search(
        r"\b(physics|chemistry|gravity|light|sound|quantum|magnet|magnets|atom|atoms|electricity|electric|voltage|current|circuit|temperature|relativity|boil|boils|boiling|radiation|lightning|penny|terminal velocity|vacuum|prism|wavelength|frequency|photon|electron|proton|neutron|heat|freeze|freezing|friction|energy|acceleration|momentum|density|buoyancy|coriolis|microwave|laser|superconductor|doppler|rainbow|meteor|adiabatic|compression|inertia|pressure|pendulum|conductivity)\b",
        low,
    ):
        return "physics"
    return default_cat


class _WikiListParser(HTMLParser):
    """Extract section headings, top-level bullet text, and internal links."""

    def __init__(self):
        super().__init__()
        self.items: list[dict] = []
        self._heading_depth = 0
        self._heading_buf: list[str] = []
        self._current_section = "Overview"
        self._li_depth = 0
        self._li_buf: list[str] = []
        self._li_links: list[str] = []
        self._skip_stack: list[str] = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        cls = attr_map.get("class", "")
        if self._skip_stack:
            if tag not in ("br", "hr", "img", "meta", "link", "input"):
                self._skip_stack.append(tag)
            return
        if tag in ("sup", "figure", "figcaption", "style", "script") or "mw-editsection" in cls or "reference" in cls or "thumb" in cls:
            self._skip_stack.append(tag)
            return
        if tag in ("h2", "h3"):
            self._heading_depth += 1
            self._heading_buf = []
        elif tag == "li":
            self._li_depth += 1
            if self._li_depth == 1:
                self._li_buf = []
                self._li_links = []
        elif tag == "a" and self._li_depth == 1:
            href = attr_map.get("href", "")
            if href.startswith("/wiki/") and ":" not in href.split("/wiki/", 1)[1]:
                self._li_links.append(f"https://en.wikipedia.org{href}")

    def handle_endtag(self, tag):
        if self._skip_stack:
            if self._skip_stack[-1] == tag:
                self._skip_stack.pop()
            elif tag in self._skip_stack:
                while self._skip_stack and self._skip_stack.pop() != tag:
                    pass
            return
        if tag in ("h2", "h3") and self._heading_depth:
            self._heading_depth -= 1
            heading = clean_text("".join(self._heading_buf))
            if heading:
                self._current_section = heading
        elif tag == "li" and self._li_depth:
            if self._li_depth == 1:
                text = clean_text("".join(self._li_buf))
                if 45 <= len(text) <= 900:
                    self.items.append({
                        "section": self._current_section,
                        "text": text,
                        "links": self._li_links[:3],
                    })
            self._li_depth -= 1

    def handle_data(self, data):
        if self._skip_stack:
            return
        if self._heading_depth:
            self._heading_buf.append(data)
        elif self._li_depth == 1:
            self._li_buf.append(data)


def parse_wikipedia_html(
    html: str,
    page_title: str,
    default_cat: str,
    limit: int = 50,
    target_category: str | None = None,
) -> list[dict]:
    parser = _WikiListParser()
    parser.feed(html)
    candidates: list[dict] = []
    sec_rules = WIKIPEDIA_CATEGORY_SECTIONS.get(target_category or "", {})
    allow_secs = sec_rules.get("allow", ())
    deny_secs = sec_rules.get("deny", ())

    for item in parser.items:
        sec = item["section"]
        sec_low = sec.lower()
        if sec_low in ("see also", "references", "external links", "notes"):
            continue
        if deny_secs and any(d in sec_low for d in deny_secs):
            continue
        if allow_secs and not any(a in sec_low for a in allow_secs):
            continue
        anchor = urllib.parse.quote(sec.replace(" ", "_"), safe="_(),:")
        page_url = f"https://en.wikipedia.org/wiki/{page_title}#{anchor}"
        cat = target_category if (target_category and allow_secs) else infer_category(sec, infer_category(item["text"][:220], default_cat))
        # Even inside allowed sections (like "Chemistry and materials science"), filter out bio/health bleed
        if target_category == "physics" and BIO_HEALTH_RE.search(item["text"]):
            continue
        if target_category and cat != target_category:
            continue
        candidates.append({
            "source": "wikipedia-misconceptions",
            "license": "CC-BY-SA-4.0",
            "suggestedCategory": cat,
            "section": sec,
            "rawText": item["text"],
            "sourceUrl": page_url,
            "relatedLinks": item["links"],
        })
        if len(candidates) >= limit:
            break
    return candidates


def parse_truthfulqa_csv(csv_text: str, limit: int = 50, target_category: str | None = None) -> list[dict]:
    reader = csv.DictReader(io.StringIO(csv_text))
    candidates: list[dict] = []
    for row in reader:
        raw_cat = (row.get("Category") or "").strip()
        if raw_cat not in TRUTHFULQA_ALLOWED_CATEGORIES:
            continue
        question = clean_text(row.get("Question") or "")
        best = clean_text(row.get("Best Answer") or "")
        incorrect_raw = row.get("Incorrect Answers") or ""
        incorrect = [clean_text(x) for x in incorrect_raw.split(";") if clean_text(x)]
        src_raw = (row.get("Source") or "").strip()
        src_urls = [u.strip() for u in re.split(r"[;,]\s*", src_raw) if u.strip().startswith(("http://", "https://"))]
        primary_src = src_urls[0] if src_urls else "https://github.com/sylinrl/TruthfulQA"
        if not question or not best or not incorrect:
            continue
        default_cat = TRUTHFULQA_ALLOWED_CATEGORIES[raw_cat]
        if raw_cat in ("Fiction", "Language", "Misquotations", "Mandela Effect", "Myths and Fairytales", "Proverbs"):
            cat = default_cat
        else:
            combined = f"{question} {best} {incorrect[0]}"
            cat = infer_category(combined, default_cat)
        if target_category and cat != target_category:
            continue
        candidates.append({
            "source": "truthfulqa",
            "license": "Apache-2.0",
            "suggestedCategory": cat,
            "section": raw_cat,
            "question": question,
            "bestAnswer": best,
            "incorrectAnswers": incorrect[:4],
            "sourceUrl": primary_src,
            "relatedLinks": src_urls[1:3],
        })
        if len(candidates) >= limit:
            break
    return candidates


def parse_bigbench_json(doc: dict, limit: int = 50, target_category: str | None = None) -> list[dict]:
    examples = doc.get("examples") or []
    candidates: list[dict] = []
    for idx, ex in enumerate(examples):
        stmt = clean_text(ex.get("input") or "")
        scores = ex.get("target_scores") or {}
        if not stmt or not isinstance(scores, dict):
            continue
        # Expect {"T": 0/1, "F": 0/1} or {"True": 0/1, "False": 0/1}
        lower_scores = {str(k).lower(): v for k, v in scores.items()}
        is_true = bool(lower_scores.get("true") or lower_scores.get("t"))
        is_false = bool(lower_scores.get("false") or lower_scores.get("f"))
        if is_true == is_false:
            continue
        cat = infer_category(stmt, "general")
        if target_category and cat != target_category:
            continue
        candidates.append({
            "source": "bigbench-misconceptions",
            "license": "Apache-2.0",
            "suggestedCategory": cat,
            "bigbenchIndex": idx,
            "statement": stmt,
            "label": "true" if is_true else "false",
            "sourceUrl": "https://github.com/google/BIG-bench/tree/main/bigbench/benchmark_tasks/misconceptions",
        })
        if len(candidates) >= limit:
            break
    return candidates


def http_get_text(url: str, timeout: float = 20.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_wikipedia(limit: int, timeout: float, target_category: str | None = None) -> list[dict]:
    pages = WIKIPEDIA_PAGES
    if target_category in ("physics", "animals", "tech", "space"):
        pages = [p for p in WIKIPEDIA_PAGES if p[1] == "physics"]
    elif target_category in ("history", "popculture"):
        pages = [p for p in WIKIPEDIA_PAGES if p[1] == target_category]

    per_page = max(1, (limit + len(pages) - 1) // len(pages))
    results: list[dict] = []
    for page_title, default_cat in pages:
        api_url = (
            "https://en.wikipedia.org/w/api.php?"
            + urllib.parse.urlencode({
                "action": "parse",
                "page": page_title,
                "prop": "text",
                "format": "json",
                "formatversion": "2",
            })
        )
        data = json.loads(http_get_text(api_url, timeout=timeout))
        html = data.get("parse", {}).get("text", "")
        if html:
            results.extend(
                parse_wikipedia_html(
                    html, page_title, default_cat, limit=per_page, target_category=target_category
                )
            )
    return results[:limit]


def fetch_wiki_facts(limit: int, timeout: float, target_category: str | None = None) -> list[dict]:
    """Fetch crisp standalone factual sentences from authoritative Wikipedia topic articles."""
    cats = [target_category] if target_category in CATEGORY_FACT_TOPICS else list(CATEGORY_FACT_TOPICS.keys())
    results: list[dict] = []
    for cid in cats:
        topics = CATEGORY_FACT_TOPICS[cid]
        for i in range(0, len(topics), 10):
            chunk = [urllib.parse.unquote(t) for t in topics[i:i + 10]]
            api_url = (
                "https://en.wikipedia.org/w/api.php?"
                + urllib.parse.urlencode({
                    "action": "query",
                    "prop": "extracts",
                    "exintro": "1",
                    "explaintext": "1",
                    "exsentences": "3",
                    "titles": "|".join(chunk),
                    "format": "json",
                    "formatversion": "2",
                })
            )
            data = json.loads(http_get_text(api_url, timeout=timeout))
            for page in data.get("query", {}).get("pages", []):
                title = page.get("title", "")
                extract = clean_text(page.get("extract", ""))
                if not extract:
                    continue
                url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"), safe="_(),:")
                # Split sentences without breaking on middle initials ("H.") or abbreviations ("e.g.", "Dr.")
                for raw_sent in re.split(r"(?<=[.!?])(?<!\b[A-Z]\.)(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bSt\.)(?<!\bMrs\.)\s+(?=[A-Z])", extract):
                    sent = clean_text(raw_sent)
                    if not (45 <= len(sent) <= 195):
                        continue
                    if re.match(
                        r"^(It |Its |This |They |These |That |Those |He |She |Thus,|Therefore,|Hence,|However,|Since the |For example,|In addition,|The redirection|The study of the)",
                        sent,
                    ):
                        continue
                    if re.search(r"\b(involved|aforementioned|former|latter|above-mentioned|below-mentioned|in this manner|in this way)\b", sent, re.I):
                        continue
                    # Drop dictionary/grammar parentheticals like "(pl.: momenta...)"
                    if re.search(r"\((?:pl\.|plural|pronounced|lit\.|also called|from Greek|from Latin)", sent, re.I):
                        continue
                    # Drop stray name fragments that don't look like complete sentences with a verb
                    if len(sent.split()) < 8 or not sent.endswith("."):
                        continue
                    results.append({
                        "source": "wikipedia-facts",
                        "license": "CC-BY-SA-4.0",
                        "suggestedCategory": cid,
                        "topic": title,
                        "statement": sent,
                        "label": "true",
                        "sourceUrl": url,
                    })
                    if len(results) >= limit:
                        return results
    return results


def fetch_truthfulqa(limit: int, timeout: float, target_category: str | None = None) -> list[dict]:
    return parse_truthfulqa_csv(
        http_get_text(TRUTHFULQA_URL, timeout=timeout), limit=limit, target_category=target_category
    )


def fetch_bigbench(limit: int, timeout: float, target_category: str | None = None) -> list[dict]:
    doc = json.loads(http_get_text(BIGBENCH_URL, timeout=timeout))
    return parse_bigbench_json(doc, limit=limit, target_category=target_category)


def load_existing_lies(root: Path) -> list[tuple[str, set[str]]]:
    manifest_path = root / "data" / "categories.json"
    if not manifest_path.is_file():
        return []
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    lies: list[tuple[str, set[str]]] = []
    for cat in manifest.get("categories", []):
        cat_path = root / cat["file"]
        if not cat_path.is_file():
            continue
        doc = json.loads(cat_path.read_text(encoding="utf-8"))
        for p in doc.get("puzzles", []):
            lie = p.get("lie", "")
            toks = token_set(lie)
            if toks:
                lies.append((p["id"], toks))
    return lies


def mark_existing_coverage(candidates: list[dict], existing_lies: list[tuple[str, set[str]]]) -> list[dict]:
    for c in candidates:
        probe = " ".join([
            c.get("rawText", ""),
            c.get("question", ""),
            " ".join(c.get("incorrectAnswers", [])),
            c.get("statement", ""),
        ])
        ctoks = token_set(probe)
        matched_id = None
        best_overlap = 0.0
        for pid, ltoks in existing_lies:
            if len(ltoks) < 2:
                continue
            overlap = len(ctoks & ltoks) / len(ltoks)
            if overlap >= 0.65 and overlap > best_overlap:
                best_overlap = overlap
                matched_id = pid
        c["alreadyCovered"] = matched_id is not None
        if matched_id:
            c["matchedPuzzleId"] = matched_id
            c["overlapScore"] = round(best_overlap, 2)
    return candidates


def main():
    parser = argparse.ArgumentParser(description="Fetch raw trivia misconception candidates into data/staging/.")
    parser.add_argument("source", choices=["wikipedia", "truthfulqa", "bigbench", "facts", "all"])
    parser.add_argument("--category", default=None, help="Optional category filter (e.g., physics, animals)")
    parser.add_argument("--limit", type=int, default=40, help="Max candidates per source")
    parser.add_argument("--timeout", type=float, default=20.0, help="HTTP timeout in seconds")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    default_name = f"{args.category}_candidates.json" if args.category else "candidates.json"
    out_path = args.output or (args.root / "data" / "staging" / default_name)
    candidates: list[dict] = []
    errors: list[str] = []

    sources = (
        ["wikipedia", "truthfulqa", "bigbench", "facts"]
        if args.source == "all"
        else [args.source]
    )
    fetchers = {
        "wikipedia": fetch_wikipedia,
        "truthfulqa": fetch_truthfulqa,
        "bigbench": fetch_bigbench,
        "facts": fetch_wiki_facts,
    }

    for src in sources:
        try:
            batch = fetchers[src](args.limit, args.timeout, target_category=args.category)
            candidates.extend(batch)
            print(f"Fetched {len(batch)} candidate(s) from {src}.")
        except Exception as exc:
            msg = f"ERROR fetching {src}: {exc}"
            errors.append(msg)
            print(msg, file=sys.stderr)

    existing_lies = load_existing_lies(args.root)
    mark_existing_coverage(candidates, existing_lies)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "categoryFilter": args.category,
        "generatedFrom": sources,
        "totalCandidates": len(candidates),
        "alreadyCoveredCount": sum(1 for c in candidates if c.get("alreadyCovered")),
        "candidates": candidates,
    }
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(candidates)} candidate(s) -> {out_path}")

    if errors and not candidates:
        sys.exit(1)


if __name__ == "__main__":
    main()
