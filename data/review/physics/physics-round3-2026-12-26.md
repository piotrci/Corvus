# Review Batch: `physics-round3-2026-12-26` (physics)

- **Created:** 2026-12-26
- **Source Staging File:** `data/staging/physics_candidates.json`
- **Candidates Compiled:** 3

Approve or reject items using:
```bash
python3 scripts/curate_sets.py decide data/review/physics/physics-round3-2026-12-26.json --id rev-0001 approved
python3 scripts/curate_sets.py merge data/review/physics/physics-round3-2026-12-26.json
```

## `rev-0001` — APPROVED -> MERGED AS `phy-0028` (score: 99.8/100)

- **Truth 1:** The Kelvin and Rankine temperature scales set their zero points at absolute zero by definition.
- **Truth 2:** Newton's second law of motion states that the rate of change of a body's momentum is equal to the net force acting on it.
- **Lie:** Gyroscopic forces are strictly required for a moving bicycle to balance upright.
- **Explanation:** Experiments with counter-rotating wheels show neither gyroscopic forces nor geometric trail are strictly necessary for a bicycle's self-stability.
- **Difficulty / Tags:** `hard` / `mechanics, stability`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Physics, https://en.wikipedia.org/wiki/Absolute_zero, https://en.wikipedia.org/wiki/Momentum
- **Subdomains:** T1=`thermodynamics`, T2=`mechanics`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `28.0` chars)
- **Reviewer notes:** Auto-approved (score 99.8/100 > 95)

## `rev-0002` — APPROVED -> MERGED AS `phy-0029` (score: 99.0/100)

- **Truth 1:** The relation is specified by the Einstein field equations, a system of second-order partial differential equations.
- **Truth 2:** For other approximations of c, valid for various units and size scales see the infobox.
- **Lie:** Pink Himalayan salt contains dramatically lower sodium than ordinary table salt.
- **Explanation:** Himalayan salt consists almost entirely of sodium chloride and contains essentially the same sodium level by weight as standard table salt.
- **Difficulty / Tags:** `easy` / `chemistry, materials`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Chemistry_and_materials_science, https://en.wikipedia.org/wiki/General_relativity, https://en.wikipedia.org/wiki/Speed_of_light
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `21.0` chars)
- **Reviewer notes:** Auto-approved (score 99.0/100 > 95)

## `rev-0003` — APPROVED -> MERGED AS `phy-0030` (score: 93.7/100)

- **Truth 1:** A laser is a device that emits light through a process of optical amplification based on the stimulated emission of electromagnetic radiation.
- **Truth 2:** Thermodynamics governs how heat, work, temperature, and energy transform across physical systems.
- **Lie:** Swimming pools commonly use a special dye that turns bright blue around urine.
- **Explanation:** No chemical indicator dye exists that safely detects urine in swimming pool water; the story is an urban legend meant to discourage pool misuse.
- **Difficulty / Tags:** `easy` / `chemistry, fluids`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Chemistry_and_materials_science, https://en.wikipedia.org/wiki/Laser, https://en.wikipedia.org/wiki/Thermodynamics
- **Subdomains:** T1=`optics`, T2=`thermodynamics`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `41.5` chars)
- **Reviewer notes:** Approved by user

