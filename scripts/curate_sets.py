#!/usr/bin/env python3
"""Repeatable curation, anti-spoiler pairing, human review, and merge workflow for Corvus.

Workflow:
  1. Fetch candidates into staging:
       python3 scripts/fetch_sources.py all --category physics --limit 60
  2. Compile high-quality candidate sets for human review:
       python3 scripts/curate_sets.py compile --category physics --count 7
  3. Inspect review batches & record decisions:
       python3 scripts/curate_sets.py status
       python3 scripts/curate_sets.py check-batch data/review/physics/<batch>.json
       python3 scripts/curate_sets.py decide data/review/physics/<batch>.json --id rev-0001 approved
  4. Merge approved sets into data/categories/<category>.json & sync counts:
       python3 scripts/curate_sets.py merge data/review/physics/<batch>.json
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
from quality_guards import META_PHRASE_RE, check_statement_quality  # noqa: E402

WORD_RE = re.compile(r"[a-z0-9]+")
NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?\b")
NEGATION_RE = re.compile(r"\b(not|never|cannot|can't|doesn't|don't|didn't|no|none|neither)\b", re.I)
SECOND_PERSON_WARNING_RE = re.compile(r"^\s*(you will|you can|if you|it is fatal|do not|never )\b", re.I)

DOMAIN_LEAK_PATTERNS = {
    "physics": [
        ("biology/health", re.compile(
            r"\b(vein|veins|blood|deoxygenated|artery|swallow|swallowed|fatal|die|death|sleep|sleeping|"
            r"health|medical|medicine|disease|cancer|common cold|virus|bacteria|infection|osteoarthritis|knuckle|"
            r"knuckles|bone|bones|brain|stomach|digestive|organ|organs|skin|tissue|muscle|gene|genes|dna|"
            r"genetic|allergy|vitamin|toxic|poison|nutrition|human body|heart|lung|lungs|frog|frogs|mouse|"
            r"chameleon|earthworm|watermelon)\b",
            re.I,
        )),
        ("history/military", re.compile(
            r"\b(spartan|spartans|persian|thermopylae|army|battle|soldier|viking|vikings|roman|napoleon|columbus|aztec)\b",
            re.I,
        )),
        ("popculture/food", re.compile(
            r"\b((?<!thin )(?<!soap )(?<!oxide )film|movie|movies|music|musical|novel|opera|disney|snow white|cookie|twinkies|chili|pepper|meat|searing|fan death)\b",
            re.I,
        )),
    ],
    "animals": [
        ("tech/computing", re.compile(
            r"\b(computer|software|hardware|internet|wi-fi|browser|malware|algorithm|bitcoin|smartphone|javascript|linux|server|tcp/ip)\b",
            re.I,
        )),
        ("popculture/food", re.compile(
            r"\b(movie|movies|album|oscar|grammy|novel|opera|disney|pokemon|mario|pac-man|twinkies|cookie|chili pepper)\b",
            re.I,
        )),
        ("space/astrophysics", re.compile(
            r"\b(exoplanet|black hole|supernova|galaxy|nebula|quasar|light-year|hubble|apollo 11|voyager)\b",
            re.I,
        )),
    ],
    "tech": [
        ("animals/biology", re.compile(
            r"\b(shark|whale|octopus|penguin|bat|bats|goldfish|ostrich|chameleon|camel|porcupine|dinosaur|mammal|amphibian|reptile)\b",
            re.I,
        )),
        ("food/health", re.compile(
            r"\b(twinkies|cookie|chili pepper|watermelon|osteoarthritis|knuckles|vitamin|common cold|veins|blood)\b",
            re.I,
        )),
    ],
    "popculture": [
        ("medical/health", re.compile(
            r"\b(osteoarthritis|knuckles|veins|deoxygenated|cancer|bacteria|virus|infection|vitamin|digestive|watermelon seed)\b",
            re.I,
        )),
        ("tech/specs", re.compile(
            r"\b(tcp/ip|utf-8|public-key|dns|http|firewall|botnet|superconductor|quantum tunneling)\b",
            re.I,
        )),
    ],
    "history": [
        ("medical/health", re.compile(
            r"\b(osteoarthritis|knuckles|veins|deoxygenated|cancer|vitamin|digestive|watermelon seed)\b",
            re.I,
        )),
        ("tech/modern", re.compile(
            r"\b(smartphone|bluetooth|wi-fi|usb|bitcoin|incognito|megapixel|oled|linux|javascript)\b",
            re.I,
        )),
    ],
    "space": [
        ("animals/biology", re.compile(
            r"\b(shark|whale|octopus|penguin|goldfish|ostrich|chameleon|camel|porcupine|frog|dog|cat|mammal|insect)\b",
            re.I,
        )),
        ("food/health", re.compile(
            r"\b(twinkies|cookie|chili pepper|watermelon|osteoarthritis|knuckles|vitamin|veins|blood|cancer)\b",
            re.I,
        )),
    ],
}

CATEGORY_SUBDOMAINS = {
    "physics": [
        ("optics", re.compile(r"\b(light|laser|refract|refraction|prism|photon|polariz|wavelength|cherenkov|optical|mirror|rainbow|spectrum|electromagnetic|diffract|photoelectric)\b", re.I)),
        ("thermodynamics", re.compile(r"\b(heat|temperature|kelvin|rankine|absolute zero|boil|freeze|triple point|thermal|entropy|mpemba|adiabatic|compression|melting|glass)\b", re.I)),
        ("electromagnetism", re.compile(r"\b(electric|electricity|magnetic|magnet|superconduct|voltage|current|eddy|electrostatic|electron|charge|battery|microwave|light bulb|lightning|faraday|piezo)\b", re.I)),
        ("mechanics", re.compile(r"\b(momentum|angular|friction|gravity|velocity|acceleration|penny|inertia|pendulum|force|mass|weight|meteor|entry|collision|lift|wing|kinetic)\b", re.I)),
        ("fluids", re.compile(r"\b(fluid|buoyancy|bernoulli|laminar|cavitation|superfluid|pressure|density|turbulent|liquid|coriolis|water|drain|viscosity)\b", re.I)),
        ("acoustics", re.compile(r"\b(sound|acoustic|doppler|pitch|sonic|resonance|decibel|echo|frequency|gunshot|standing wave)\b", re.I)),
        ("nuclear_quantum", re.compile(r"\b(nuclear|fission|fusion|atom|atomic|nucleus|quantum|tunneling|higgs|boson|radiation|plasma|relativity)\b", re.I)),
    ],
    "animals": [
        ("mammals", re.compile(r"\b(mammal|whale|orca|dolphin|bat|bats|elephant|cheetah|bear|otter|sloth|panda|leopard|giraffe|hippo|wombat|pangolin|camel|dog|cat|wolf|lion|cow|bull|rat|mole|kangaroo|koala|platypus|echidna|capybara|narwhal|meerkat|lemur|lemming|porcupine|gorilla|chimpanzee|zebra|deer|moose|beaver)\b", re.I)),
        ("birds", re.compile(r"\b(bird|birds|raven|crow|falcon|albatross|hummingbird|lyrebird|flamingo|owl|kiwi|kakapo|penguin|ostrich|duck|eagle|parrot|pigeon|woodpecker|stork|vulture|pelican|swan|peacock|cuckoo|magpie)\b", re.I)),
        ("marine", re.compile(r"\b(octopus|cuttlefish|squid|shrimp|shark|whale|fish|eel|seahorse|coral|jellyfish|starfish|crab|lobster|clam|dolphin|orca|salmon|tuna|ray|orca|turtle|walrus|seal)\b", re.I)),
        ("insects_arachnids", re.compile(r"\b(insect|ant|bee|butterfly|beetle|spider|tarantula|scorpion|mosquito|fly|wasp|moth|grasshopper|mantis|dragonfly|termite|cockroach|cricket|firefly|centipede|flea|harvestmen|daddy longlegs)\b", re.I)),
        ("reptiles_amphibians", re.compile(r"\b(reptile|snake|lizard|chameleon|crocodile|alligator|komodo|dragon|gecko|iguana|tortoise|frog|toad|salamander|axolotl|newt|amphibian|cobra|python|viper)\b", re.I)),
    ],
    "tech": [
        ("networking", re.compile(r"\b(internet|web|http|https|dns|tcp|ip|arpanet|ethernet|wi-fi|bluetooth|nfc|li-fi|fiber-optic|network|packet|router|protocol|email|sms|url)\b", re.I)),
        ("hardware", re.compile(r"\b(transistor|ssd|ram|flash|cpu|microprocessor|chip|integrated circuit|vacuum tube|mouse|keyboard|qwerty|touchscreen|oled|display|screen|camera|megapixel|battery|usb|optical disc|hardware|eniac|punch card)\b", re.I)),
        ("software_security", re.compile(r"\b(software|operating system|unix|linux|windows|macos|git|browser|incognito|malware|virus|firewall|botnet|encryption|cryptography|zero-day|algorithm|programming|code|unicode|ascii|utf-8|jpeg|mp3|qr code|gui|app|javascript|java)\b", re.I)),
        ("computing_history", re.compile(r"\b(turing|lovelace|hopper|babbage|apollo guidance|apple|google|microsoft|ibm|moore|early computer|first computer|invented|194\d|195\d|196\d|197\d|198\d)\b", re.I)),
    ],
    "popculture": [
        ("cinema", re.compile(r"\b(film|movie|cinema|oscar|academy award|director|actor|star wars|jaws|psycho|citizen kane|casablanca|jurassic|toy story|wizard of oz|spirited away|parasite|chaplin|disney|ghibli|snow white|hollywood)\b", re.I)),
        ("music", re.compile(r"\b(music|song|album|band|beatles|elvis|thriller|grammy|beethoven|mozart|opera|symphony|bohemian|rhapsody|pink floyd|abbey road|composer|violin|piano|guitar|singer|rock)\b", re.I)),
        ("games", re.compile(r"\b(video game|game|tetris|mario|pac-man|pikachu|pokemon|minecraft|pong|donkey kong|playstation|nintendo|snes|game boy|xbox|atari|monopoly|chess|console|arcade)\b", re.I)),
        ("literature_art", re.compile(r"\b(novel|book|author|literature|poem|shakespeare|sherlock|holmes|frankenstein|dracula|tolkien|mona lisa|starry night|van gogh|picasso|painting|sculpture|art|museum|artist|quote|phrase)\b", re.I)),
        ("sports", re.compile(r"\b(sport|olympic|world cup|football|soccer|baseball|basketball|tennis|golf|hockey|boxing|marathon|athlete|stadium)\b", re.I)),
    ],
    "history": [
        ("ancient", re.compile(r"\b(ancient|pyramid|egypt|pharaoh|rome|roman|greece|greek|colosseum|pompeii|parthenon|stonehenge|hammurabi|rosetta|library of alexandria|terracotta|silk road|antikythera|petra|maya|aztec|inca|dead sea|gladiator|sparta|cleopatra|caesar)\b", re.I)),
        ("medieval", re.compile(r"\b(medieval|middle ages|viking|vikings|magna carta|black death|bayeux|byzantine|ottoman|mongol|crusade|castle|knight|feudal|angkor|plague|gutenberg|printing press|1[0-4]\d{2})\b", re.I)),
        ("early_modern", re.compile(r"\b(renaissance|columbus|magellan|age of discovery|pilgrim|salem|witch|french revolution|american revolution|declaration|george washington|napoleon|marie antoinette|newton|galileo|1[5-7]\d{2})\b", re.I)),
        ("modern", re.compile(r"\b(industrial revolution|titanic|suez|panama|statue of liberty|eiffel|anglo-zanzibar|berlin wall|world war|apollo 11|meiji|president|18\d{2}|19\d{2})\b", re.I)),
    ],
    "space": [
        ("planets_moons", re.compile(r"\b(planet|mercury|venus|earth|mars|jupiter|saturn|uranus|neptune|pluto|ceres|moon|europa|titan|enceladus|ganymede|phobos|deimos|io|olympus mons|great red spot|ring|rings)\b", re.I)),
        ("stars_galaxies", re.compile(r"\b(star|sun|solar|proxima|sirius|betelgeuse|polaris|neutron star|pulsar|white dwarf|red giant|supernova|black hole|event horizon|milky way|andromeda|galaxy|sagittarius)\b", re.I)),
        ("small_bodies", re.compile(r"\b(comet|asteroid|kuiper|oort|meteor|meteorite|dwarf planet|halley|belt|debris|dust|ice)\b", re.I)),
        ("exploration", re.compile(r"\b(nasa|voyager|hubble|james webb|telescope|iss|international space station|cassini|new horizons|perseverance|ingenuity|rover|apollo|spacecraft|astronaut|mission|orbit|probe)\b", re.I)),
    ],
}


def detect_domain_leak(text: str, category: str | None) -> str | None:
    if not category or category not in DOMAIN_LEAK_PATTERNS:
        return None
    for leak_name, pat in DOMAIN_LEAK_PATTERNS[category]:
        m = pat.search(text)
        if m:
            return f"{leak_name} term '{m.group(0)}'"
    return None


def detect_subdomain(text: str, category: str | None) -> str:
    pats = CATEGORY_SUBDOMAINS.get(category or "")
    if pats:
        for name, pat in pats:
            if pat.search(text):
                return name
    return "general"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "because", "been", "being", "but",
    "by", "can", "could", "did", "do", "does", "for", "from", "had", "has", "have",
    "how", "in", "into", "is", "it", "its", "his", "her", "him", "may", "might", "more", "most", "not",
    "of", "on", "one", "only", "or", "other", "over", "said", "same", "should",
    "since", "so", "some", "such", "than", "that", "the", "their", "them", "then",
    "there", "these", "they", "this", "those", "through", "to", "two", "under",
    "used", "using", "very", "was", "were", "what", "when", "where", "which",
    "while", "who", "will", "with", "would", "also", "about", "all", "any",
    "always", "often", "known", "called", "many", "much", "make", "made",
    "below", "above", "around", "between", "during", "without", "within",
    "across", "after", "before", "until", "against", "toward", "towards",
    "inside", "outside", "nearly", "almost", "usually", "becomes", "become",
    "greater", "less", "lower", "higher", "different", "certain", "various",
}

# Broad generic domain words allowed to repeat lightly without counting as a spoiler
GENERIC_WORDS = {
    "physics", "science", "scientific", "physical", "object", "objects", "matter",
    "system", "systems", "world", "earth", "human", "humans", "people", "time",
    "year", "years", "cause", "causes", "caused", "effect", "effects", "type",
    "form", "state", "amount", "large", "small", "high", "low", "fast", "slow",
    "first", "second", "third", "part", "parts", "body", "bodies", "number",
}

MAX_STATEMENT_LEN = 220
IDEAL_MIN_LEN = 45
IDEAL_MAX_LEN = 185


def stem(word: str) -> str:
    w = word.lower()
    for suf in ("ingly", "ation", "ition", "ment", "ness", "ities", "ity", "ies", "ing", "ers", "ion", "es", "ed", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[:-len(suf)]
    return w


def norm(text: str) -> str:
    return " ".join(str(text).lower().strip().split())


def salient_stems(text: str) -> set[str]:
    out = set()
    for w in WORD_RE.findall(text.lower()):
        if len(w) <= 2 or w in STOPWORDS or w in GENERIC_WORDS or w.isdigit():
            continue
        out.add(stem(w))
    return out


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check_pair_spoiler(
    stmt_a: str,
    stmt_b: str,
    cluster_a: str | None = None,
    cluster_b: str | None = None,
) -> tuple[bool, list[str], float]:
    """Return (has_conflict, reasons, overlap_score) checking if two statements spoil each other."""
    reasons: list[str] = []
    if cluster_a and cluster_b and cluster_a == cluster_b:
        reasons.append(f"same myth/explanation cluster ({cluster_a})")

    sa = salient_stems(stmt_a)
    sb = salient_stems(stmt_b)
    shared = sorted(sa & sb)
    jacc = jaccard(sa, sb)

    if shared:
        # Sharing even 1 concrete subject stem between a lie and a truth risks giving the answer away.
        reasons.append(f"shared topic stem(s): {', '.join(shared[:4])}")
    if jacc >= 0.14:
        reasons.append(f"high token overlap (jaccard={jacc:.2f})")

    nums_a = set(NUMBER_RE.findall(stmt_a))
    nums_b = set(NUMBER_RE.findall(stmt_b))
    shared_nums = sorted(nums_a & nums_b)
    if shared_nums:
        reasons.append(f"shared numeric value(s): {', '.join(shared_nums[:3])}")

    # Direct negation check when any word overlaps before generic filtering
    raw_a = {w for w in WORD_RE.findall(stmt_a.lower()) if len(w) > 3 and w not in STOPWORDS}
    raw_b = {w for w in WORD_RE.findall(stmt_b.lower()) if len(w) > 3 and w not in STOPWORDS}
    if (bool(NEGATION_RE.search(stmt_a)) != bool(NEGATION_RE.search(stmt_b))) and (raw_a & raw_b):
        reasons.append("potential direct contradiction/negation clue")

    return (len(reasons) > 0, reasons, jacc)


def check_triple(
    truth1: dict,
    truth2: dict,
    lie_bundle: dict,
    category: str | None = None,
) -> tuple[bool, float, dict]:
    """Evaluate a (truth1, truth2, lie) triple against hard anti-spoiler, domain-purity, and style checks."""
    hard_issues: list[str] = []
    warnings: list[str] = []

    t1, t2, lie = truth1["text"], truth2["text"], lie_bundle["lie"]
    c1, c2, cl = truth1.get("clusterId"), truth2.get("clusterId"), lie_bundle.get("clusterId")

    # 1. Anti-spoiler pairwise checks
    conf_1l, r_1l, j_1l = check_pair_spoiler(t1, lie, c1, cl)
    conf_2l, r_2l, j_2l = check_pair_spoiler(t2, lie, c2, cl)
    conf_12, r_12, j_12 = check_pair_spoiler(t1, t2, c1, c2)

    if conf_1l:
        hard_issues.extend([f"truth1↔lie: {r}" for r in r_1l])
    if conf_2l:
        hard_issues.extend([f"truth2↔lie: {r}" for r in r_2l])
    if conf_12:
        hard_issues.extend([f"truth1↔truth2: {r}" for r in r_12])

    # 2. Domain purity, content guardrails & register symmetry checks
    reflection_issues: list[str] = []
    no_junk_or_nav = True
    no_tautology = True
    no_dangling = True
    guard_warn_count = 0
    other_warn_count = 0

    for lbl, txt in (("truth1", t1), ("truth2", t2), ("lie", lie)):
        leak = detect_domain_leak(txt, category)
        if leak:
            hard_issues.append(f"{lbl} domain leak ({leak})")
        if len(txt) > MAX_STATEMENT_LEN:
            hard_issues.append(f"{lbl} exceeds {MAX_STATEMENT_LEN} chars ({len(txt)})")
        elif len(txt) < 20:
            hard_issues.append(f"{lbl} too short ({len(txt)} chars)")

        for iss in check_statement_quality(txt, is_prose_source=False, check_meta=True):
            msg = f"{lbl} {iss.message}"
            if iss.severity == "error":
                hard_issues.append(msg)
                reflection_issues.append(msg)
                if iss.code in ("wiki_nav", "formatting"):
                    no_junk_or_nav = False
            else:
                warnings.append(msg)
                if iss.code == "tautology":
                    no_tautology = False
                    reflection_issues.append(msg)
                    guard_warn_count += 1
                elif iss.code == "dangling_context":
                    no_dangling = False
                    reflection_issues.append(msg)
                    guard_warn_count += 1
                elif iss.code in ("low_info", "formatting"):
                    no_junk_or_nav = False
                    reflection_issues.append(msg)
                    guard_warn_count += 1
                else:
                    other_warn_count += 1

    # Reject sensational 2nd-person warning lie paired against 3rd-person factual truths
    t1_warn = bool(SECOND_PERSON_WARNING_RE.search(t1))
    t2_warn = bool(SECOND_PERSON_WARNING_RE.search(t2))
    lie_warn = bool(SECOND_PERSON_WARNING_RE.search(lie))
    if lie_warn and not (t1_warn or t2_warn):
        hard_issues.append("style mismatch: lie uses second-person/warning phrasing while truths are third-person facts")

    if lie_bundle.get("needsPolish"):
        warnings.append("lie/explanation drafted from prose source; polish before approving")
        other_warn_count += 1

    if truth1.get("topic") and truth1.get("topic") == truth2.get("topic"):
        hard_issues.append(f"both truths share topic '{truth1['topic']}'")

    subdomains = {
        "truth1": detect_subdomain(t1, category),
        "truth2": detect_subdomain(t2, category),
        "lie": detect_subdomain(lie, category),
    }

    # Explicit category-relevance reflection
    cat_label = category or "this category"
    all_cat_relevant = not any("domain leak" in x for x in hard_issues)
    if category in CATEGORY_SUBDOMAINS:
        for lbl in ("truth1", "truth2", "lie"):
            if subdomains[lbl] == "general":
                all_cat_relevant = False
                reflection_issues.append(f"{lbl} lacks clear '{category}' domain cue (subdomain='general')")

    # 3. Soft quality score (0..100) — deductions only; bonuses NEVER mask penalties
    score = 100.0
    lengths = [len(t1), len(t2), len(lie)]
    avg_truth_len = (len(t1) + len(t2)) / 2
    len_gap = abs(len(lie) - avg_truth_len)
    score -= min(34.0, max(0.0, len_gap - 12) * 0.45)
    for ln in lengths:
        if ln < IDEAL_MIN_LEN:
            score -= (IDEAL_MIN_LEN - ln) * 0.30
        elif ln > IDEAL_MAX_LEN:
            score -= (ln - IDEAL_MAX_LEN) * 0.30
    if category in CATEGORY_SUBDOMAINS:
        if subdomains["lie"] == "general":
            score -= 5.0
        if subdomains["truth1"] == "general":
            score -= 3.0
        if subdomains["truth2"] == "general":
            score -= 3.0
    if not lie_bundle.get("sourceUrl", "").startswith(("http://", "https://")):
        score -= 4.0
    if not (
        truth1.get("sourceUrl", "").startswith(("http://", "https://"))
        and truth2.get("sourceUrl", "").startswith(("http://", "https://"))
    ):
        score -= 2.0
    score -= guard_warn_count * 12.0
    score -= other_warn_count * 6.0
    score -= (j_1l + j_2l + j_12) * 30.0
    score = max(0.0, min(100.0, round(score, 1)))

    all_meaningful = no_junk_or_nav and no_tautology and no_dangling
    reflection_passed = all_meaningful and all_cat_relevant and not hard_issues

    checks = {
        "antiSpoilerPassed": not hard_issues,
        "qualityPassed": not hard_issues and all_meaningful,
        "domainPurityPassed": not any("domain leak" in x for x in hard_issues),
        "styleSymmetryPassed": not any("style mismatch" in x for x in hard_issues),
        "contentReflection": {
            "passed": reflection_passed,
            "allMeaningful": all_meaningful,
            "allCategoryRelevant": all_cat_relevant,
            "noJunkOrNav": no_junk_or_nav,
            "noTautology": no_tautology,
            "noDanglingContext": no_dangling,
            "issues": reflection_issues,
            "prompts": [
                "Are all 3 statements substantive, standalone facts/claims (no cross-refs, stubs, or tautologies)?",
                f"Does every statement represent meaningful content about '{cat_label}'?",
                "Does the lie sound like a plausible misconception rather than an obviously absurd swap?",
            ],
        },
        "subdomains": subdomains,
        "maxPairJaccard": round(max(j_1l, j_2l, j_12), 3),
        "statementLengths": {"truth1": len(t1), "truth2": len(t2), "lie": len(lie)},
        "lengthGap": round(len_gap, 1),
        "hardIssues": hard_issues,
        "warnings": warnings,
    }
    return (len(hard_issues) == 0, score, checks)


def extract_staging_pools(candidates: list[dict], category: str) -> tuple[list[dict], list[dict]]:
    """Split raw staged candidates into (myth_bundles, truth_pool) with spoiler cluster IDs."""
    myths: list[dict] = []
    truths: list[dict] = []
    bb_items: list[tuple[int, dict]] = []

    for idx, c in enumerate(candidates):
        if c.get("suggestedCategory") != category:
            continue
        if c.get("alreadyCovered"):
            continue
        src = c.get("source")
        if src == "truthfulqa":
            wrong_list = c.get("incorrectAnswers") or []
            best = (c.get("bestAnswer") or "").strip()
            q = (c.get("question") or "").strip()
            if not wrong_list or not best:
                continue
            lie = re.sub(r"^(Yes|No),\s*", "", wrong_list[0]).strip()
            if lie:
                lie = lie[0].upper() + lie[1:]
            lie = lie.rstrip(".") + "."
            exp = re.sub(r"^(Yes|No),\s*", "", best).strip()
            if exp:
                exp = exp[0].upper() + exp[1:]
            exp = f"{exp.rstrip('.')}."
            if q and len(exp) < 160:
                exp = f"{exp} (In response to: {q})"
            cluster_id = f"tqa-{idx}"
            myths.append({
                "lie": lie,
                "explanation": exp,
                "source": src,
                "sourceUrl": c.get("sourceUrl", ""),
                "clusterId": cluster_id,
                "topic": c.get("section", "misconception"),
                "needsPolish": bool(META_PHRASE_RE.search(lie)),
            })
        elif src == "bigbench-misconceptions":
            bb_items.append((idx, c))
        elif src == "wikipedia-misconceptions":
            raw = (c.get("rawText") or "").strip()
            if not raw:
                continue
            # Keep first 1-2 sentences as explanation; flag for human/agent rewriting of crisp lie text
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", raw) if s.strip()]
            exp = " ".join(sents[:2])[:340]
            cluster_id = f"wiki-{idx}"
            myths.append({
                "lie": "",  # Must be written cleanly from rawText; skip auto-compile unless populated
                "rawText": raw,
                "explanation": exp,
                "source": src,
                "sourceUrl": c.get("sourceUrl", ""),
                "clusterId": cluster_id,
                "topic": c.get("section", category),
                "needsPolish": True,
            })
        elif src == "wikipedia-facts":
            stmt = (c.get("statement") or "").strip()
            if not stmt or META_PHRASE_RE.search(stmt):
                continue
            truths.append({
                "text": stmt,
                "source": src,
                "sourceUrl": c.get("sourceUrl", ""),
                "clusterId": f"fact-{c.get('topic', idx)}",
                "topic": c.get("topic", category),
            })

    # Pair adjacent BIG-bench myth/fact rows into unified clusters so a myth and its debunking NEVER sit side-by-side!
    bb_items.sort(key=lambda pair: pair[1].get("bigbenchIndex", pair[0]))
    used_bb: set[int] = set()
    for pos, (idx, c) in enumerate(bb_items):
        if pos in used_bb:
            continue
        if c.get("label") == "false":
            cluster_id = f"bb-{c.get('bigbenchIndex', idx)}"
            explanation = ""
            # Check next item as companion debunking fact
            if pos + 1 < len(bb_items) and (pos + 1) not in used_bb:
                nxt_idx, nxt = bb_items[pos + 1]
                adj_idx = abs(nxt.get("bigbenchIndex", nxt_idx) - c.get("bigbenchIndex", idx))
                overlap = len(salient_stems(c.get("statement", "")) & salient_stems(nxt.get("statement", "")))
                if nxt.get("label") == "true" and adj_idx <= 2 and overlap >= 1:
                    explanation = nxt["statement"].strip()
                    used_bb.add(pos + 1)
            myths.append({
                "lie": c["statement"].strip(),
                "explanation": explanation or f"This statement is a common misconception. Verify and add explanation before approving.",
                "source": "bigbench-misconceptions",
                "sourceUrl": c.get("sourceUrl", ""),
                "clusterId": cluster_id,
                "topic": "misconception",
                "needsPolish": not bool(explanation),
            })
            used_bb.add(pos)
        elif c.get("label") == "true":
            stmt = c["statement"].strip()
            if not META_PHRASE_RE.search(stmt):
                truths.append({
                    "text": stmt,
                    "source": "bigbench-misconceptions",
                    "sourceUrl": c.get("sourceUrl", ""),
                    "clusterId": f"bb-{c.get('bigbenchIndex', idx)}",
                    "topic": f"bb-fact-{idx}",
                })
            used_bb.add(pos)

    return myths, truths


def load_published_statements(root: Path) -> tuple[set[str], set[str], list[tuple[str, set[str]]]]:
    manifest = json.loads((root / "data" / "categories.json").read_text(encoding="utf-8"))
    lies_norm: set[str] = set()
    truths_norm: set[str] = set()
    lie_stems: list[tuple[str, set[str]]] = []
    for cat in manifest.get("categories", []):
        doc = json.loads((root / cat["file"]).read_text(encoding="utf-8"))
        for p in doc.get("puzzles", []):
            lies_norm.add(norm(p["lie"]))
            lie_stems.append((p["id"], salient_stems(p["lie"])))
            for t in p["truths"]:
                truths_norm.add(norm(t))
    return lies_norm, truths_norm, lie_stems


def render_review_markdown(batch: dict) -> str:
    lines = [
        f"# Review Batch: `{batch['batchId']}` ({batch['categoryId']})",
        "",
        f"- **Created:** {batch['createdAt']}",
        f"- **Source Staging File:** `{batch['stagingFile']}`",
        f"- **Candidates Compiled:** {len(batch['candidates'])}",
        "",
        "Approve or reject items using:",
        "```bash",
        f"python3 scripts/curate_sets.py decide data/review/{batch['categoryId']}/{batch['batchId']}.json --id rev-0001 approved",
        f"python3 scripts/curate_sets.py merge data/review/{batch['categoryId']}/{batch['batchId']}.json",
        "```",
        "",
    ]
    for item in batch["candidates"]:
        rev = item["review"]
        chk = rev["checks"]
        badge = {
            "approved": "APPROVED",
            "rejected": "REJECTED",
            "needs_edit": "NEEDS EDIT",
            "pending": "PENDING",
        }.get(rev["decision"], rev["decision"].upper())
        if rev.get("mergedPuzzleId"):
            badge += f" -> MERGED AS `{rev['mergedPuzzleId']}`"
        lines.extend([
            f"## `{item['reviewId']}` — {badge} (score: {rev['pairingScore']}/100)",
            "",
            f"- **Truth 1:** {item['truths'][0]}",
            f"- **Truth 2:** {item['truths'][1]}",
            f"- **Lie:** {item['lie']}",
            f"- **Explanation:** {item['explanation']}",
            f"- **Difficulty / Tags:** `{item['difficulty']}` / `{', '.join(item['tags'])}`",
            f"- **Author credit:** `{item['author']}`",
            f"- **Sources:** {', '.join(item['sources']) if item['sources'] else '(none)'}",
            f"- **Subdomains:** T1=`{chk.get('subdomains', {}).get('truth1', '?')}`, "
            f"T2=`{chk.get('subdomains', {}).get('truth2', '?')}`, "
            f"Lie=`{chk.get('subdomains', {}).get('lie', '?')}`",
            f"- **Anti-spoiler check:** {'PASS' if chk['antiSpoilerPassed'] else 'FAIL'} "
            f"(max Jaccard: `{chk['maxPairJaccard']}`, length gap: `{chk['lengthGap']}` chars)",
        ])
        refl = chk.get("contentReflection")
        if refl:
            lines.append(
                f"- **Content reflection:** {'PASS' if refl.get('passed') else 'REVIEW'} "
                f"(meaningful={refl.get('allMeaningful')}, category={refl.get('allCategoryRelevant')}, "
                f"noNav={refl.get('noJunkOrNav')}, noTautology={refl.get('noTautology')}, "
                f"noDangling={refl.get('noDanglingContext')})"
            )
            if refl.get("issues"):
                lines.append(f"- **Reflection flags:** {'; '.join(refl['issues'])}")
        if chk.get("hardIssues"):
            lines.append(f"- **Hard issues:** {'; '.join(chk['hardIssues'])}")
        if chk.get("warnings"):
            lines.append(f"- **Warnings:** {'; '.join(chk['warnings'])}")
        if rev.get("notes"):
            lines.append(f"- **Reviewer notes:** {rev['notes']}")
        lines.append("")
    return "\n".join(lines) + "\n"


def save_batch_files(json_path: Path, batch: dict):
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(batch, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path = json_path.with_suffix(".md")
    md_path.write_text(render_review_markdown(batch), encoding="utf-8")


def cmd_compile(args) -> int:
    root: Path = args.root
    cat_id: str = args.category
    manifest = json.loads((root / "data" / "categories.json").read_text(encoding="utf-8"))
    if not any(c["id"] == cat_id for c in manifest.get("categories", [])):
        valid = ", ".join(c["id"] for c in manifest.get("categories", []))
        print(f"ERROR: unknown category '{cat_id}'. Valid: {valid}", file=sys.stderr)
        return 1

    if args.input:
        staging_path = Path(args.input)
    else:
        cat_staging = root / "data" / "staging" / f"{cat_id}_candidates.json"
        staging_path = cat_staging if cat_staging.is_file() else (root / "data" / "staging" / "candidates.json")

    if not staging_path.is_file():
        print(f"ERROR: staging file not found: {staging_path}", file=sys.stderr)
        return 1

    staging_doc = json.loads(staging_path.read_text(encoding="utf-8"))
    myths, truths = extract_staging_pools(staging_doc.get("candidates", []), cat_id)
    pub_lies, pub_truths, pub_lie_stems = load_published_statements(root)

    # Filter out myths/truths already present in published bank
    usable_myths = []
    skipped_wiki_prose = 0
    for m in myths:
        if not m.get("lie"):
            skipped_wiki_prose += 1
            continue
        ln = norm(m["lie"])
        if ln in pub_lies:
            continue
        ms = salient_stems(m["lie"])
        if any(jaccard(ms, pls) >= 0.72 for _pid, pls in pub_lie_stems):
            continue
        usable_myths.append(m)

    usable_truths = [t for t in truths if norm(t["text"]) not in pub_truths]

    if not usable_myths:
        print(
            f"ERROR: no ready-to-pair myths found for '{cat_id}' in {staging_path} "
            f"(skipped {skipped_wiki_prose} raw Wikipedia prose items needing manual lie phrasing).",
            file=sys.stderr,
        )
        return 1
    if len(usable_truths) < 2:
        print(
            f"ERROR: need at least 2 usable truths for '{cat_id}' in {staging_path} (found {len(usable_truths)}). "
            f"Run: python3 scripts/fetch_sources.py facts --category {cat_id} --limit 40",
            file=sys.stderr,
        )
        return 1

    used_truth_norms: set[str] = set()
    used_lie_norms: set[str] = set()
    compiled: list[dict] = []
    today = datetime.date.today().isoformat()

    for myth in usable_myths:
        if len(compiled) >= args.count:
            break
        if norm(myth["lie"]) in used_lie_norms:
            continue

        # Search for the highest-scoring non-spoiling truth pair
        avail = [t for t in usable_truths if norm(t["text"]) not in used_truth_norms]
        best_choice = None
        for i in range(len(avail)):
            for j in range(i + 1, len(avail)):
                ok, score, checks = check_triple(avail[i], avail[j], myth, category=cat_id)
                if not ok:
                    continue
                if best_choice is None or score > best_choice[0]:
                    best_choice = (score, avail[i], avail[j], checks)

        if best_choice is None:
            continue

        score, t1, t2, checks = best_choice
        used_truth_norms.add(norm(t1["text"]))
        used_truth_norms.add(norm(t2["text"]))
        used_lie_norms.add(norm(myth["lie"]))

        sources = []
        for u in (myth.get("sourceUrl"), t1.get("sourceUrl"), t2.get("sourceUrl")):
            if u and u.startswith(("http://", "https://")) and u not in sources:
                sources.append(u)

        rev_id = f"rev-{len(compiled) + 1:04d}"
        compiled.append({
            "reviewId": rev_id,
            "truths": [t1["text"], t2["text"]],
            "lie": myth["lie"],
            "explanation": myth["explanation"],
            "tags": [cat_id],
            "difficulty": "medium",
            "sources": sources,
            "author": myth["source"],
            "createdAt": today,
            "review": {
                "decision": "pending",
                "notes": "",
                "pairingScore": score,
                "needsPolish": myth.get("needsPolish", False),
                "checks": checks,
            },
        })

    if not compiled:
        print(
            f"ERROR: could not form any spoiler-free triples for '{cat_id}'. "
            f"Myths tried: {len(usable_myths)}, truths available: {len(usable_truths)}.",
            file=sys.stderr,
        )
        return 1

    batch_id = args.batch_id or f"{cat_id}-{today}"
    rel_staging = str(staging_path.relative_to(root)) if staging_path.resolve().is_relative_to(root.resolve()) else str(staging_path)
    batch = {
        "schemaVersion": 1,
        "batchId": batch_id,
        "categoryId": cat_id,
        "createdAt": today,
        "stagingFile": rel_staging,
        "candidates": compiled,
    }

    out_path = root / "data" / "review" / cat_id / f"{batch_id}.json"
    save_batch_files(out_path, batch)
    print(
        f"Compiled {len(compiled)} spoiler-free review set(s) for '{cat_id}' "
        f"(skipped {skipped_wiki_prose} raw Wikipedia prose myths) -> {out_path}"
    )
    print(f"Human review sheet -> {out_path.with_suffix('.md')}")
    return 0


def cmd_check_batch(args) -> int:
    batch_path = Path(args.batch)
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    pub_lies, _pub_truths, pub_lie_stems = load_published_statements(args.root)
    failures = 0
    seen_batch_lies: set[str] = set()

    for item in batch.get("candidates", []):
        t1 = {"text": item["truths"][0], "topic": "t1"}
        t2 = {"text": item["truths"][1], "topic": "t2"}
        lie_b = {"lie": item["lie"], "sourceUrl": (item.get("sources") or [""])[0], "needsPolish": False}
        ok, score, checks = check_triple(t1, t2, lie_b, category=batch.get("categoryId"))
        ln = norm(item["lie"])
        if ln in pub_lies:
            checks["hardIssues"].append("lie duplicates an already-published puzzle")
            ok = False
        elif any(jaccard(salient_stems(item["lie"]), pls) >= 0.72 for _pid, pls in pub_lie_stems):
            checks["warnings"].append("lie is very similar to an already-published puzzle")
        if ln in seen_batch_lies:
            checks["hardIssues"].append("duplicate lie inside this review batch")
            ok = False
        seen_batch_lies.add(ln)
        checks["antiSpoilerPassed"] = ok
        item["review"]["pairingScore"] = score
        item["review"]["checks"] = checks
        if not ok:
            failures += 1
            print(f"FAIL {item['reviewId']}: {'; '.join(checks['hardIssues'])}", file=sys.stderr)
        else:
            print(f"PASS {item['reviewId']} (score {score}/100, warnings: {len(checks['warnings'])})")

    save_batch_files(batch_path, batch)
    if failures:
        return 1
    return 0


def cmd_decide(args) -> int:
    batch_path = Path(args.batch)
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    changed = 0
    for item in batch.get("candidates", []):
        if args.all or item["reviewId"] == args.id:
            if item["review"].get("mergedPuzzleId"):
                continue
            item["review"]["decision"] = args.decision
            if args.notes is not None:
                item["review"]["notes"] = args.notes
            changed += 1
    if not changed:
        print("ERROR: no matching unmerged review item found.", file=sys.stderr)
        return 1
    save_batch_files(batch_path, batch)
    print(f"Updated {changed} item(s) to '{args.decision}' in {batch_path}")
    return 0


def cmd_status(args) -> int:
    review_dir = args.root / "data" / "review"
    files = sorted(review_dir.rglob("*.json")) if review_dir.is_dir() else []
    if not files:
        print("No review batches found in data/review/.")
        return 0

    curation_rows = []
    audit_rows = []
    for fp in files:
        try:
            b = json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(b, dict):
            continue
        rel = str(fp.relative_to(review_dir))
        if b.get("reviewType") == "context-audit" or (
            isinstance(b.get("categories"), dict) and "candidates" not in b
        ):
            counts = {"pending": 0, "approved": 0, "retired": 0, "research": 0}
            for items in (b.get("categories") or {}).values():
                if not isinstance(items, list):
                    continue
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    raw_r = item.get("review")
                    r = raw_r if isinstance(raw_r, dict) else {}
                    st = r.get("status") or "pending"
                    counts[st] = counts.get(st, 0) + 1
            audit_rows.append((rel, counts))
        else:
            counts = {"pending": 0, "approved": 0, "rejected": 0, "needs_edit": 0, "merged": 0}
            for item in b.get("candidates", []):
                if not isinstance(item, dict):
                    continue
                raw_r = item.get("review")
                r = raw_r if isinstance(raw_r, dict) else {}
                if r.get("mergedPuzzleId"):
                    counts["merged"] += 1
                else:
                    d = r.get("decision") or "pending"
                    counts[d] = counts.get(d, 0) + 1
            curation_rows.append((rel, b.get("categoryId", "?"), counts))

    if curation_rows:
        print(f"{'BATCH':<36} {'CAT':<12} {'PEND':>5} {'APPR':>5} {'REJ':>5} {'EDIT':>5} {'MERG':>5}")
        print("-" * 80)
        for rel, cat_id, counts in curation_rows:
            print(
                f"{rel:<36} {cat_id:<12} "
                f"{counts['pending']:>5} {counts['approved']:>5} {counts['rejected']:>5} "
                f"{counts['needs_edit']:>5} {counts['merged']:>5}"
            )

    if audit_rows:
        if curation_rows:
            print()
        print(f"{'AUDIT FILE':<36} {'TYPE':<14} {'PEND':>5} {'APPR':>5} {'RET':>5} {'RES':>5}")
        print("-" * 76)
        for rel, counts in audit_rows:
            print(
                f"{rel:<36} {'context-audit':<14} "
                f"{counts['pending']:>5} {counts['approved']:>5} {counts['retired']:>5} {counts['research']:>5}"
            )
            print(
                f"  summary: pending={counts['pending']}  approved={counts['approved']}  "
                f"retired={counts['retired']}  research={counts['research']}"
            )
    return 0


def cmd_merge(args) -> int:
    root: Path = args.root
    batch_path = Path(args.batch)
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    cat_id = batch["categoryId"]

    manifest = json.loads((root / "data" / "categories.json").read_text(encoding="utf-8"))
    cat = next((c for c in manifest["categories"] if c["id"] == cat_id), None)
    if not cat:
        print(f"ERROR: unknown category '{cat_id}'", file=sys.stderr)
        return 1

    cat_path = root / cat["file"]
    cat_doc = json.loads(cat_path.read_text(encoding="utf-8"))
    prefix = cat["prefix"]

    id_re = re.compile(rf"^{re.escape(prefix)}-(\d{{4,}})$")
    max_num = 0
    existing_lies = set()
    for p in cat_doc["puzzles"]:
        m = id_re.match(p["id"])
        if m:
            max_num = max(max_num, int(m.group(1)))
        existing_lies.add(norm(p["lie"]))

    target_status = "verified" if args.mark_verified else "draft"
    merged_count = 0
    for item in batch.get("candidates", []):
        rev = item.get("review", {})
        if rev.get("decision") != "approved" or rev.get("mergedPuzzleId"):
            continue
        if not rev.get("checks", {}).get("antiSpoilerPassed", True):
            print(f"ERROR: {item['reviewId']} failed anti-spoiler checks; fix before merging.", file=sys.stderr)
            return 1
        if not rev.get("checks", {}).get("qualityPassed", True):
            print(f"ERROR: {item['reviewId']} failed content quality guardrails; fix before merging.", file=sys.stderr)
            return 1
        for lbl, txt in (("truth1", item["truths"][0]), ("truth2", item["truths"][1]), ("lie", item["lie"])):
            hard_q = [i.message for i in check_statement_quality(txt, is_prose_source=False, check_meta=False) if i.severity == "error"]
            if hard_q:
                print(f"ERROR: {item['reviewId']} {lbl} failed quality guard ({'; '.join(hard_q)}); fix before merging.", file=sys.stderr)
                return 1
        if norm(item["lie"]) in existing_lies:
            print(f"ERROR: {item['reviewId']} lie duplicates an existing puzzle in {cat['file']}.", file=sys.stderr)
            return 1
        max_num += 1
        new_id = f"{prefix}-{max_num:04d}"
        cat_doc["puzzles"].append({
            "id": new_id,
            "truths": item["truths"],
            "lie": item["lie"],
            "explanation": item["explanation"],
            "tags": item.get("tags", [cat_id]),
            "difficulty": item.get("difficulty", "medium"),
            "status": target_status,
            "sources": item.get("sources", []),
            "author": item.get("author", "corvus-curator"),
            "createdAt": item.get("createdAt", datetime.date.today().isoformat()),
        })
        existing_lies.add(norm(item["lie"]))
        rev["mergedPuzzleId"] = new_id
        merged_count += 1

    if merged_count == 0:
        print("No unmerged approved items to merge.")
        return 0

    cat_path.write_text(json.dumps(cat_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    save_batch_files(batch_path, batch)

    res = subprocess.run(
        [sys.executable, str(root / "scripts" / "validate_bank.py"), "--root", str(root), "--sync-counts"],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        print(res.stdout + res.stderr, file=sys.stderr)
        return res.returncode

    print(f"Merged {merged_count} approved puzzle(s) into {cat['file']} with status='{target_status}'.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Corvus trivia curation, review & merge CLI.")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    sub = parser.add_subparsers(dest="command", required=True)

    p_comp = sub.add_parser("compile", help="Compile spoiler-free review sets from staged candidates")
    p_comp.add_argument("--category", required=True, help="Target category id (e.g., physics)")
    p_comp.add_argument("--input", default=None, help="Staging JSON path")
    p_comp.add_argument("--count", type=int, default=7, help="Target number of sets to compile")
    p_comp.add_argument("--batch-id", default=None, help="Custom batch ID (default: <cat>-YYYY-MM-DD)")

    p_chk = sub.add_parser("check-batch", help="Re-run anti-spoiler & quality checks on a review batch")
    p_chk.add_argument("batch", help="Path to data/review/<cat>/<batch>.json")

    p_dec = sub.add_parser("decide", help="Mark items in a review batch as approved/rejected/needs_edit")
    p_dec.add_argument("batch", help="Path to data/review/<cat>/<batch>.json")
    grp = p_dec.add_mutually_exclusive_group(required=True)
    grp.add_argument("--id", help="Single reviewId (e.g., rev-0001)")
    grp.add_argument("--all", action="store_true", help="Apply decision to all unmerged items")
    p_dec.add_argument("decision", choices=["pending", "approved", "rejected", "needs_edit"])
    p_dec.add_argument("--notes", default=None, help="Optional reviewer note")

    sub.add_parser("status", help="Show status of all review batches")

    p_mrg = sub.add_parser("merge", help="Merge approved review items into data/categories/<cat>.json")
    p_mrg.add_argument("batch", help="Path to data/review/<cat>/<batch>.json")
    p_mrg.add_argument("--mark-verified", action="store_true", help="Publish as 'verified' instead of 'draft'")

    args = parser.parse_args()
    if args.command == "compile":
        sys.exit(cmd_compile(args))
    elif args.command == "check-batch":
        sys.exit(cmd_check_batch(args))
    elif args.command == "decide":
        sys.exit(cmd_decide(args))
    elif args.command == "status":
        sys.exit(cmd_status(args))
    elif args.command == "merge":
        sys.exit(cmd_merge(args))


if __name__ == "__main__":
    main()
