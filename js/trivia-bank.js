/* =========================================================================
   3. FACT-CHECKED TRIVIA BANK (6 Categories × 14 Puzzles = 84 Puzzles)
   Each item: t (2 true statements), f (1 false statement), e (explanation)
   ========================================================================= */
export const CATEGORIES = [
  { id: 'physics', name: 'Physics', icon: '⚛️', desc: 'Forces, light, relativity, and quantum quirks.' },
  { id: 'animals', name: 'Animals', icon: '🦉', desc: 'Wild adaptations, clever corvids, and ocean oddities.' },
  { id: 'tech', name: 'Tech', icon: '💻', desc: 'Computing history, the web, and modern hardware.' },
  { id: 'popculture', name: 'Pop Culture', icon: '🎬', desc: 'Cinema, music milestones, and iconic games.' },
  { id: 'history', name: 'History', icon: '🏛️', desc: 'Ancient empires, inventions, and turning points.' },
  { id: 'space', name: 'Space', icon: '🪐', desc: 'Planets, moons, stars, and cosmic exploration.' }
];

export const TRIVIA_BANK = {
  physics: [
    {
      t: ['Sound travels faster through steel than through air.', 'Absolute zero is approximately -273.15 degrees Celsius.'],
      f: 'Light travels faster in water than it does in a vacuum.',
      e: 'Light actually slows down in water (to about 75% of its speed in a vacuum) because of water’s refractive index.'
    },
    {
      t: ['In a vacuum, a feather and a bowling ball fall at the same acceleration.', 'A compass needle aligns with Earth’s magnetic field.'],
      f: 'An object’s mass changes depending on which planet it is on.',
      e: 'Weight changes with gravity, but mass—the amount of matter in an object—stays the same everywhere.'
    },
    {
      t: ['Hot water can sometimes freeze faster than cold water, known as the Mpemba effect.', 'Water expands when it freezes into ice.'],
      f: 'Glass at room temperature is a slow-flowing liquid.',
      e: 'Glass is an amorphous solid, not a liquid; old cathedral windows are thicker at the bottom due to medieval manufacturing, not flow.'
    },
    {
      t: ['Diamonds are made almost entirely of carbon atoms.', 'Superconductors can conduct electricity with zero electrical resistance below a critical temperature.'],
      f: 'Gravity is the strongest of the four fundamental forces of nature.',
      e: 'Gravity is actually the weakest of the four fundamental forces—the strong nuclear force is the strongest.'
    },
    {
      t: ['GPS satellites must account for Einstein’s relativity to remain accurate.', 'Photons have zero rest mass.'],
      f: 'Isaac Newton invented the first working electric battery.',
      e: 'Alessandro Volta invented the first true electric battery (the voltaic pile) in 1800, long after Newton’s death.'
    },
    {
      t: ['A prism splits white light into colors because different wavelengths refract by different amounts.', 'The SI unit of electrical resistance is the ohm.'],
      f: 'Sound waves can travel freely through the vacuum of outer space.',
      e: 'Sound is a mechanical wave that requires a medium like air, water, or solid matter—it cannot travel through a vacuum.'
    },
    {
      t: ['Uranium-235 is used as fuel in many nuclear fission reactors.', 'Helium was discovered in the Sun’s spectrum before it was found on Earth.'],
      f: 'Water always boils at exactly 100°C regardless of atmospheric pressure.',
      e: 'Boiling point depends on pressure; at high altitudes like Mount Everest, water boils at around 68°C.'
    },
    {
      t: ['The Doppler effect explains why a siren sounds higher-pitched as it approaches you.', 'Friction converts kinetic energy into thermal energy.'],
      f: 'Electrons carry a positive electrical charge.',
      e: 'Electrons carry a negative electrical charge; protons carry a positive charge.'
    },
    {
      t: ['Marie Curie won Nobel Prizes in both Physics and Chemistry.', 'X-rays are a form of electromagnetic radiation.'],
      f: 'Red light has a higher frequency than violet light.',
      e: 'Violet light has a higher frequency and shorter wavelength than red light.'
    },
    {
      t: ['A gyroscope resists changes to its axis of rotation due to conservation of angular momentum.', 'Dry ice is solid carbon dioxide.'],
      f: 'A magnetic monopole—a magnet with only a north pole—can be made by snapping a bar magnet in half.',
      e: 'Snapping a bar magnet in half simply creates two smaller magnets, each with both a north and a south pole.'
    },
    {
      t: ['Lightning bolts can heat the surrounding air to temperatures hotter than the surface of the Sun.', 'Bananas contain a tiny amount of naturally radioactive potassium-40.'],
      f: 'The speed of sound in air is faster than the speed of light.',
      e: 'Light travels nearly a million times faster than sound in air (about 300,000 km/s vs. 343 m/s).'
    },
    {
      t: ['Archimedes’ principle explains why steel ships float by displacing enough water.', 'Lasers produce coherent light where waves are in phase.'],
      f: 'Copper is a poor conductor of electricity compared to rubber.',
      e: 'Copper is one of the best electrical conductors, while rubber is an electrical insulator.'
    },
    {
      t: ['Plasma is the most abundant state of ordinary matter in the observable universe.', 'The Higgs boson was confirmed at CERN’s Large Hadron Collider in 2012.'],
      f: 'Thermodynamics allows a machine to create energy out of nothing.',
      e: 'The First Law of Thermodynamics states that energy cannot be created or destroyed, only transformed.'
    },
    {
      t: ['Mercury is a metal that is liquid at standard room temperature.', 'Polarized sunglasses reduce glare by blocking horizontally polarized light.'],
      f: 'Ice sinks in liquid water because it is denser than liquid water.',
      e: 'Ice is less dense than liquid water due to its crystalline hydrogen-bond lattice, which is why it floats.'
    }
  ],
  animals: [
    {
      t: ['Octopuses have three hearts and blue copper-based blood.', 'Ravens can recognize individual human faces for years.'],
      f: 'Bats are completely blind and cannot see with their eyes.',
      e: 'Bats are not blind at all—all bat species can see, and many fruit bats have excellent vision alongside echolocation.'
    },
    {
      t: ['A group of crows is traditionally called a murder.', 'Cheetahs cannot roar like lions; instead they chirp and purr.'],
      f: 'Chameleons change color primarily to blend into any background.',
      e: 'Chameleons change color mainly to communicate mood, attract mates, and regulate body temperature.'
    },
    {
      t: ['Honeybees communicate the direction of flowers using a "waggle dance."', 'The blue whale is the largest animal known to have ever lived on Earth.'],
      f: 'Goldfish only have a three-second memory span.',
      e: 'Goldfish can actually remember things for months and can be trained to recognize shapes, colors, and feeding routines.'
    },
    {
      t: ['Sea otters sometimes hold hands while sleeping so they do not drift apart.', 'Platypuses are mammals that lay eggs.'],
      f: 'Ostriches bury their heads in the sand when threatened by predators.',
      e: 'Ostriches never bury their heads in sand; they sometimes lie flat on the ground to camouflage themselves or lower their heads to turn eggs.'
    },
    {
      t: ['Axolotls can regenerate lost limbs, parts of their heart, and even brain tissue.', 'A shrimp’s heart is located in its head (cephalothorax).'],
      f: 'Penguins are native to the Arctic and live alongside polar bears.',
      e: 'Penguins live almost exclusively in the Southern Hemisphere, while polar bears live in the Arctic in the Northern Hemisphere.'
    },
    {
      t: ['Dolphins sleep with one half of their brain awake at a time.', 'Koalas have fingerprints remarkably similar to human fingerprints.'],
      f: 'Bulls become enraged specifically by the color red.',
      e: 'Cattle are red-green colorblind; bulls react to the waving motion of the matador’s cape, not its color.'
    },
    {
      t: ['Peregrine falcons can exceed 200 mph (320 km/h) during a hunting dive.', 'Elephants are the only mammals that cannot jump.'],
      f: 'Daddy longlegs (harvestmen) are the most venomous spiders on Earth.',
      e: 'Harvestmen aren’t even true spiders and have no venom glands at all.'
    },
    {
      t: ['Crows and ravens belong to the Corvidae family of birds.', 'Male seahorses carry and give birth to the young.'],
      f: 'Sharks have hundreds of bones in their skeletons.',
      e: 'Sharks have skeletons made entirely of flexible cartilage, not bone.'
    },
    {
      t: ['Tardigrades (water bears) can survive the vacuum of outer space.', 'Flamingos get their pink color from pigments in the food they eat.'],
      f: 'Touching a baby bird will cause its mother to abandon it because of human scent.',
      e: 'Most birds have a limited sense of smell and will not abandon their chicks just because a human touched them.'
    },
    {
      t: ['Giraffes have the same number of neck vertebrae (seven) as humans.', 'Wombats produce cube-shaped droppings.'],
      f: 'Snakes unhinge their jaws to swallow large prey.',
      e: 'Snakes don’t unhinge their jaws; instead, their lower jaw bones are connected by stretchy ligaments that let them open extra wide.'
    },
    {
      t: ['Hummingbirds are the only birds capable of sustained backward flight.', 'Orcas are actually the largest members of the dolphin family.'],
      f: 'Camels store liquid water inside the humps on their backs.',
      e: 'Camel humps store fatty tissue for energy, not liquid water.'
    },
    {
      t: ['Archerfish shoot jets of water to knock insects off overhanging branches.', 'A newborn kangaroo (joey) is roughly the size of a jellybean.'],
      f: 'Porcupines can shoot their quills across a room at predators.',
      e: 'Porcupines cannot launch their quills; the quills detach easily only upon direct contact.'
    },
    {
      t: ['Mantis shrimp can strike prey with the acceleration of a .22-caliber bullet.', 'Polar bear skin underneath their white fur is actually black.'],
      f: 'Dogs sweat primarily through their tongues when they pant.',
      e: 'Dogs cool down by evaporating moisture from their tongues when panting, but their actual sweat glands are mainly in their paw pads.'
    },
    {
      t: ['New Caledonian crows craft and use hooked tools to extract insects.', 'Sloths can hold their breath underwater longer than dolphins can.'],
      f: 'All species of tarantulas are fatally venomous to healthy adult humans.',
      e: 'No tarantula species has venom known to be fatal to healthy humans; most bites feel similar to a bee sting.'
    }
  ],
  tech: [
    {
      t: ['The first computer "bug" logged by Grace Hopper’s team in 1947 was an actual moth.', 'HTML stands for HyperText Markup Language.'],
      f: 'Wi-Fi is an official acronym that stands for "Wireless Fidelity."',
      e: 'Wi-Fi is a brand name coined by a marketing firm as a play on "hi-fi"—it was never officially an acronym.'
    },
    {
      t: ['Tim Berners-Lee invented the World Wide Web in 1989 while working at CERN.', 'The first Apple computer, the Apple I, was sold as a bare circuit board in 1976.'],
      f: 'Java and JavaScript were created by the same company as versions of the same language.',
      e: 'Java (Sun Microsystems) and JavaScript (Netscape) are completely different languages; JavaScript’s name was a marketing decision.'
    },
    {
      t: ['A byte consists of 8 bits.', 'Linux was originally created by Linus Torvalds in 1991.'],
      f: 'The first SMS text message ever sent read "Hello World."',
      e: 'The first SMS text message, sent in December 1992 by Neil Papworth, actually read "Merry Christmas."'
    },
    {
      t: ['Bluetooth is named after Harald Bluetooth, a 10th-century Scandinavian king.', 'Solid-state drives (SSDs) have no moving mechanical platters.'],
      f: 'The QWERTY keyboard layout was designed to maximize typing speed.',
      e: 'QWERTY was designed in the 1870s to prevent mechanical typewriter keys from jamming when common letter pairs were struck.'
    },
    {
      t: ['The first 1GB hard drive, released by IBM in 1980, weighed over 500 pounds.', 'Python is named after the British comedy group Monty Python.'],
      f: 'Email was invented after the World Wide Web.',
      e: 'Networked email was sent by Ray Tomlinson in 1971—nearly 18 years before the World Wide Web was invented.'
    },
    {
      t: ['Ada Lovelace wrote the first published algorithm intended for a computing machine.', 'HTTP status code 404 means "Not Found."'],
      f: 'Incognito mode hides your browsing activity from your Internet Service Provider (ISP).',
      e: 'Incognito mode only stops your local browser from saving history; your ISP, employer, and visited websites can still see your traffic.'
    },
    {
      t: ['The first website ever published is still viewable online at info.cern.ch.', 'QR stands for "Quick Response."'],
      f: 'A megabyte is larger than a gigabyte.',
      e: 'A gigabyte is roughly 1,000 times larger than a megabyte.'
    },
    {
      t: ['CAPTCHA stands for "Completely Automated Public Turing test to tell Computers and Humans Apart."', 'The Apollo Guidance Computer had less RAM than a modern smart toaster.'],
      f: 'Google was originally named "SearchBox" before rebranding in 1998.',
      e: 'Google was originally nicknamed "BackRub" because it analyzed backlinks on the web.'
    },
    {
      t: ['USB stands for Universal Serial Bus.', 'The first iPhone was announced by Steve Jobs in January 2007.'],
      f: 'Fiber-optic cables transmit data using electrical pulses through copper wire.',
      e: 'Fiber-optic cables transmit data as pulses of light through thin strands of glass or plastic.'
    },
    {
      t: ['Git was created by Linus Torvalds to manage Linux kernel development.', 'Moore’s Law observed that transistor counts on chips roughly doubled every two years.'],
      f: 'The first computer mouse was made out of molded white plastic.',
      e: 'Douglas Engelbart’s 1964 prototype computer mouse had a wooden shell with two metal wheels.'
    },
    {
      t: ['Domain names like .com and .org are translated into IP addresses by DNS.', 'The first webcam was set up at Cambridge University to monitor a coffee pot.'],
      f: 'Bitcoin was invented by Elon Musk in 2009.',
      e: 'Bitcoin was created by an anonymous person or group using the pseudonym Satoshi Nakamoto.'
    },
    {
      t: ['RAM stands for Random Access Memory.', 'Open-source software makes its source code publicly available to inspect and modify.'],
      f: 'Mac computers are completely immune to all forms of malware and viruses.',
      e: 'While historically less targeted than Windows, macOS can still be infected by malware, spyware, and ransomware.'
    },
    {
      t: ['The Atari 2600 popularized interchangeable game cartridges in 1977.', 'Emojis originated in Japan in the late 1990s.'],
      f: 'More megapixels on a smartphone camera always guarantee a sharper, better photo.',
      e: 'Sensor size, lens quality, and image processing matter far more than megapixel count alone.'
    },
    {
      t: ['ASCII assigns numerical codes to standard English letters and symbols.', 'NASA’s Voyager 1 spacecraft still communicates with Earth using 1970s computing hardware.'],
      f: 'Closing background apps on a modern smartphone dramatically doubles your battery life.',
      e: 'Modern iOS and Android suspend background apps automatically; force-closing and reloading them actually uses more battery.'
    }
  ],
  popculture: [
    {
      t: ['"Toy Story" (1995) was the first fully computer-animated feature film.', 'The Beatles’ "Abbey Road" cover was photographed on a real London crosswalk.'],
      f: 'Darth Vader says "Luke, I am your father" in The Empire Strikes Back.',
      e: 'The actual line is "No, I am your father"—one of cinema’s most famous misquotes.'
    },
    {
      t: ['"Minecraft" is the best-selling video game of all time.', 'Michael Jackson’s "Thriller" is the best-selling album of all time.'],
      f: 'Walt Disney personally drew the very first Mickey Mouse cartoon all by himself.',
      e: 'Animator Ub Iwerks designed and drew nearly all of the first Mickey Mouse cartoon, "Plane Crazy," while Walt provided the voice and direction.'
    },
    {
      t: ['"Parasite" (2019) was the first non-English language film to win Best Picture at the Oscars.', 'Mario’s original name in "Donkey Kong" (1981) was Jumpman.'],
      f: 'The character Sherlock Holmes frequently says "Elementary, my dear Watson" in Arthur Conan Doyle’s novels.',
      e: 'That exact phrase never appears in any of Conan Doyle’s original Sherlock Holmes stories; it was popularized by stage plays and films.'
    },
    {
      t: ['"Spirited Away" won the Academy Award for Best Animated Feature in 2003.', 'Nintendo was founded in 1889 as a playing card company.'],
      f: 'The "Star Wars" lightsaber sound was created using a synthesizer.',
      e: 'Sound designer Ben Burtt created it by combining the hum of an old film projector motor with TV tube interference.'
    },
    {
      t: ['"The Simpsons" is the longest-running American animated scripted TV series.', 'Taylor Swift’s "Eras Tour" became the highest-grossing concert tour in history.'],
      f: 'Pac-Man was originally named "Puck-Man" in Japan because he looked like a hockey puck.',
      e: 'He was named "Pakkuman" after the Japanese onomatopoeia "paku-paku" for chomping, not after a hockey puck.'
    },
    {
      t: ['The iconic Wilhelm Scream has been used in over 400 films and TV shows.', 'J.R.R. Tolkien wrote "The Hobbit" before "The Lord of the Rings."'],
      f: 'Leonardo DiCaprio won his first Oscar for his role in "Titanic."',
      e: 'DiCaprio wasn’t even nominated for "Titanic"; he won his first Oscar in 2016 for "The Revenant."'
    },
    {
      t: ['"Tetris" was created by Russian software engineer Alexey Pajitnov in 1984.', 'Queen’s "Bohemian Rhapsody" has no traditional repeating chorus.'],
      f: 'The character of Pikachu was originally planned to be a green frog.',
      e: 'Pikachu’s design was inspired by a squirrel (and daifuku mochi), not a frog.'
    },
    {
      t: ['"Jurassic Park" (1993) combined practical animatronics with groundbreaking CGI.', 'The Grammy Awards honor achievements in the music industry.'],
      f: 'The Monopoly mascot, Mr. Monopoly, wears a monocle over his right eye.',
      e: 'Mr. Monopoly has never worn a monocle—this is a classic example of the Mandela Effect.'
    },
    {
      t: ['"The Legend of Zelda" protagonist is named Link, not Zelda.', 'Studio Ghibli was co-founded by Hayao Miyazaki and Isao Takahata.'],
      f: 'The movie "Jaws" showed its mechanical shark in the very first scene.',
      e: 'Because the mechanical shark ("Bruce") kept malfunctioning, Spielberg hid it for most of the first hour—which made the film much scarier.'
    },
    {
      t: ['"Avatar" (2009) held the record for highest-grossing film worldwide for nearly a decade.', 'The first music video aired on MTV in 1981 was "Video Killed the Radio Star."'],
      f: 'Elvis Presley wrote all of his own hit songs.',
      e: 'Elvis rarely wrote songs; hits like "Hound Dog" and "Jailhouse Rock" were written by professional songwriters like Leiber and Stoller.'
    },
    {
      t: ['"Among Us" was originally released in 2018 before going viral in 2020.', 'The Oscar statuette is officially named the Academy Award of Merit.'],
      f: 'In "The Wizard of Oz" (1939), Dorothy’s slippers were silver just like in the original book.',
      e: 'The 1939 film changed the book’s silver shoes to ruby slippers to show off Technicolor.'
    },
    {
      t: ['"Fortnite" launched its Battle Royale mode in September 2017.', 'Audrey Hepburn is one of the few performers to achieve EGOT status.'],
      f: 'The famous "Psycho" shower scene was filmed in color and later turned black-and-white.',
      e: 'Alfred Hitchcock shot the entire film in black-and-white to keep costs low and avoid censorship over red blood.'
    },
    {
      t: ['"Dune" (1965) was written by Frank Herbert.', 'The Beatles never performed a live concert together after their 1969 rooftop performance.'],
      f: 'The PlayStation 1 was released before the Super Nintendo (SNES).',
      e: 'The SNES launched in 1990 (Japan) / 1991 (US), while the original PlayStation launched in 1994.'
    },
    {
      t: ['"Casablanca" (1942) won Best Picture at the 16th Academy Awards.', 'The "Super Mario Bros." theme was composed by Koji Kondo.'],
      f: 'Charlie Chaplin won an Academy Award for Best Actor for "Modern Times."',
      e: 'Chaplin never won a competitive acting Oscar; he received Honorary Oscars and a Best Score Oscar for "Limelight."'
    }
  ],
  history: [
    {
      t: ['Oxford University began teaching before the Aztec Empire was founded.', 'Cleopatra lived closer in time to the Moon landing than to the building of the Great Pyramid of Giza.'],
      f: 'Vikings wore horned helmets into battle.',
      e: 'There is no archaeological evidence of horned Viking battle helmets; the myth came from 19th-century opera costumes.'
    },
    {
      t: ['The shortest war in recorded history lasted under 45 minutes (Anglo-Zanzibar War, 1896).', 'The printing press with movable metal type was popularized in Europe by Johannes Gutenberg around 1440.'],
      f: 'Napoleon Bonaparte was unusually short, standing under five feet tall.',
      e: 'Napoleon was about 5’6"–5’7", which was actually average or slightly above average for a Frenchman of his era.'
    },
    {
      t: ['The Great Wall of China was built over centuries by multiple dynasties.', 'The Rosetta Stone helped scholars decipher Egyptian hieroglyphs.'],
      f: 'The Titanic was the first ship in history to send an SOS distress signal.',
      e: 'Several ships used SOS before the Titanic in 1912, including the SS Slavonia in 1909.'
    },
    {
      t: ['Ancient Romans used concrete that could cure and strengthen underwater.', 'Machu Picchu was built by the Inca Empire in the 15th century.'],
      f: 'Christopher Columbus proved to Europeans that the Earth was round.',
      e: 'Educated Europeans had known the Earth was spherical since ancient Greece; Columbus simply underestimated its circumference.'
    },
    {
      t: ['The Library of Alexandria was one of the largest libraries of the ancient world.', 'Paper was first invented in Han Dynasty China.'],
      f: 'The Declaration of Independence was signed by all delegates on July 4, 1776.',
      e: 'The text was approved on July 4, but most delegates did not actually sign the parchment until August 2, 1776.'
    },
    {
      t: ['The Wright brothers’ first powered flight in 1903 lasted 12 seconds.', 'Alexander the Great was tutored by the philosopher Aristotle.'],
      f: 'Albert Einstein failed mathematics in elementary school.',
      e: 'Einstein excelled at math from a young age and mastered calculus by age 15; the myth came from a misunderstood Swiss grading scale.'
    },
    {
      t: ['The Silk Road connected East Asia with the Mediterranean world for centuries.', 'Pompeii was buried by the eruption of Mount Vesuvius in 79 CE.'],
      f: 'Thomas Edison invented the first electric light bulb from scratch.',
      e: 'Inventors like Humphry Davy and Joseph Swan made earlier incandescent bulbs; Edison perfected a long-lasting, practical commercial version.'
    },
    {
      t: ['The Magna Carta was sealed in England in 1215.', 'Harriet Tubman guided dozens of enslaved people to freedom via the Underground Railroad.'],
      f: 'The medieval period had an average life expectancy of 30 because almost nobody lived past 35.',
      e: 'The low average was heavily skewed by high infant mortality; people who survived childhood routinely lived into their 60s and 70s.'
    },
    {
      t: ['The Berlin Wall fell in November 1989.', 'Ancient Mesopotamia developed one of the earliest writing systems, cuneiform.'],
      f: 'George Washington had a set of dentures carved out of wood.',
      e: 'Washington’s dentures were made from ivory, metal, and animal/human teeth—never wood.'
    },
    {
      t: ['The first modern Olympic Games were held in Athens in 1896.', 'Genghis Khan founded the Mongol Empire in the early 13th century.'],
      f: 'The Statue of Liberty was originally gifted to the United States by Great Britain.',
      e: 'The Statue of Liberty was a gift from France, dedicated in 1886.'
    },
    {
      t: ['Penicillin was discovered accidentally by Alexander Fleming in 1928.', 'The Taj Mahal was commissioned by Mughal emperor Shah Jahan.'],
      f: 'Paul Revere shouted "The British are coming!" throughout his midnight ride.',
      e: 'Colonists still considered themselves British, and the ride was discreet—Revere warned that "the Regulars are coming out."'
    },
    {
      t: ['The Panama Canal officially opened in 1914.', 'Leonardo da Vinci painted the Mona Lisa during the Italian Renaissance.'],
      f: 'Marie Antoinette famously said "Let them eat cake" during the French Revolution.',
      e: 'There is no reliable historical evidence she ever said it; the phrase appeared in Rousseau’s writings when she was still a child.'
    },
    {
      t: ['The Apollo 11 Moon landing took place on July 20, 1969.', 'Samurai were the military nobility of pre-industrial Japan.'],
      f: 'The Eiffel Tower was built as a permanent royal palace for French kings.',
      e: 'It was built as a temporary entrance arch for the 1889 World’s Fair, long after France became a republic.'
    },
    {
      t: ['Sumerians divided the hour into 60 minutes using a base-60 number system.', 'The Gutenberg Bible was one of the first major books printed with movable type in Europe.'],
      f: 'The Great Pyramid of Giza was built by enslaved Israelites.',
      e: 'Archaeological evidence shows the pyramids were built by paid, skilled Egyptian laborers and seasonal workers.'
    }
  ],
  space: [
    {
      t: ['A day on Venus is longer than a year on Venus.', 'Saturn’s average density is lower than that of liquid water.'],
      f: 'Mercury is the hottest planet in our solar system.',
      e: 'Venus is the hottest planet (around 465°C) because its thick carbon dioxide atmosphere traps heat in a runaway greenhouse effect.'
    },
    {
      t: ['Footprints left by Apollo astronauts on the Moon could last millions of years.', 'Jupiter’s Great Red Spot is a giant storm larger than Earth.'],
      f: 'The Great Wall of China is easily visible to the naked eye from the Moon.',
      e: 'The Great Wall is far too narrow to be seen from the Moon—even from low Earth orbit it is nearly impossible to spot unaided.'
    },
    {
      t: ['Sunlight takes roughly 8 minutes and 20 seconds to reach Earth.', 'Olympus Mons on Mars is the tallest known volcano in the solar system.'],
      f: 'The Sun is a giant ball of burning fire fueled by oxygen.',
      e: 'The Sun shines through nuclear fusion—fusing hydrogen into helium—not chemical combustion with oxygen.'
    },
    {
      t: ['Neutron stars are so dense that a teaspoon of their material would weigh billions of tons.', 'Uranus rotates on its side compared to most other planets.'],
      f: 'There is a permanent "dark side" of the Moon that never receives sunlight.',
      e: 'The far side of the Moon gets just as much sunlight as the near side; it simply always faces away from Earth.'
    },
    {
      t: ['Voyager 1 is the farthest human-made object from Earth.', 'Saturn’s moon Titan has liquid methane lakes and rivers.'],
      f: 'A light-year is a unit used to measure time.',
      e: 'A light-year measures distance—the distance light travels in one Earth year (about 9.46 trillion km).'
    },
    {
      t: ['The Milky Way and Andromeda galaxies are on a collision course in about 4.5 billion years.', 'Jupiter has more than 90 confirmed moons.'],
      f: 'Astronauts float on the International Space Station because there is zero gravity there.',
      e: 'Earth’s gravity at the ISS is still about 90% as strong as on the surface; astronauts float because they are in continuous free-fall around Earth.'
    },
    {
      t: ['Pluto was reclassified as a dwarf planet by the IAU in 2006.', 'Mars appears red largely because of iron oxide (rust) on its surface.'],
      f: 'The asteroid belt between Mars and Jupiter is so crowded that spacecraft must constantly dodge rocks.',
      e: 'Asteroids in the belt are typically separated by hundreds of thousands of miles; spacecraft pass through with almost zero risk of collision.'
    },
    {
      t: ['The James Webb Space Telescope observes the universe primarily in infrared light.', 'Halley’s Comet returns to the inner solar system roughly every 75–76 years.'],
      f: 'Black holes are literally giant empty holes that suck in everything in the universe like a vacuum.',
      e: 'Black holes are extremely dense regions of mass; far away, their gravity acts just like any other star of the same mass.'
    },
    {
      t: ['Earth is slightly flattened at the poles and bulges at the equator.', 'Europa, a moon of Jupiter, likely harbors a vast subsurface saltwater ocean.'],
      f: 'Shooting stars are actual stars falling out of the sky.',
      e: 'Shooting stars are meteors—tiny bits of space dust or rock burning up as they enter Earth’s atmosphere.'
    },
    {
      t: ['Neptune was the first planet discovered through mathematical prediction before being seen.', 'The International Space Station orbits Earth roughly 16 times every day.'],
      f: 'The Moon produces its own faint silver light.',
      e: 'The Moon produces no visible light of its own; it shines purely by reflecting sunlight.'
    },
    {
      t: ['Venus rotates in the opposite direction to most planets, so the Sun rises in the west.', 'A solar eclipse happens when the Moon passes between Earth and the Sun.'],
      f: 'Mars has two large spherical moons similar in size to Earth’s Moon.',
      e: 'Mars’s two moons, Phobos and Deimos, are tiny, lumpy, potato-shaped bodies just a few miles wide.'
    },
    {
      t: ['The Hubble Space Telescope was launched in 1990.', 'Supernovae forge many of the heavy elements found in planets and living things.'],
      f: 'Earth is closest to the Sun during the Northern Hemisphere’s summer.',
      e: 'Earth reaches perihelion (closest point to the Sun) in early January; seasons are caused by Earth’s axial tilt, not distance.'
    },
    {
      t: ['Saturn is not the only planet with rings—Jupiter, Uranus, and Neptune also have ring systems.', 'SpaceX’s Falcon 9 was the first orbital-class rocket to land its booster for reuse.'],
      f: 'The North Star (Polaris) is the brightest star in the entire night sky.',
      e: 'Sirius is the brightest star in the night sky; Polaris is famous for its position near the north celestial pole, not its brightness.'
    },
    {
      t: ['The Perseverance rover landed on Mars in February 2021 with the Ingenuity helicopter.', 'Cosmic microwave background radiation is the afterglow of the early universe.'],
      f: 'If you yell in outer space, astronauts nearby can hear you through their helmets.',
      e: 'Because space is a near-vacuum with no air to carry sound waves, astronauts must use radio communication.'
    }
  ]
};
