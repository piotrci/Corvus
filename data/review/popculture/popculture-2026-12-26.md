# Review Batch: `popculture-2026-12-26` (popculture)

- **Created:** 2026-12-26
- **Source Staging File:** `data/staging/popculture_candidates.json`
- **Candidates Compiled:** 10

Approve or reject items using:
```bash
python3 scripts/curate_sets.py decide data/review/popculture/popculture-2026-12-26.json --id rev-0001 approved
python3 scripts/curate_sets.py merge data/review/popculture/popculture-2026-12-26.json
```

## `rev-0001` — APPROVED -> MERGED AS `pop-0015` (score: 100.0/100)

- **Truth 1:** Pong was released by Atari in 1972 as the first commercially successful arcade game.
- **Truth 2:** Bram Stoker's 1897 novel Dracula tells its story through letters, diaries, and clippings.
- **Lie:** Ancient Greek and Roman marble statues were originally left bare white when completed.
- **Explanation:** Classical sculptures were brightly painted in vivid pigments that faded or eroded over centuries, leaving bare stone today.
- **Difficulty / Tags:** `easy` / `art, history`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Fine_arts, https://en.wikipedia.org/wiki/Pong, https://en.wikipedia.org/wiki/Dracula
- **Subdomains:** T1=`games`, T2=`literature_art`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `0.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0002` — APPROVED -> MERGED AS `pop-0016` (score: 100.0/100)

- **Truth 1:** Tetris was created in the mid-1980s by Soviet software engineer Alexey Pajitnov.
- **Truth 2:** Jaws is a 1975 thriller directed by Steven Spielberg from Peter Benchley's novel.
- **Lie:** Michelangelo painted the Sistine Chapel ceiling while lying flat on his back.
- **Explanation:** Michelangelo worked standing upright on specially built wooden scaffolding, craning his neck upward to paint the frescoes overhead.
- **Difficulty / Tags:** `easy` / `art, renaissance`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Fine_arts, https://en.wikipedia.org/wiki/Tetris, https://en.wikipedia.org/wiki/Jaws_(film)
- **Subdomains:** T1=`games`, T2=`cinema`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0003` — APPROVED -> MERGED AS `pop-0017` (score: 100.0/100)

- **Truth 1:** Orson Welles directed, produced, and starred in the 1941 drama Citizen Kane.
- **Truth 2:** Queen released Bohemian Rhapsody as the penultimate track on A Night at the Opera.
- **Lie:** Snow White and the Seven Dwarfs was the first feature-length animated movie.
- **Explanation:** The lost 1917 Argentine cutout film El Apóstol predated Snow White by twenty years as the first animated feature film.
- **Difficulty / Tags:** `medium` / `cinema, animation`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Film_and_television, https://en.wikipedia.org/wiki/Citizen_Kane, https://en.wikipedia.org/wiki/Bohemian_Rhapsody
- **Subdomains:** T1=`cinema`, T2=`music`, Lie=`cinema`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `3.0` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0004` — APPROVED -> MERGED AS `pop-0018` (score: 100.0/100)

- **Truth 1:** The Beatles formed in Liverpool in 1960 with Lennon, McCartney, Harrison, and Starr.
- **Truth 2:** Super Mario Bros. launched in 1985 for the Nintendo Entertainment System.
- **Lie:** The Wizard of Oz from 1939 was the very first feature film shot in color.
- **Explanation:** Kinemacolor premiered in 1902 and early Technicolor processes appeared in 1917, decades before The Wizard of Oz hit theaters.
- **Difficulty / Tags:** `easy` / `cinema, film-history`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Film_and_television, https://en.wikipedia.org/wiki/The_Beatles, https://en.wikipedia.org/wiki/Super_Mario_Bros.
- **Subdomains:** T1=`music`, T2=`games`, Lie=`cinema`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0005` — APPROVED -> MERGED AS `pop-0019` (score: 100.0/100)

- **Truth 1:** Alfred Hitchcock's 1960 thriller Psycho stars Anthony Perkins as motel keeper Norman Bates.
- **Truth 2:** Donkey Kong was created for Nintendo by Japanese game designer Shigeru Miyamoto.
- **Lie:** In Mary Shelley's original novel, the creature itself is officially named Frankenstein.
- **Explanation:** Victor Frankenstein is the scientist who built the being; Shelley never assigns a proper name to the creature itself.
- **Difficulty / Tags:** `easy` / `literature, horror`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Literature, https://en.wikipedia.org/wiki/Psycho_(1960_film), https://en.wikipedia.org/wiki/Donkey_Kong
- **Subdomains:** T1=`cinema`, T2=`games`, Lie=`literature_art`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0006` — APPROVED -> MERGED AS `pop-0020` (score: 100.0/100)

- **Truth 1:** George Lucas created the Star Wars saga, launching the first film in 1977.
- **Truth 2:** The Academy Awards are widely called the Oscars and honor merit in cinema.
- **Lie:** Ernest Hemingway wrote the six-word story For sale: baby shoes, never worn.
- **Explanation:** No evidence connects Hemingway to that famous flash-fiction line; the attribution emerged only decades after his death.
- **Difficulty / Tags:** `medium` / `literature, attribution`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Literature, https://en.wikipedia.org/wiki/Star_Wars, https://en.wikipedia.org/wiki/Academy_Awards
- **Subdomains:** T1=`cinema`, T2=`cinema`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0007` — APPROVED -> MERGED AS `pop-0021` (score: 100.0/100)

- **Truth 1:** Sherlock Holmes first appeared in print in the 1887 story A Study in Scarlet.
- **Truth 2:** Minecraft debuted in public alpha in May 2009 before its full release in November 2011.
- **Lie:** Ludwig van Beethoven was completely deaf and heard zero frequencies late in life.
- **Explanation:** Even in his final years, Beethoven retained faint residual hearing and could still sense certain low tones and vibrations.
- **Difficulty / Tags:** `medium` / `music, classical`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Classical_music, https://en.wikipedia.org/wiki/Sherlock_Holmes, https://en.wikipedia.org/wiki/Minecraft
- **Subdomains:** T1=`literature_art`, T2=`games`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `1.0` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0008` — APPROVED -> MERGED AS `pop-0022` (score: 100.0/100)

- **Truth 1:** The Beatles recorded songs rooted in skiffle, beat, and classic fifties rock styles.
- **Truth 2:** Orson Welles co-wrote Citizen Kane alongside screenwriter Herman Mankiewicz.
- **Lie:** Composer Antonio Salieri poisoned Wolfgang Amadeus Mozart out of professional rivalry.
- **Explanation:** Modern historians find no evidence of poisoning; the rivalry myth grew from nineteenth-century theater and later films like Amadeus.
- **Difficulty / Tags:** `easy` / `music, classical`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Classical_music, https://en.wikipedia.org/wiki/The_Beatles, https://en.wikipedia.org/wiki/Citizen_Kane
- **Subdomains:** T1=`music`, T2=`cinema`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.0` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0009` — APPROVED -> MERGED AS `pop-0023` (score: 100.0/100)

- **Truth 1:** Pac-Man launched in Japanese arcades in 1980 under developer and publisher Namco.
- **Truth 2:** Bram Stoker spent years collecting folklore notes before writing his Gothic novel.
- **Lie:** Frédéric Chopin titled his Minute Waltz because it finishes in sixty seconds.
- **Explanation:** The piece averages roughly two minutes; the word minute carries the adjective meaning small rather than one clock minute.
- **Difficulty / Tags:** `medium` / `music, classical`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Classical_music, https://en.wikipedia.org/wiki/Pac-Man, https://en.wikipedia.org/wiki/Dracula
- **Subdomains:** T1=`games`, T2=`literature_art`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `4.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

## `rev-0010` — APPROVED -> MERGED AS `pop-0024` (score: 100.0/100)

- **Truth 1:** Arthur Conan Doyle set nearly all Holmes tales in Victorian or Edwardian eras.
- **Truth 2:** Mojang Studios in Sweden developed Minecraft across desktop, mobile, and console platforms.
- **Lie:** Edelweiss from The Sound of Music serves as Austria's official national anthem.
- **Explanation:** Edelweiss was written in 1959 specifically for the musical; Austria's actual anthem is Land der Berge, Land am Strome.
- **Difficulty / Tags:** `easy` / `music, theater`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Popular_music, https://en.wikipedia.org/wiki/Sherlock_Holmes, https://en.wikipedia.org/wiki/Minecraft
- **Subdomains:** T1=`literature_art`, T2=`games`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `5.5` chars)
- **Reviewer notes:** Auto-approved (score 100/100)

