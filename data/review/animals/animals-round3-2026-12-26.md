# Review Batch: `animals-round3-2026-12-26` (animals)

- **Created:** 2026-12-26
- **Source Staging File:** `data/staging/animals_candidates.json`
- **Candidates Compiled:** 20

Approve or reject items using:
```bash
python3 scripts/curate_sets.py decide data/review/animals/animals-round3-2026-12-26.json --id rev-0001 approved
python3 scripts/curate_sets.py merge data/review/animals/animals-round3-2026-12-26.json
```

## `rev-0001` — APPROVED -> MERGED AS `ani-0040` (score: 98.0/100)

- **Truth 1:** The blue whale's long and slender body can be of various shades of greyish-blue on its upper surface and somewhat lighter underneath.
- **Truth 2:** Cuttlefish, or cuttles, are marine molluscs of the family Sepiidae.
- **Lie:** Tomato juice chemically neutralizes the foul smell of a skunk spray.
- **Explanation:** Tomato juice merely triggers olfactory fatigue so you stop noticing the odor; effective deodorizing requires breaking down thiols chemically.
- **Difficulty / Tags:** `easy` / `mammals, chemistry`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Mammals, https://en.wikipedia.org/wiki/Blue_whale, https://en.wikipedia.org/wiki/Cuttlefish
- **Subdomains:** T1=`mammals`, T2=`marine`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `32.0` chars)

## `rev-0002` — APPROVED -> MERGED AS `ani-0025` (score: 100.0/100)

- **Truth 1:** The largest extant population lives within the Komodo National Park in Eastern Indonesia.
- **Truth 2:** A raven is any of several large-bodied passerine bird species in the genus Corvus.
- **Lie:** Wolves howl specifically toward the Moon's changing phases at night.
- **Explanation:** Wolves howl to rally pack mates, mark territory, or raise alarms; lunar phases have no documented effect on their vocalizations.
- **Difficulty / Tags:** `easy` / `mammals, behavior`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Mammals, https://en.wikipedia.org/wiki/Komodo_dragon, https://en.wikipedia.org/wiki/Raven
- **Subdomains:** T1=`reptiles_amphibians`, T2=`birds`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `17.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0003` — APPROVED -> MERGED AS `ani-0041` (score: 98.0/100)

- **Truth 1:** The capybara is a highly social species that usually lives in groups of 10–20 individuals, but can be found in groups as large as 100.
- **Truth 2:** The sea otter inhabits nearshore environments, where it dives to the sea floor to forage.
- **Lie:** Uncooked wedding rice swells inside birds' stomachs and makes them explode.
- **Explanation:** Birds digest grains safely and expel gas normally; many wild birds even consume rice grains as a regular staple food.
- **Difficulty / Tags:** `easy` / `birds, diet`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Birds, https://en.wikipedia.org/wiki/Capybara, https://en.wikipedia.org/wiki/Sea_otter
- **Subdomains:** T1=`mammals`, T2=`mammals`, Lie=`birds`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `36.5` chars)

## `rev-0004` — APPROVED -> MERGED AS `ani-0042` (score: 99.1/100)

- **Truth 1:** The order consists of some 300 species and is grouped within the class Cephalopoda with squids, cuttlefish, and nautiloids.
- **Truth 2:** The one extant family, the Manidae, has three genera: Manis, Phataginus, and Smutsia.
- **Lie:** A duck's quack is acoustically incapable of producing an audible echo.
- **Explanation:** A duck's quack does echo just like other sounds, though its soft rolling contour can make the reflection harder for listeners to distinguish.
- **Difficulty / Tags:** `easy` / `birds, acoustics`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Birds, https://en.wikipedia.org/wiki/Octopus, https://en.wikipedia.org/wiki/Pangolin
- **Subdomains:** T1=`marine`, T2=`general`, Lie=`birds`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `34.0` chars)

## `rev-0005` — APPROVED -> MERGED AS `ani-0026` (score: 100.0/100)

- **Truth 1:** The unusual appearance of this egg-laying, duck-billed, beaver-tailed mammal at first baffled European naturalists.
- **Truth 2:** The cheetah has tawny to creamy white or pale buff fur which is marked with evenly spaced, solid black spots.
- **Lie:** Despite their modern reputation, extinct dodos possessed remarkably low bird intelligence.
- **Explanation:** As large island pigeons in Columbidae, dodos likely had typical or above-average avian brain size; tameness toward humans led to their demise.
- **Difficulty / Tags:** `medium` / `birds, extinction`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Birds, https://en.wikipedia.org/wiki/Platypus, https://en.wikipedia.org/wiki/Cheetah
- **Subdomains:** T1=`mammals`, T2=`mammals`, Lie=`birds`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `22.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0006` — APPROVED -> MERGED AS `ani-0027` (score: 100.0/100)

- **Truth 1:** A lyrebird is either of two species of ground-dwelling Australian birds that compose the genus Menura, and the family Menuridae.
- **Truth 2:** A large, crow-sized falcon, it has a blue-grey back, barred white underparts and a black head.
- **Lie:** European settlers hunted the dodo to extinction mainly because its meat tasted delicious.
- **Explanation:** Historical accounts repeatedly described dodo flesh as tough and unpleasant; introduced predators like pigs, rats, and dogs drove its extinction.
- **Difficulty / Tags:** `medium` / `birds, extinction`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Birds, https://en.wikipedia.org/wiki/Lyrebird, https://en.wikipedia.org/wiki/Peregrine_falcon
- **Subdomains:** T1=`birds`, T2=`birds`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `22.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0007` — APPROVED -> MERGED AS `ani-0043` (score: 98.2/100)

- **Truth 1:** The narwhal is a stocky cetacean with a relatively blunt snout, a large melon, and a shallow ridge in place of a dorsal fin.
- **Truth 2:** Hummingbirds are birds native to the Americas and comprise the biological family Trochilidae.
- **Lie:** Piranhas are strict carnivores that school solely to swarm and devour humans.
- **Explanation:** Piranhas are omnivorous, school primarily for defense against larger predators, and rarely bite humans in the wild.
- **Difficulty / Tags:** `easy` / `fish, behavior`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Other_vertebrates, https://en.wikipedia.org/wiki/Narwhal, https://en.wikipedia.org/wiki/Hummingbird
- **Subdomains:** T1=`mammals`, T2=`birds`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `31.5` chars)

## `rev-0008` — APPROVED -> MERGED AS `ani-0028` (score: 100.0/100)

- **Truth 1:** Axolotls originally inhabited a system of interconnected wetlands and lakes in the highlands of Mexico.
- **Truth 2:** All living species are in the suborder Unipeltata, which arose around 250 million years ago.
- **Lie:** Sharks are biologically immune to developing cancer throughout their lifetimes.
- **Explanation:** Sharks do develop tumors and cancers; the immunity myth was popularized by a 1992 book promoting shark-cartilage supplements.
- **Difficulty / Tags:** `easy` / `fish, marine`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Other_vertebrates, https://en.wikipedia.org/wiki/Axolotl, https://en.wikipedia.org/wiki/Mantis_shrimp
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `18.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0009` — APPROVED -> MERGED AS `ani-0029` (score: 100.0/100)

- **Truth 1:** Heat from the reaction brings the mixture to near the boiling point of water and produces gas that drives the ejection.
- **Truth 2:** The family is small, consisting of ten species in two genera, Toxotes and Protoxotes.
- **Lie:** Snakes are completely deaf and can only detect ground vibrations through their bellies.
- **Explanation:** Snakes possess functional inner ears and can hear airborne low-frequency sounds, even though they lack external ear openings.
- **Difficulty / Tags:** `medium` / `reptiles, senses`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Other_vertebrates, https://en.wikipedia.org/wiki/Bombardier_beetle, https://en.wikipedia.org/wiki/Archerfish
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `15.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0010` — APPROVED -> MERGED AS `ani-0030` (score: 100.0/100)

- **Truth 1:** Albatrosses depend on cold water currents for their foraging and nesting grounds.
- **Truth 2:** In 1776, Italian biologist Lazzaro Spallanzani named tardigrades Tardigrada, meaning slow walkers.
- **Lie:** Classical aerodynamics proves that bumblebees should be physically unable to fly.
- **Explanation:** Insect flight uses unsteady vortex aerodynamics that physicists understand well; the myth stemmed from an informal napkin calculation.
- **Difficulty / Tags:** `easy` / `insects, aerodynamics`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Invertebrates, https://en.wikipedia.org/wiki/Albatross, https://en.wikipedia.org/wiki/Tardigrade
- **Subdomains:** T1=`general`, T2=`general`, Lie=`insects_arachnids`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `8.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0011` — APPROVED -> MERGED AS `ani-0031` (score: 100.0/100)

- **Truth 1:** The shark's eyes are placed one on each end of this T-shaped structure, with their small mouths directly centered and underneath.
- **Truth 2:** Kiwi are flightless birds endemic to New Zealand of the order Apterygiformes.
- **Lie:** Almost every species of bee dies immediately after stinging an attacker once.
- **Explanation:** Only a small minority of bees, notably honey bees stinging elastic mammal skin, lose their barbed stingers; most bees can sting repeatedly.
- **Difficulty / Tags:** `medium` / `insects, behavior`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Invertebrates, https://en.wikipedia.org/wiki/Hammerhead_shark, https://en.wikipedia.org/wiki/Kiwi_(bird)
- **Subdomains:** T1=`marine`, T2=`birds`, Lie=`insects_arachnids`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `26.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0012` — APPROVED -> MERGED AS `ani-0032` (score: 100.0/100)

- **Truth 1:** Traditionally, giraffes have been thought of as one species, Giraffa camelopardalis, with nine subspecies.
- **Truth 2:** The females cooperate to protect and nurse their young.
- **Lie:** Adult houseflies typically live for only a single twenty-four-hour lifespan.
- **Explanation:** Houseflies normally live about 20 to 30 days as adults; short one-day adult lifespans belong to certain species of mayfly instead.
- **Difficulty / Tags:** `easy` / `insects, lifespan`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Invertebrates, https://en.wikipedia.org/wiki/Giraffe, https://en.wikipedia.org/wiki/Sperm_whale
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0013` — APPROVED -> MERGED AS `ani-0033` (score: 100.0/100)

- **Truth 1:** Scientists have proposed dividing the global population into races, subspecies, or possibly even species.
- **Truth 2:** The caudal fin has a strong lateral keel and a crescent shape.
- **Lie:** Female praying mantises kill and consume the male during every single mating.
- **Explanation:** Sexual cannibalism happens in only a fraction of encounters, far more often in stressed laboratory conditions than in natural settings.
- **Difficulty / Tags:** `medium` / `insects, behavior`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Invertebrates, https://en.wikipedia.org/wiki/Orca, https://en.wikipedia.org/wiki/Basking_shark
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0014` — APPROVED -> MERGED AS `ani-0034` (score: 100.0/100)

- **Truth 1:** The species is sexually dimorphic, as adult females are much smaller.
- **Truth 2:** The two recognised subspecies, the Himalayan and the Chinese red panda, genetically diverged about 250,000 years ago.
- **Lie:** Termites are closely related social ants known scientifically as white ants.
- **Explanation:** Despite their nickname, termites are not ants at all; genetic studies classify them as highly specialized social cockroaches.
- **Difficulty / Tags:** `medium` / `insects, taxonomy`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Invertebrates, https://en.wikipedia.org/wiki/Polar_bear, https://en.wikipedia.org/wiki/Red_panda
- **Subdomains:** T1=`general`, T2=`mammals`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `17.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0015` — APPROVED -> MERGED AS `ani-0035` (score: 100.0/100)

- **Truth 1:** Wombats are short-legged, muscular quadrupedal marsupials of the family Vombatidae that are native to Australia.
- **Truth 2:** Males are larger than the females, and both sexes have long canine teeth.
- **Lie:** Forest ticks wait high in tree branches and drop down onto passing animals.
- **Explanation:** Ticks climb low grass or shrubs and use a questing posture to grasp passing hosts directly rather than falling or leaping from trees.
- **Difficulty / Tags:** `easy` / `arachnids, behavior`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Invertebrates, https://en.wikipedia.org/wiki/Wombat, https://en.wikipedia.org/wiki/Snow_leopard
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `17.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0016` — APPROVED -> MERGED AS `ani-0044` (score: 98.7/100)

- **Truth 1:** The barn owls are owls in the genus Tyto, the most widely distributed genus of owls in the world.
- **Truth 2:** Tetraodontidae is a family of marine and freshwater fish in the order Tetraodontiformes.
- **Lie:** Giant clams aggressively snap shut fast enough to trap a swimmer's leg.
- **Explanation:** Giant clams close very slowly and cannot always seal completely shut, making diver-trapping stories fictional.
- **Difficulty / Tags:** `easy` / `marine, invertebrates`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Invertebrates, https://en.wikipedia.org/wiki/Barn_owl, https://en.wikipedia.org/wiki/Tetraodontidae
- **Subdomains:** T1=`general`, T2=`marine`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `21.5` chars)

## `rev-0017` — APPROVED -> MERGED AS `ani-0036` (score: 100.0/100)

- **Truth 1:** The diet of some species consists of ants and termites, but they are not closely related to the American true anteaters or to hedgehogs.
- **Truth 2:** Clownfish are omnivorous and mostly feed on plankton.
- **Lie:** Marine reptiles like plesiosaurs and mosasaurs are classified as aquatic dinosaurs.
- **Explanation:** Plesiosaurs, ichthyosaurs, and mosasaurs were distinct Mesozoic reptiles; dinosaurs were strictly terrestrial (apart from modern birds).
- **Difficulty / Tags:** `medium` / `paleontology, taxonomy`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Paleontology, https://en.wikipedia.org/wiki/Echidna, https://en.wikipedia.org/wiki/Clownfish
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `11.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0018` — APPROVED -> MERGED AS `ani-0037` (score: 100.0/100)

- **Truth 1:** Naked mole-rats lack pain sensitivity in their skin, and have very low metabolic and respiratory rates.
- **Truth 2:** Coelacanths represent a single living genus, Latimeria, containing two described species.
- **Lie:** Winged pterosaurs such as pterodactyls were flying members of the dinosaur group.
- **Explanation:** Pterosaurs were close cousins of dinosaurs within archosaurs, not true dinosaurs themselves; birds are the only flying dinosaurs.
- **Difficulty / Tags:** `medium` / `paleontology, taxonomy`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Paleontology, https://en.wikipedia.org/wiki/Naked_mole-rat, https://en.wikipedia.org/wiki/Coelacanth
- **Subdomains:** T1=`mammals`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `15.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0019` — APPROVED -> MERGED AS `ani-0038` (score: 100.0/100)

- **Truth 1:** Vampire bats, members of the subfamily Desmodontinae, are leaf-nosed bats currently found in Central and South America.
- **Truth 2:** Like other octopuses, it uses its chromatophores to disguise itself.
- **Lie:** The sail-backed Dimetrodon lived alongside dinosaurs during the Jurassic era.
- **Explanation:** Dimetrodon was a synapsid closer to mammals than dinosaurs and went extinct roughly 40 million years before the earliest dinosaurs evolved.
- **Difficulty / Tags:** `hard` / `paleontology, evolution`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Paleontology, https://en.wikipedia.org/wiki/Vampire_bat, https://en.wikipedia.org/wiki/Mimic_octopus
- **Subdomains:** T1=`mammals`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `16.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0020` — APPROVED -> MERGED AS `ani-0039` (score: 100.0/100)

- **Truth 1:** Sloths are considered to be most closely related to anteaters, together making up the xenarthran order Pilosa.
- **Truth 2:** In life the squid's tentacles are hidden, only released when capturing prey.
- **Lie:** Most crude petroleum deposits formed primarily from decayed dinosaur carcasses.
- **Explanation:** Commercial petroleum derives largely from ancient marine algae and plankton buried in oxygen-poor seabed sediments millions of years ago.
- **Difficulty / Tags:** `easy` / `paleontology, ecology`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_science,_technology,_and_mathematics#Paleontology, https://en.wikipedia.org/wiki/Sloth, https://en.wikipedia.org/wiki/Colossal_squid
- **Subdomains:** T1=`general`, T2=`marine`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `14.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

