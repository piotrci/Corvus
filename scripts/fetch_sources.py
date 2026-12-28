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

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
from quality_guards import has_blocking_source_issue  # noqa: E402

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
    "Proverbs": "history",
    "Misquotations": "popculture",
    "Myths and Fairytales": "history",
    "Mandela Effect": "popculture",
}

WIKIPEDIA_CATEGORY_SECTIONS = {
    "physics": {
        "allow": ("physics", "chemistry and materials science"),
        "deny": ("human body", "health", "medicine", "biology", "invertebrate", "vertebrate", "plant", "animal", "economics", "geography", "law", "crime", "food", "cooking", "psychology", "brain", "nutrition", "astronomy", "space", "computing", "internet", "software", "disease", "toxicology", "senses", "skin", "sexuality", "mental"),
    },
    "animals": {
        "allow": ("biology", "mammals", "birds", "other vertebrates", "invertebrates", "evolution and ecology", "paleontology"),
        "deny": ("human body", "disease", "nutrition", "sexuality", "skin", "mental", "psychology", "toxicology", "plants", "economics", "geography", "physics", "astronomy", "computing"),
    },
    "tech": {
        "allow": ("computing and the internet", "inventions", "transportation", "weapons"),
        "deny": ("human body", "health", "biology", "invertebrate", "vertebrate", "plant", "economics", "geography", "food", "disease"),
    },
    "space": {
        "allow": ("astronomy and spaceflight",),
        "deny": ("human body", "health", "biology", "economics", "geography", "food", "disease"),
    },
    "history": {
        "allow": ("ancient history", "ancient rome", "middle ages", "europe", "vikings", "early modern", "north america", "asia", "modern", "united states"),
        "deny": ("see also", "references", "external links", "notes", "sources"),
    },
    "popculture": {
        "allow": ("fine arts", "film and television", "literature", "music", "classical music", "popular music", "sports", "video games"),
        "deny": ("see also", "references", "external links", "notes", "religion", "buddhism", "christianity", "islam", "judaism", "law", "crime", "business", "food", "microwave", "language"),
    },
}

HEALTH_ONLY_RE = re.compile(
    r"\b(vein|veins|deoxygenated|artery|arteries|swallow|swallowed|fatal|die|death|dying|sleep|sleeping|health|medical|medicine|disease|cancer|common cold|virus|bacteria|infection|symptom|symptoms|osteoarthritis|knuckle|knuckles|arthritis|digestive|genetic|allergy|vitamin|toxic|poison|nutrition|human body|fan death|watermelon seed)\b",
    re.I,
)

ANIMAL_TERMS_RE = re.compile(
    r"\b(animal|animals|mammal|mammals|bird|birds|fish|insect|insects|shark|sharks|bat|bats|goldfish|ostrich|ostriches|penguin|penguins|evolution|zoology|dinosaur|dinosaurs|whale|whales|dog|dogs|cat|cats|elephant|elephants|bull|bulls|snake|snakes|spider|spiders|frog|frogs|mouse|mice|chameleon|chameleons|earthworm|octopus|octopuses|raven|ravens|crow|crows|camel|camels|porcupine|tarantula|bee|bees|bear|bears|lion|lions|tiger|tigers|dolphin|dolphins|lemming|lemmings|sloth|koala|platypus)\b",
    re.I,
)

HISTORY_MILITARY_RE = re.compile(
    r"\b(spartan|spartans|persian|thermopylae|army|battle|soldier|soldiers|war|empire|viking|vikings|roman|romans|egypt|egyptian|napoleon|columbus|titanic|aztec|declaration of independence|medieval|renaissance|dynasty|pharaoh|gladiator|pilgrims|salem|witch trials|president|george washington|lincoln|cleopatra|caesar)\b",
    re.I,
)

POP_FOLKLORE_RE = re.compile(
    r"\b(film|movie|movies|music|musical|television|tv show|literature|video game|video games|arts|culture|quote|quotes|opera|comic|comics|novel|sport|sports|disney|snow white|star wars|darth vader|beatles|sherlock|oscar|academy award|nintendo|mario|pac-man|pikachu|tetris|minecraft|elvis|chaplin|monopoly|jaws|wizard of oz|psycho|shakespeare|picasso|van gogh|beethoven|mozart|frankenstein)\b",
    re.I,
)

FOOD_MYTH_RE = re.compile(
    r"\b(cookie|cookies|twinkies|chili|pepper|meat|peaches|searing|msg|sugar|chocolate|cheese|sushi|pasta|carrot|carrots|alcohol|coffee|tea|wine|beer)\b",
    re.I,
)

SPACE_TERMS_RE = re.compile(
    r"\b(astronomy|space|spaceflight|planet|planets|sun|moon|lunar|galaxy|galaxies|solar|star|stars|nasa|orbit|orbital|comet|apollo|black hole|mars|venus|jupiter|saturn|mercury|neptune|uranus|pluto|asteroid|meteorite|constellation|telescope|hubble|polaris|supernova|eclipse|light-year|milky way)\b",
    re.I,
)

TECH_TERMS_RE = re.compile(
    r"\b(computing|computer|computers|internet|web|website|software|hardware|technology|wi-fi|wifi|electronics|programming|code|algorithm|cpu|linux|windows|macos|apple|google|microsoft|bitcoin|blockchain|email|sms|qwerty|fiber-optic|smartphone|megapixel|battery|incognito|browser|malware|encryption|transistor|tcp/ip|unicode|javascript|java)\b",
    re.I,
)

PHYSICS_TERMS_RE = re.compile(
    r"\b(physics|chemistry|gravity|light|sound|quantum|magnet|magnets|atom|atoms|electricity|electric|voltage|current|circuit|temperature|relativity|boil|boils|boiling|radiation|lightning|penny|terminal velocity|vacuum|prism|wavelength|frequency|photon|electron|proton|neutron|heat|freeze|freezing|friction|energy|acceleration|momentum|density|buoyancy|coriolis|laser|superconductor|doppler|rainbow|meteor|adiabatic|compression|inertia|pressure|pendulum|conductivity|diamond|graphite|entropy|superfluid)\b",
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
        "Piezoelectricity", "Diffraction", "Interference_(wave_propagation)", "Boyle%27s_law",
        "Archimedes%27_principle", "Faraday%27s_law_of_induction", "Fluid_dynamics", "Viscosity",
        "Entropy", "Kinetic_energy", "Thermal_conductivity", "Black-body_radiation",
        "Wave%E2%80%93particle_duality", "Standing_wave", "Shock_wave", "Magnetic_levitation",
        "Optics", "Electromagnetism", "Fluid_mechanics", "Classical_mechanics", "Thermodynamic_equilibrium",
        "Special_relativity", "Quantum_entanglement", "Pascal%27s_law", "Hooke%27s_law",
        "Ohm%27s_law", "Coulomb%27s_law", "Snell%27s_law", "Charles%27s_law",
        "Gauss%27s_law", "Lenz%27s_law", "Coriolis_force", "Centrifugal_force",
        "Gyroscope", "Prism", "Scattering", "Rayleigh_scattering", "Dispersion_(optics)",
        "Fiber_optics", "Polarizer", "Capacitor", "Inductor", "Resistor",
        "Semiconductor", "Supercapacitor", "Plasma_globe", "Tesla_coil", "Van_de_Graaff_generator",
        "Pendulum", "Harmonic_oscillator", "Resonance", "Ultrasonics", "Infrasound",
        "Mach_number", "Sonic_boom", "Surface_tension", "Capillary_action", "Sublimation_(phase_transition)",
        "Latent_heat", "Specific_heat_capacity", "Conduction", "Convection", "Thermal_radiation",
        "Photon", "Electron", "Proton", "Neutron", "Quark", "Lepton", "Neutrino", "Boson", "Fermion",
        "Antimatter", "Positron", "Particle_accelerator", "Large_Hadron_Collider", "Nuclear_fusion",
        "Radioactive_decay", "Half-life", "Gamma_ray", "X-ray", "Infrared", "Ultraviolet",
        "Electromagnetic_spectrum", "Ferromagnetism", "Paramagnetism", "Diamagnetism", "Hall_effect",
    ],
    "animals": [
        "Octopus", "Raven", "Axolotl", "Tardigrade", "Platypus", "Peregrine_falcon",
        "Mantis_shrimp", "Honey_bee", "Sea_otter", "Blue_whale", "Cheetah", "Albatross",
        "Cuttlefish", "Narwhal", "Capybara", "Hummingbird", "Komodo_dragon", "Lyrebird",
        "Archerfish", "Bombardier_beetle", "Naked_mole-rat", "Pangolin", "Red_panda",
        "Snow_leopard", "Sloth", "Polar_bear", "Giraffe", "Hippopotamus", "Wombat",
        "Flamingo", "Orca", "Basking_shark", "Hammerhead_shark", "Sperm_whale", "Vampire_bat",
        "Barn_owl", "Kiwi_(bird)", "Kakapo", "Echidna", "Electric_eel", "Leafcutter_ant",
        "Monarch_butterfly", "Sea_horse", "Mimic_octopus", "Emperor_penguin", "Meerkat",
        "Beluga_whale", "Humpback_whale", "Giant_squid", "Colossal_squid", "Nautilus",
        "Great_white_shark", "Whale_shark", "Manta_ray", "Moray_eel", "Clownfish",
        "Anglerfish", "Pufferfish", "Flying_fish", "Coelacanth", "Pistol_shrimp",
        "Coconut_crab", "Horseshoe_crab", "Portuguese_man_o%27_war", "Turritopsis_dohrnii",
        "Box_jellyfish", "Sea_urchin", "Starfish", "Common_crow", "Eurasian_magpie",
        "African_grey_parrot", "Keas", "Secretarybird", "Shoebill", "Cassowary",
        "Harpy_eagle", "Golden_eagle", "Wandering_albatross", "Arctic_tern", "Swift_(bird)",
        "Woodpecker", "Puffin", "Pelican", "Ostrich", "Emu", "Peafowl", "Toucan",
        "Chameleon", "Gila_monster", "Gecko", "Green_sea_turtle", "Leatherback_sea_turtle",
        "Saltwater_crocodile", "Gharial", "King_cobra", "Rattlesnake", "Poison_dart_frog",
        "Giant_salamander", "African_elephant", "Asian_elephant", "Rhinoceros", "Zebra",
        "Okapi", "Tapir", "Quokka", "Koala", "Tasmanian_devil", "Kangaroo", "Sugar_glider",
        "Aardvark", "Armadillo", "Giant_anteater", "Fennec_fox", "Arctic_fox", "Wolverine",
        "Honey_badger", "Snowshoe_hare", "Pika", "Flying_squirrel", "Beaver",
    ],
    "tech": [
        "Transistor", "World_Wide_Web", "Internet_protocol_suite", "Unicode", "Grace_Hopper",
        "Public-key_cryptography", "Solid-state_drive", "Moore%27s_law", "Alan_Turing",
        "Ada_Lovelace", "ENIAC", "Apollo_Guidance_Computer", "ARPANET", "Ethernet",
        "USB", "Bluetooth", "GPS", "QR_code", "MP3", "JPEG", "ASCII", "UTF-8",
        "Fiber-optic_communication", "Capacitive_sensing", "RAM", "Flash_memory",
        "Graphical_user_interface", "Unix", "Linux", "Git", "HTTP", "HTTPS", "DNS",
        "Firewall_(computing)", "Botnet", "Zero-day_(computing)", "Quantum_computing",
        "Integrated_circuit", "Microprocessor", "Vacuum_tube", "Punch_card", "Optical_disc",
        "Li-Fi", "Near-field_communication", "Touchscreen", "OLED",
        "Tim_Berners-Lee", "Vint_Cerf", "Bob_Kahn", "Linus_Torvalds", "Dennis_Ritchie",
        "Ken_Thompson", "Donald_Knuth", "John_von_Neumann", "Claude_Shannon", "Charles_Babbage",
        "MOSFET", "CMOS", "GPU", "CPU_cache", "Virtual_memory", "Operating_system",
        "Compiler", "Interpreter_(computing)", "Kernel_(operating_system)", "File_system",
        "Relational_database", "SQL", "NoSQL", "JSON", "XML", "HTML", "CSS",
        "JavaScript", "Python_(programming_language)", "C_(programming_language)", "COBOL",
        "Fortran", "Assembly_language", "Machine_code", "Binary_code", "Hexadecimal",
        "IPv4", "IPv6", "UDP", "TCP", "TLS", "SSH", "SMTP", "IMAP", "FTP",
        "BGP", "NAT", "VPN", "TOR_(network)", "World_Wide_Web_Consortium",
        "Wi-Fi", "5G", "LTE_(telecommunication)", "RFID", "HDMI", "DisplayPort",
        "NVMe", "RAID", "ECC_memory", "Open_source", "GNU_Project", "Free_software",
        "RSA_cryptosystem", "AES", "SHA-256", "Blockchain", "Cryptocurrency",
        "Barcode", "PNG", "FLAC", "ZIP_(file_format)", "PDF", "Emoji", "CAPTCHA",
    ],
    "popculture": [
        "Toy_Story", "Tetris", "Academy_Awards", "The_Beatles", "Donkey_Kong",
        "Pac-Man", "Super_Mario_Bros.", "Pong", "Minecraft", "Star_Wars",
        "The_Empire_Strikes_Back", "Jaws_(film)", "Psycho_(1960_film)", "The_Wizard_of_Oz_(1939_film)",
        "Jurassic_Park_(film)", "Citizen_Kane", "Casablanca_(film)", "Snow_White_and_the_Seven_Dwarfs_(1937_film)",
        "Spirited_Away", "Parasite_(2019_film)", "Thriller_(album)", "The_Dark_Side_of_the_Moon",
        "Abbey_Road", "Bohemian_Rhapsody", "Grammy_Award", "Beethoven", "Wolfgang_Amadeus_Mozart",
        "Sherlock_Holmes", "Frankenstein", "Dracula", "William_Shakespeare", "Mona_Lisa",
        "The_Starry_Night", "Vincent_van_Gogh", "Pablo_Picasso", "Monopoly_(game)",
        "Chess", "Olympic_Games", "World_Cup", "The_Lord_of_the_Rings", "Studio_Ghibli",
        "PlayStation", "Game_Boy", "Super_Nintendo_Entertainment_System",
        "Back_to_the_Future", "The_Godfather", "Pulp_Fiction", "The_Matrix",
        "Blade_Runner", "Alien_(film)", "2001:_A_Space_Odyssey", "Raiders_of_the_Lost_Ark",
        "E.T._the_Extra-Terrestrial", "The_Lion_King", "Shrek", "Finding_Nemo",
        "My_Neighbor_Totoro", "Princess_Mononoke", "Akira_(1988_film)", "Seven_Samurai",
        "Singing_in_the_Rain", "Some_Like_It_Hot", "The_Shining_(film)", "Vertigo_(film)",
        "Rolling_Stones", "Queen_(band)", "David_Bowie", "Michael_Jackson", "Elvis_Presley",
        "Bob_Dylan", "Aretha_Franklin", "Miles_Davis", "Johann_Sebastian_Bach",
        "Fr%C3%A9d%C3%A9ric_Chopin", "Antonio_Vivaldi", "Pyotr_Ilyich_Tchaikovsky",
        "The_Rolling_Stones", "Led_Zeppelin", "Nirvana_(band)", "Daft_Punk",
        "Nintendo_64", "Nintendo_Switch", "Atari_2600", "Sega_Genesis", "Space_Invaders",
        "The_Legend_of_Zelda", "Pok%C3%A9mon", "Sonic_the_Hedgehog", "Doom_(1993_video_game)",
        "Street_Fighter_II", "Portal_(video_game)", "Grand_Theft_Auto", "Half-Life_(video_game)",
        "Scrabble", "Go_(game)", "Dungeons_%26_Dragons", "Rubiks_Cube",
        "The_Great_Gatsby", "1984_(novel)", "Pride_and_Prejudice", "Moby-Dick",
        "The_Odyssey", "Don_Quixote", "Alice%27s_Adventures_in_Wonderland", "The_Hobbit",
        "Leonardo_da_Vinci", "Michelangelo", "Sistine_Chapel_ceiling", "The_Scream",
        "Guernica_(Picasso)", "The_Last_Supper_(Leonardo)", "Louvre",
        "Baseball", "Basketball", "Ice_hockey", "Tennis", "Formula_One",
    ],
    "history": [
        "Rosetta_Stone", "Printing_press", "Antikythera_mechanism", "Library_of_Alexandria",
        "Silk_Road", "Great_Pyramid_of_Giza", "Great_Wall_of_China", "Colosseum",
        "Pompeii", "Machu_Picchu", "Terracotta_Army", "Magna_Carta", "Black_Death",
        "Age_of_Discovery", "Industrial_Revolution", "Apollo_11", "Berlin_Wall",
        "Suez_Canal", "Panama_Canal", "RMS_Titanic", "Statue_of_Liberty", "Eiffel_Tower",
        "Stonehenge", "Parthenon", "Petra", "Angkor_Wat", "Maya_civilization", "Aztec_Empire",
        "Inca_Empire", "Roman_Empire", "Byzantine_Empire", "Ottoman_Empire", "Mongol_Empire",
        "Viking_Age", "Tang_dynasty", "Meiji_Restoration", "French_Revolution", "American_Revolution",
        "Anglo-Zanzibar_War", "Gutenberg_Bible", "Hammurabi%27s_Code", "Pharos_of_Alexandria",
        "Dead_Sea_Scrolls", "Bayeux_Tapestry", "Magellan_expedition",
        "Han_dynasty", "Ming_dynasty", "Qin_dynasty", "Song_dynasty", "Maurya_Empire",
        "Gupta_Empire", "Achaemenid_Empire", "Alexander_the_Great", "Carthage",
        "Punic_Wars", "Julius_Caesar", "Augustus", "Constantinople", "Hagia_Sophia",
        "Acropolis_of_Athens", "Delphic_oracle", "Hanging_Gardens_of_Babylon", "Mesopotamia",
        "Sumer", "Cuneiform", "Phoenicia", "Babylon", "Assyria", "Hittites",
        "Kingdom_of_Kush", "Great_Zimbabwe", "Timbuktu", "Mali_Empire", "Mansa_Musa",
        "Axumite_Empire", "Moai", "Easter_Island", "Chichen_Itza", "Teotihuacan",
        "Olmec", "Nazca_lines", "Mesa_Verde", "Cahokia", "Minoan_civilization",
        "Mycenaean_Greece", "Roman_Republic", "Hadrian%27s_Wall", "Pantheon,_Rome",
        "Forbidden_City", "Taj_Mahal", "Alhambra", "Notre-Dame_de_Paris", "Westminster_Abbey",
        "Tower_of_London", "Palace_of_Versailles", "Kremlin", "Red_Square",
        "Renaissance", "Age_of_Enlightenment", "Scientific_Revolution", "Reformation",
        "Hundred_Years%27_War", "Thirty_Years%27_War", "Napoleonic_Wars", "Crimean_War",
        "American_Civil_War", "Louisiana_Purchase", "Gold_Rush", "Transcontinental_Railroad",
        "Wright_brothers", "Kitty_Hawk", "Channel_Tunnel", "Empire_State_Building",
    ],
    "space": [
        "Venus", "Olympus_Mons", "Voyager_1", "Neutron_star", "Europa_(moon)",
        "Great_Red_Spot", "Kuiper_belt", "Titan_(moon)", "Enceladus", "Io_(moon)",
        "Ganymede_(moon)", "Phobos_(moon)", "Deimos_(moon)", "Saturn", "Rings_of_Saturn",
        "Jupiter", "Mars", "Mercury_(planet)", "Uranus", "Neptune", "Pluto", "Ceres_(dwarf_planet)",
        "Halley%27s_Comet", "Oort_cloud", "Asteroid_belt", "Proxima_Centauri", "Sirius",
        "Betelgeuse", "Polaris", "Andromeda_Galaxy", "Milky_Way", "Sagittarius_A*",
        "Black_hole", "Event_horizon", "Supernova", "Pulsar", "White_dwarf", "Red_giant",
        "Hubble_Space_Telescope", "James_Webb_Space_Telescope", "International_Space_Station",
        "Voyager_2", "Cassini%E2%80%93Huygens", "New_Horizons", "Perseverance_(rover)", "Ingenuity_(helicopter)",
        "Cosmic_microwave_background", "Solar_eclipse", "Kuiper_cliff",
        "Solar_System", "Exoplanet", "Nebula", "Magnetosphere", "Comet",
        "Sun", "Moon", "Callisto_(moon)", "Triton_(moon)", "Charon_(moon)",
        "Eris_(dwarf_planet)", "Haumea", "Makemake", "Vesta", "Bennu", "Ryugu",
        "Valles_Marineris", "Hellas_Planitia", "Mons_Huygens", "South_Pole%E2%80%93Aitken_basin",
        "Solar_wind", "Solar_flare", "Coronal_mass_ejection", "Sunspot", "Aurora",
        "Heliosphere", "Lagrange_point", "Roche_limit", "Tidal_locking", "Orbital_resonance",
        "Redshift", "Hubble%27s_law", "Dark_matter", "Dark_energy", "Cosmic_inflation",
        "Big_Bang", "Quasar", "Blazar", "Magnetar", "Brown_dwarf", "Protostar",
        "Planetary_nebula", "Crab_Nebula", "Orion_Nebula", "Pillars_of_Creation",
        "Triangulum_Galaxy", "Large_Magellanic_Cloud", "Local_Group", "Virgo_Supercluster",
        "Curiosity_(rover)", "Opportunity_(rover)", "Spirit_(rover)", "InSight",
        "Juno_(spacecraft)", "Galileo_(spacecraft)", "Pioneer_10", "Parker_Solar_Probe",
        "OSIRIS-REx", "Rosetta_(spacecraft)", "Kepler_space_telescope", "TESS",
        "Chandra_X-ray_Observatory", "Spitzer_Space_Telescope", "Arecibo_Observatory",
        "Lunar_eclipse", "Transit_of_Venus", "Perihelion", "Astronomical_unit", "Parsec",
        "Light-year", "Escape_velocity", "Geostationary_orbit", "Low_Earth_orbit",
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
    if FOOD_MYTH_RE.search(low):
        return "food"
    if HEALTH_ONLY_RE.search(low):
        if ANIMAL_TERMS_RE.search(low):
            return "animals"
        return "biology-health"
    if POP_FOLKLORE_RE.search(low):
        return "popculture"
    if HISTORY_MILITARY_RE.search(low):
        return "history"
    if SPACE_TERMS_RE.search(low):
        return "space"
    if ANIMAL_TERMS_RE.search(low):
        return "animals"
    if TECH_TERMS_RE.search(low):
        return "tech"
    if PHYSICS_TERMS_RE.search(low):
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
        # Even inside allowed sections (like "Chemistry and materials science"), filter out health/body bleed
        if target_category == "physics" and HEALTH_ONLY_RE.search(item["text"]):
            continue
        if target_category and cat != target_category:
            continue
        blocked, _reason = has_blocking_source_issue(item["text"], is_prose_source=True)
        if blocked:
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
        b_q, _ = has_blocking_source_issue(question, is_prose_source=True)
        b_best, _ = has_blocking_source_issue(best, is_prose_source=False)
        clean_incorrect = [x for x in incorrect if not has_blocking_source_issue(x, is_prose_source=False)[0]]
        if b_q or b_best or not clean_incorrect:
            continue
        candidates.append({
            "source": "truthfulqa",
            "license": "Apache-2.0",
            "suggestedCategory": cat,
            "section": raw_cat,
            "question": question,
            "bestAnswer": best,
            "incorrectAnswers": clean_incorrect[:4],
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
        blocked, _reason = has_blocking_source_issue(stmt, is_prose_source=False)
        if blocked:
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


TOPIC_GENERIC_WORDS = {
    "law", "effect", "principle", "theory", "model", "system", "period",
    "empire", "dynasty", "war", "wars", "revolution", "canal", "wall",
    "river", "sea", "ocean", "lake", "mount", "mountain", "park", "city",
    "island", "star", "planet", "moon", "nebula", "galaxy", "comet", "belt",
    "cloud", "space", "telescope", "observatory", "probe", "rover", "mission",
    "program", "computer", "computing", "language", "protocol", "format",
    "code", "algorithm", "network", "memory", "drive", "disc", "film",
    "movie", "album", "song", "band", "game", "novel", "book", "opera",
    "symphony", "award", "awards", "games", "cup", "history", "battle",
    "treaty", "era", "age", "ancient", "modern", "great", "new", "old",
    "first", "second", "third", "black", "white", "red", "blue", "green",
    "giant", "dwarf", "solar", "lunar", "national", "world", "international",
}


def mentions_topic(sentence: str, title: str) -> bool:
    """Return True if sentence explicitly names its Wikipedia article topic."""
    base = re.sub(r"\s*\([^)]*\)\s*$", "", (title or "")).strip()
    if not base:
        return True
    sent_low = sentence.lower()
    raw_tokens = [w for w in WORD_RE.findall(base.lower()) if len(w) >= 3 and w not in STOPWORDS]
    if not raw_tokens:
        # Short titles like "Io", "Go", "AI", "C"
        short = base.split(",")[0].strip().lower()
        return bool(short and re.search(rf"\b{re.escape(short)}\b", sent_low))
    distinctive = [w for w in raw_tokens if w not in TOPIC_GENERIC_WORDS]
    required = distinctive if distinctive else raw_tokens
    return any(re.search(rf"\b{re.escape(tok)}(?:s|es|ed|ing|an|ian|ic|n)?\b", sent_low) for tok in required)


def fetch_wiki_facts(
    limit: int,
    timeout: float,
    target_category: str | None = None,
    max_per_article: int = 6,
) -> list[dict]:
    """Fetch crisp standalone factual sentences from authoritative Wikipedia topic articles."""
    cats = [target_category] if target_category in CATEGORY_FACT_TOPICS else list(CATEGORY_FACT_TOPICS.keys())
    results: list[dict] = []
    seen_sents: set[str] = set()
    for cid in cats:
        topics = CATEGORY_FACT_TOPICS[cid]
        for i in range(0, len(topics), 20):
            chunk = [urllib.parse.unquote(t) for t in topics[i:i + 20]]
            api_url = (
                "https://en.wikipedia.org/w/api.php?"
                + urllib.parse.urlencode({
                    "action": "query",
                    "prop": "extracts",
                    "exintro": "1",
                    "explaintext": "1",
                    "exsentences": "8",
                    "redirects": "1",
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
                per_art = 0
                # Split sentences without breaking on middle initials ("H.") or abbreviations ("e.g.", "Dr.")
                for raw_sent in re.split(r"(?<=[.!?])(?<!\b[A-Z]\.)(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bSt\.)(?<!\bMrs\.)\s+(?=[A-Z])", extract):
                    sent = clean_text(raw_sent)
                    if not (45 <= len(sent) <= 195):
                        continue
                    if re.match(
                        r"^(It |Its |This |They |These |That |Those |He |She |His |Her |Thus,|Therefore,|Hence,|However,|Since the |For example,|In addition,|The redirection|The study of the|After |Before |In \d{4}, (he|she|it|they)\b)",
                        sent,
                    ):
                        continue
                    if re.search(r"\b(involved|aforementioned|former|latter|above-mentioned|below-mentioned|in this manner|in this way)\b", sent, re.I):
                        continue
                    if re.search(r"\((?:pl\.|plural|pronounced|lit\.|also called|from Greek|from Latin)", sent, re.I):
                        continue
                    if len(sent.split()) < 8 or not sent.endswith("."):
                        continue
                    if not mentions_topic(sent, title):
                        continue
                    blocked, _reason = has_blocking_source_issue(sent, is_prose_source=False)
                    if blocked:
                        continue
                    key = sent.lower()
                    if key in seen_sents:
                        continue
                    seen_sents.add(key)
                    results.append({
                        "source": "wikipedia-facts",
                        "license": "CC-BY-SA-4.0",
                        "suggestedCategory": cid,
                        "topic": title,
                        "statement": sent,
                        "label": "true",
                        "sourceUrl": url,
                    })
                    per_art += 1
                    if len(results) >= limit:
                        return results
                    if per_art >= max_per_article:
                        break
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
    parser.add_argument("--total", type=int, default=None, help="With source=all, target total items by topping up with wikipedia-facts")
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
            src_limit = args.limit
            if args.total is not None and args.source == "all":
                if src == "facts":
                    remaining = max(0, args.total - len(candidates))
                    if remaining == 0:
                        print("Skipping facts: already hit --total target.")
                        continue
                    src_limit = remaining
                else:
                    # Pull up to args.total misconceptions across myth sources first
                    src_limit = min(args.limit, max(0, args.total - len(candidates)))
                    if src_limit == 0:
                        continue
            batch = fetchers[src](src_limit, args.timeout, target_category=args.category)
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
