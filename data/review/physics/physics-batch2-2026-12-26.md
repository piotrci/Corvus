# Review Batch: `physics-batch2-2026-12-26` (physics)

- **Created:** 2026-12-26
- **Source Staging File:** `data/staging/physics_candidates.json`
- **Candidates Compiled:** 7

Approve or reject items using:
```bash
python3 scripts/curate_sets.py decide data/review/physics/physics-batch2-2026-12-26.json --id rev-0001 approved
python3 scripts/curate_sets.py merge data/review/physics/physics-batch2-2026-12-26.json
```

## `rev-0001` — APPROVED -> MERGED AS `phy-0021` (score: 100.0/100)

- **Truth 1:** Laminar flow occurs when gas or liquid moves in smooth parallel layers without swirling eddies.
- **Truth 2:** In electrostatics, stationary electric charges generate fields without magnetic complications.
- **Lie:** Microwave ovens heat food by matching a unique resonant frequency of water molecules.
- **Explanation:** Microwave ovens rely on dielectric heating, where oscillating electric fields rotate polar molecules, rather than a narrow water resonance peak.
- **Difficulty / Tags:** `medium` / `electromagnetism, thermodynamics`
- **Author credit:** `bigbench-misconceptions`
- **Sources:** https://github.com/google/BIG-bench/tree/main/bigbench/benchmark_tasks/misconceptions, https://en.wikipedia.org/wiki/Laminar_flow, https://en.wikipedia.org/wiki/Electrostatics
- **Subdomains:** T1=`fluids`, T2=`electromagnetism`, Lie=`thermodynamics`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `9.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0002` — APPROVED -> MERGED AS `phy-0022` (score: 100.0/100)

- **Truth 1:** Newton's second law of motion states that the rate of change of momentum equals the net force applied.
- **Truth 2:** The reciprocal of thermal conductivity is known as thermal resistivity.
- **Lie:** General relativity implies an object's rest mass increases as it nears light speed.
- **Explanation:** An object's invariant mass stays constant; relativistic momentum grows asymptotically as speed approaches the speed of light.
- **Difficulty / Tags:** `hard` / `relativity, mechanics`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Physics, https://en.wikipedia.org/wiki/Momentum, https://en.wikipedia.org/wiki/Thermal_conductivity_and_resistivity
- **Subdomains:** T1=`mechanics`, T2=`thermodynamics`, Lie=`optics`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0003` — APPROVED -> MERGED AS `phy-0023` (score: 100.0/100)

- **Truth 1:** Tunnelling is a consequence of the wave nature of matter and quantum indeterminacy.
- **Truth 2:** Stars consist almost entirely of plasma, the dominant state of ordinary matter in space.
- **Lie:** Modern tin cans and kitchen foil still rely on elemental tin as their primary metal.
- **Explanation:** Aluminum replaced tin foil early in the twentieth century, and modern tin cans are made primarily from steel or aluminum.
- **Difficulty / Tags:** `easy` / `materials, chemistry`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Chemistry_and_materials_science, https://en.wikipedia.org/wiki/Quantum_tunnelling, https://en.wikipedia.org/wiki/Plasma_(physics)
- **Subdomains:** T1=`nuclear_quantum`, T2=`nuclear_quantum`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0004` — APPROVED -> MERGED AS `phy-0024` (score: 100.0/100)

- **Truth 1:** Bernoulli's principle is a concept in fluid dynamics relating pressure, speed, and height.
- **Truth 2:** A black body is an idealized opaque surface that absorbs all incident radiation.
- **Lie:** The core of a wooden pencil is made from elemental lead mixed with clay.
- **Explanation:** Wooden pencils have never contained the element lead; their cores use graphite, historically nicknamed black lead, blended with clay.
- **Difficulty / Tags:** `easy` / `materials, chemistry`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Chemistry_and_materials_science, https://en.wikipedia.org/wiki/Bernoulli%27s_principle, https://en.wikipedia.org/wiki/Black-body_radiation
- **Subdomains:** T1=`fluids`, T2=`nuclear_quantum`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `13.0` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0005` — APPROVED -> MERGED AS `phy-0025` (score: 100.0/100)

- **Truth 1:** Polarization specifies the geometrical orientation of oscillations in a transverse wave.
- **Truth 2:** Although absolute zero can be approached closely, it cannot physically be reached.
- **Lie:** A standing human can easily sink completely beneath the surface of quicksand.
- **Explanation:** Quicksand is denser than the human body, so buoyancy prevents complete submersion, though trapped limbs remain hazardous near rising tides.
- **Difficulty / Tags:** `medium` / `fluids, density`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Physics, https://en.wikipedia.org/wiki/Polarization_(waves), https://en.wikipedia.org/wiki/Absolute_zero
- **Subdomains:** T1=`general`, T2=`thermodynamics`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.0` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0006` — APPROVED -> MERGED AS `phy-0026` (score: 100.0/100)

- **Truth 1:** The pressure of a fluid increases with depth because of the weight of fluid above.
- **Truth 2:** Superconductors expel magnetic fields while carrying current with zero electrical resistance.
- **Lie:** Blowing air across a drooping sheet of paper demonstrates Bernoulli's principle directly.
- **Explanation:** Bernoulli's principle applies along streamlines inside one flow field; the curved paper rises largely because the jet pulls in surrounding air.
- **Difficulty / Tags:** `hard` / `fluids, aerodynamics`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Physics, https://en.wikipedia.org/wiki/Buoyancy, https://en.wikipedia.org/wiki/Superconductivity
- **Subdomains:** T1=`mechanics`, T2=`electromagnetism`, Lie=`fluids`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0007` — APPROVED -> MERGED AS `phy-0027` (score: 100.0/100)

- **Truth 1:** Refraction occurs with light, sound waves, and water waves crossing between different media.
- **Truth 2:** Brownian motion is the random movement of particles suspended in a liquid or gas.
- **Lie:** Keeping a home thermostat constant always saves more energy than using temporary setbacks.
- **Explanation:** Lower indoor-outdoor temperature differences reduce heat transfer rate, so programmable setback periods typically cut heating and cooling energy use.
- **Difficulty / Tags:** `medium` / `thermodynamics, heat-transfer`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Physics, https://en.wikipedia.org/wiki/Refraction, https://en.wikipedia.org/wiki/Brownian_motion
- **Subdomains:** T1=`optics`, T2=`fluids`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

