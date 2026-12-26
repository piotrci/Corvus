# Review Batch: `space-round3-2026-12-26` (space)

- **Created:** 2026-12-26
- **Source Staging File:** `data/staging/space_candidates.json`
- **Candidates Compiled:** 2

Approve or reject items using:
```bash
python3 scripts/curate_sets.py decide data/review/space/space-round3-2026-12-26.json --id rev-0001 approved
python3 scripts/curate_sets.py merge data/review/space/space-round3-2026-12-26.json
```

## `rev-0001` — APPROVED -> MERGED AS `spa-0022` (score: 100.0/100)

- **Truth 1:** Like the asteroid belt, it consists mainly of small bodies or remnants from when the Solar System formed.
- **Truth 2:** Real-time distance and velocity data are provided by NASA and JPL.
- **Lie:** Planetary alignments measurably govern individual human fates and personalities.
- **Explanation:** Controlled scientific tests repeatedly find no evidence that celestial body positions exert explanatory power over human destiny or personality.
- **Difficulty / Tags:** `easy` / `astronomy, science`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Astronomy_and_spaceflight, https://en.wikipedia.org/wiki/Kuiper_belt, https://en.wikipedia.org/wiki/Voyager_1
- **Subdomains:** T1=`stars_galaxies`, T2=`exploration`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0002` — APPROVED -> MERGED AS `spa-0023` (score: 100.0/100)

- **Truth 1:** Mercury is the first planet from the Sun and the smallest in the Solar System.
- **Truth 2:** Europa is an icy moon, and, of the three icy Galilean moons, the closest orbiting Jupiter.
- **Lie:** A black hole exerts far stronger distant gravity than an ordinary star of equal mass.
- **Explanation:** At distances outside the event horizon, a black hole's gravitational pull matches that of any other object possessing the exact same mass.
- **Difficulty / Tags:** `hard` / `gravity, black-holes`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Astronomy_and_spaceflight, https://en.wikipedia.org/wiki/Mercury_(planet), https://en.wikipedia.org/wiki/Europa_(moon)
- **Subdomains:** T1=`planets_moons`, T2=`planets_moons`, Lie=`stars_galaxies`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

