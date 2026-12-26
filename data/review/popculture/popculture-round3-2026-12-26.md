# Review Batch: `popculture-round3-2026-12-26` (popculture)

- **Created:** 2026-12-26
- **Source Staging File:** `data/staging/popculture_candidates.json`
- **Candidates Compiled:** 18

Approve or reject items using:
```bash
python3 scripts/curate_sets.py decide data/review/popculture/popculture-round3-2026-12-26.json --id rev-0001 approved
python3 scripts/curate_sets.py merge data/review/popculture/popculture-round3-2026-12-26.json
```

## `rev-0001` — APPROVED -> MERGED AS `pop-0025` (score: 100.0/100)

- **Truth 1:** The Academy Awards, more commonly known as the Oscars, are awards based on artistic and technical merit in film.
- **Truth 2:** Pong is a 1972 sports video game developed and published by Atari, Inc. for arcades.
- **Lie:** Ronald Reagan was the studio's first choice to play Rick Blaine in Casablanca.
- **Explanation:** An early publicity item mentioned Reagan, but producers already planned to cast Humphrey Bogart long before filming began.
- **Difficulty / Tags:** `medium` / `cinema, classics`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Film_and_television, https://en.wikipedia.org/wiki/Academy_Awards, https://en.wikipedia.org/wiki/Pong
- **Subdomains:** T1=`cinema`, T2=`games`, Lie=`cinema`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `20.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0002` — APPROVED -> MERGED AS `pop-0026` (score: 100.0/100)

- **Truth 1:** Orson Welles wrote the screenplay for Citizen Kane alongside Herman J. Mankiewicz.
- **Truth 2:** The Beatles were an English rock band formed in Liverpool in 1960.
- **Lie:** Comedian Sinbad starred in a real 1990s genie comedy titled Shazaam.
- **Explanation:** No such Sinbad film was ever produced; vivid memories reflect a famous Mandela effect blending Shaquille O'Neal's Kazaam with Sinbad's persona.
- **Difficulty / Tags:** `easy` / `cinema, mandela-effect`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Film_and_television, https://en.wikipedia.org/wiki/Citizen_Kane, https://en.wikipedia.org/wiki/The_Beatles
- **Subdomains:** T1=`cinema`, T2=`music`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `6.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0003` — APPROVED -> MERGED AS `pop-0027` (score: 100.0/100)

- **Truth 1:** Psycho is a 1960 American horror and thriller film produced and directed by Alfred Hitchcock.
- **Truth 2:** In Tetris, falling pieces made up of four connected blocks, known as tetrominoes, must be arranged into a stack.
- **Lie:** The Catholic Church strictly banned the tritone musical interval in the Middle Ages.
- **Explanation:** Medieval Gregorian chant used the tritone openly; its devil-in-music nickname arose centuries later as a warning about awkward harmony.
- **Difficulty / Tags:** `medium` / `music, classical`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Classical_music, https://en.wikipedia.org/wiki/Psycho_(1960_film), https://en.wikipedia.org/wiki/Tetris
- **Subdomains:** T1=`cinema`, T2=`games`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `18.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0004` — APPROVED -> MERGED AS `pop-0028` (score: 100.0/100)

- **Truth 1:** Star Wars is an American media franchise created by George Lucas.
- **Truth 2:** Lasseter, Stanton, and Pete Docter wrote early story treatments, which were rejected by Disney, who wanted the film's tone to be edgier.
- **Lie:** Johann Sebastian Bach composed the famous piano piece Minuet in G major.
- **Explanation:** Musicologists in the 1970s traced the familiar minuet to Christian Petzold's harpsichord suite, merely copied into Bach's family notebook.
- **Difficulty / Tags:** `hard` / `music, classical`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Classical_music, https://en.wikipedia.org/wiki/Star_Wars, https://en.wikipedia.org/wiki/Toy_Story
- **Subdomains:** T1=`cinema`, T2=`cinema`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `28.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0005` — APPROVED -> MERGED AS `pop-0040` (score: 98.0/100)

- **Truth 1:** As the Empire goes on the offensive, Luke trains to master the Force so he can confront the Emperor's powerful disciple, Darth Vader.
- **Truth 2:** Spirited Away is a 2001 Japanese animated fantasy film written and directed by Hayao Miyazaki.
- **Lie:** Listening to Mozart reliably produces a lasting increase in overall human IQ.
- **Explanation:** A 1993 study found only a brief spatial-task boost; later meta-analyses showed little to no lasting IQ gain from classical music.
- **Difficulty / Tags:** `easy` / `music, classical`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Classical_music, https://en.wikipedia.org/wiki/The_Empire_Strikes_Back, https://en.wikipedia.org/wiki/Spirited_Away
- **Subdomains:** T1=`general`, T2=`cinema`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `36.5` chars)
- **Reviewer notes:** Auto-approved (score 98.0/100 > 95)

## `rev-0006` — APPROVED -> MERGED AS `pop-0029` (score: 100.0/100)

- **Truth 1:** Casablanca is a 1942 American romantic drama film directed by Michael Curtiz and starring Humphrey Bogart, Ingrid Bergman, and Paul Henreid.
- **Truth 2:** David Koepp wrote the final screenplay, streamlining the novel and revising several characters.
- **Lie:** The Beatles' 1965 Shea Stadium show was America's first outdoor stadium rock concert.
- **Explanation:** Outdoor stadium rock performances had already taken place during the 1950s, including headline concerts staged by Elvis Presley.
- **Difficulty / Tags:** `medium` / `music, rock`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Popular_music, https://en.wikipedia.org/wiki/Casablanca_(film), https://en.wikipedia.org/wiki/Jurassic_Park
- **Subdomains:** T1=`cinema`, T2=`literature_art`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `32.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0007` — APPROVED -> MERGED AS `pop-0030` (score: 100.0/100)

- **Truth 1:** Pac-Man, originally titled Puck Man in Japan, is a 1980 maze video game developed and published by Namco for arcades.
- **Truth 2:** The Wizard of Oz is a 1939 American musical fantasy film produced by Metro-Goldwyn-Mayer.
- **Lie:** The Monkees outsold the Beatles and Rolling Stones combined during 1967.
- **Explanation:** Monkees member Michael Nesmith invented that statistic as a prank in a 1977 interview, and publications repeated it for decades.
- **Difficulty / Tags:** `medium` / `music, rock`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Popular_music, https://en.wikipedia.org/wiki/Pac-Man, https://en.wikipedia.org/wiki/The_Wizard_of_Oz
- **Subdomains:** T1=`games`, T2=`cinema`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `31.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0008` — APPROVED -> MERGED AS `pop-0031` (score: 100.0/100)

- **Truth 1:** Jaws is a 1975 American thriller film directed by Steven Spielberg, based on the 1974 novel by Peter Benchley.
- **Truth 2:** Minecraft is a sandbox video game developed and published by the Swedish company Mojang Studios.
- **Lie:** The Rolling Stones were playing Sympathy for the Devil when Altamont turned fatal.
- **Explanation:** The stabbing of Meredith Hunter took place during Under My Thumb; the earlier confusion arose from the sequence in the documentary film.
- **Difficulty / Tags:** `hard` / `music, rock`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Popular_music, https://en.wikipedia.org/wiki/Jaws_(film), https://en.wikipedia.org/wiki/Minecraft
- **Subdomains:** T1=`cinema`, T2=`games`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `21.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0009` — APPROVED -> MERGED AS `pop-0032` (score: 100.0/100)

- **Truth 1:** The popularity of the film has led to its being re-released theatrically many times, until its home video release in the 1990s.
- **Truth 2:** Dracula is an 1897 Gothic horror novel by Irish author Bram Stoker.
- **Lie:** Rock bands in the late 1960s invented the very first concept album format.
- **Explanation:** Vocalists including Frank Sinatra released unified thematic concept albums throughout the 1940s and 1950s, well before psychedelic rock.
- **Difficulty / Tags:** `medium` / `music, history`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Popular_music, https://en.wikipedia.org/wiki/Snow_White_and_the_Seven_Dwarfs_(film), https://en.wikipedia.org/wiki/Dracula
- **Subdomains:** T1=`cinema`, T2=`literature_art`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `23.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0010` — APPROVED -> MERGED AS `pop-0033` (score: 100.0/100)

- **Truth 1:** Donkey Kong is a video game series and media franchise created by the Japanese game designer Shigeru Miyamoto for Nintendo.
- **Truth 2:** The 2019 film Parasite follows a poor family who infiltrates the home of a wealthy family.
- **Lie:** Phil Collins wrote In the Air Tonight about watching someone ignore a drowning.
- **Explanation:** Collins has repeatedly explained the lyrics reflect raw personal anger after his divorce rather than witnessing a real drowning incident.
- **Difficulty / Tags:** `easy` / `music, pop`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Popular_music, https://en.wikipedia.org/wiki/Donkey_Kong, https://en.wikipedia.org/wiki/Parasite_(2019_film)
- **Subdomains:** T1=`games`, T2=`cinema`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `27.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0011` — APPROVED -> MERGED AS `pop-0034` (score: 100.0/100)

- **Truth 1:** Directed and produced by Shigeru Miyamoto, it is the successor to the 1983 arcade game Mario Bros. and the first game in the Super Mario series.
- **Truth 2:** Players collect rent from their opponents and aim to drive them into bankruptcy.
- **Lie:** Statistical studies prove rock musicians die far more often at age twenty-seven.
- **Explanation:** Demographic analyses show no unusual spike at age 27; the 27 Club reflects memorable coincidences among a handful of iconic stars.
- **Difficulty / Tags:** `medium` / `music, statistics`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Popular_music, https://en.wikipedia.org/wiki/Super_Mario_Bros., https://en.wikipedia.org/wiki/Monopoly_(game)
- **Subdomains:** T1=`games`, T2=`general`, Lie=`music`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `32.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0012` — APPROVED -> MERGED AS `pop-0041` (score: 98.2/100)

- **Truth 1:** Chess is a board game for two players, played on a square board consisting of 64 squares arranged in an 8×8 grid.
- **Truth 2:** A seminal figure in the history of music, his style was a key driver of the transition from Classical to Romantic music.
- **Lie:** The word golf originated as an acronym for Gentlemen Only, Ladies Forbidden.
- **Explanation:** Golf derives from older Dutch or Scots words meaning club, such as kolf; the acronym story is a modern backronym.
- **Difficulty / Tags:** `easy` / `sports, etymology`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Sports, https://en.wikipedia.org/wiki/Chess, https://en.wikipedia.org/wiki/Ludwig_van_Beethoven
- **Subdomains:** T1=`games`, T2=`music`, Lie=`sports`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `40.5` chars)
- **Reviewer notes:** Auto-approved (score 98.2/100 > 95)

## `rev-0013` — APPROVED -> MERGED AS `pop-0035` (score: 100.0/100)

- **Truth 1:** The Games often, but not always, substitute for any world championships during the year in which they take place.
- **Truth 2:** The character Sherlock Holmes first appeared in print in 1887's A Study in Scarlet.
- **Lie:** Abner Doubleday single-handedly invented baseball in Cooperstown, New York.
- **Explanation:** Baseball evolved gradually from earlier bat-and-ball games like rounders; a 1907 commission wrongly credited Doubleday.
- **Difficulty / Tags:** `easy` / `sports, history`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Sports, https://en.wikipedia.org/wiki/Olympic_Games, https://en.wikipedia.org/wiki/Sherlock_Holmes
- **Subdomains:** T1=`general`, T2=`literature_art`, Lie=`sports`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `23.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0014` — APPROVED -> MERGED AS `pop-0036` (score: 100.0/100)

- **Truth 1:** During the 1900s, Pablo Picasso shifted styles while experimenting with new artistic theories and techniques.
- **Truth 2:** Thriller is the sixth studio album by the American singer Michael Jackson.
- **Lie:** Earning a black belt in judo originally signaled total mastery of every technique.
- **Explanation:** When introduced in the 1880s, a black belt signified solid competence in fundamental techniques rather than grandmaster status.
- **Difficulty / Tags:** `medium` / `sports, martial-arts`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Sports, https://en.wikipedia.org/wiki/Pablo_Picasso, https://en.wikipedia.org/wiki/Thriller_(album)
- **Subdomains:** T1=`literature_art`, T2=`music`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `9.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0015` — APPROVED -> MERGED AS `pop-0037` (score: 100.0/100)

- **Truth 1:** The Lord of the Rings is a high fantasy novel written by the English author and scholar J. R. R. Tolkien.
- **Truth 2:** Born in Salzburg, Mozart quickly emerged as a child prodigy under the training of his father Leopold, a skilled pedagogue.
- **Lie:** India withdrew from the 1950 World Cup mainly because FIFA banned barefoot play.
- **Explanation:** India's football federation cited travel costs, training time, and Olympic priorities rather than footwear rules as the decisive reasons.
- **Difficulty / Tags:** `medium` / `sports, soccer`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Sports, https://en.wikipedia.org/wiki/The_Lord_of_the_Rings, https://en.wikipedia.org/wiki/Wolfgang_Amadeus_Mozart
- **Subdomains:** T1=`literature_art`, T2=`music`, Lie=`sports`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `33.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0016` — APPROVED -> MERGED AS `pop-0038` (score: 100.0/100)

- **Truth 1:** In just over a decade he created about 2,100 artworks, including around 860 oil paintings, most of them in the last two years of his life.
- **Truth 2:** Lucas conceived Raiders of the Lost Ark in the early 1970s.
- **Lie:** An integer underflow glitch caused Civilization's Gandhi to become ultra-aggressive.
- **Explanation:** Series designer Sid Meier confirmed the original game lacked an aggression underflow bug; the Nuclear Gandhi legend grew out of internet memes.
- **Difficulty / Tags:** `medium` / `games, history`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Video_games, https://en.wikipedia.org/wiki/Vincent_van_Gogh, https://en.wikipedia.org/wiki/Raiders_of_the_Lost_Ark
- **Subdomains:** T1=`general`, T2=`general`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `14.5` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

## `rev-0017` — APPROVED -> MERGED AS `pop-0042` (score: 98.9/100)

- **Truth 1:** Shakespeare remains arguably the most influential writer in the English language, and his works continue to be studied and reinterpreted.
- **Truth 2:** The Game Boy is a handheld game console developed and marketed by Nintendo.
- **Lie:** Japan passed a law banning weekday releases of Dragon Quest to stop truancy.
- **Explanation:** Publisher Enix voluntarily shifted releases to weekends after crowded lineups; no Japanese government statute ever restricted launch days.
- **Difficulty / Tags:** `medium` / `games, japan`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Video_games, https://en.wikipedia.org/wiki/William_Shakespeare, https://en.wikipedia.org/wiki/Game_Boy
- **Subdomains:** T1=`literature_art`, T2=`games`, Lie=`general`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `30.0` chars)
- **Reviewer notes:** Auto-approved (score 98.9/100 > 95)

## `rev-0018` — APPROVED -> MERGED AS `pop-0039` (score: 100.0/100)

- **Truth 1:** The event most associated with the name is the FIFA World Cup for association football, which dates back to 1930.
- **Truth 2:** "Bohemian Rhapsody" is the penultimate song from British rock band Queen's fourth studio album, A Night at the Opera.
- **Lie:** Space Invaders' arcade boom literally exhausted Japan's supply of 100-yen coins.
- **Explanation:** Japanese mint records show no coin shortage in 1978; the story spread from a promotional campaign and a misreported 1980 article.
- **Difficulty / Tags:** `medium` / `games, arcade`
- **Author credit:** `wikipedia-misconceptions`
- **Sources:** https://en.wikipedia.org/wiki/List_of_common_misconceptions_about_arts_and_culture#Video_games, https://en.wikipedia.org/wiki/World_cup, https://en.wikipedia.org/wiki/Bohemian_Rhapsody
- **Subdomains:** T1=`sports`, T2=`music`, Lie=`games`
- **Anti-spoiler check:** PASS (max Jaccard: `0.0`, length gap: `35.0` chars)
- **Reviewer notes:** Auto-approved (score 100.0/100)

