/* =========================================================================
   5. GAME STATE & SCORING LOGIC
   ========================================================================= */
export const TOTAL_TIME = 45.0;
export const PERFECT_WINDOW = 15.0; // Full 100 pts when answered within first 15s (remaining >= 30s)

export function isPerfectAnswer(timeRemaining) {
  return timeRemaining >= Math.max(0, TOTAL_TIME - PERFECT_WINDOW);
}

export function calcPoints(timeRemaining) {
  if (timeRemaining <= 0) return 0;
  const decayWindow = Math.max(1, TOTAL_TIME - PERFECT_WINDOW); // 30.0s remaining
  if (timeRemaining >= decayWindow) return 100;
  // Cap at 99 outside the 15s Perfect window so pts === 100 strictly equals Perfect
  return Math.min(99, Math.round(20 + 80 * Math.max(0, timeRemaining / decayWindow)));
}

export const SPEED_TIER_LEGEND = [
  { key: 'perfect', label: '100 (≤15s)', name: 'Perfect', emoji: '⭐', color: '#fbbf24', cls: 'tier-perfect' },
  { key: 'apex', label: '90–99', name: 'Apex Corvid', emoji: '🟩', color: '#22c55e', cls: 'tier-apex' },
  { key: 'razor', label: '75–89', name: 'Razor Beak', emoji: '🟨', color: '#facc15', cls: 'tier-razor' },
  { key: 'scout', label: '55–74', name: 'Night Scout', emoji: '🟧', color: '#f97316', cls: 'tier-scout' },
  { key: 'perch', label: '35–54', name: 'Perch Watcher', emoji: '🟦', color: '#38bdf8', cls: 'tier-perch' },
  { key: 'feather', label: '20–34', name: 'Last Feather', emoji: '🟪', color: '#a78bfa', cls: 'tier-feather' },
  { key: 'miss', label: 'Miss', name: 'Fooled / Timeout', emoji: '❌', color: '#f43f5e', cls: 'tier-miss' }
];

export function getTier(pts) {
  if (pts >= 100) return { name: 'PERFECT!', cls: 'tier-perfect', emoji: '⭐', color: '#fbbf24' };
  if (pts >= 90) return { name: 'APEX CORVID', cls: 'tier-apex', emoji: '🟩', color: '#22c55e' };
  if (pts >= 75) return { name: 'RAZOR BEAK', cls: 'tier-razor', emoji: '🟨', color: '#facc15' };
  if (pts >= 55) return { name: 'NIGHT SCOUT', cls: 'tier-scout', emoji: '🟧', color: '#f97316' };
  if (pts >= 35) return { name: 'PERCH WATCHER', cls: 'tier-perch', emoji: '🟦', color: '#38bdf8' };
  if (pts >= 20) return { name: 'LAST FEATHER', cls: 'tier-feather', emoji: '🟪', color: '#a78bfa' };
  return { name: 'FOOLED!', cls: 'tier-miss', emoji: '❌', color: '#f43f5e' };
}

export function getAltitudeZone(meters) {
  if (meters >= 6500) return 'Starlight Apex';
  if (meters >= 5000) return 'Aurora Canopy';
  if (meters >= 3000) return 'Twilight Stratosphere';
  if (meters >= 1500) return 'Moonlit Clouds';
  return 'Library Rooftops';
}

export function getOverallRank(score) {
  if (score >= 630) return 'APEX STARLIGHT CORVID';
  if (score >= 520) return 'AURORA NAVIGATOR';
  if (score >= 400) return 'TWILIGHT SCHOLAR';
  if (score >= 250) return 'MOONLIT SCOUT';
  return 'ROOFTOP FLEDGLING';
}

export const QUOTES = {
  thinking: [
    'Inspect all three statements closely—only ONE is a lie.',
    'Adjusting my spectacles... which fact doesn’t quite fly?',
    'Two ironclad truths, one clever fib. Choose wisely!'
  ],
  urgent: [
    'Tick-tock, time flies! Pick the lie!',
    'Feathers up! Less than six seconds left!'
  ],
  soaring: [
    'Caw-rect! Sharp eyes, scholar!',
    'Brilliant deduction! Catching an updraft!',
    'No fib gets past those talons!'
  ],
  ruffled: [
    'Not quite—that one’s pure birdbrain fiction.',
    'Ruffled my feathers! That lie slipped right past us.',
    'Even wise ravens get fooled now and then.'
  ]
};

export const DISAPPOINTED_BUBBLES = [
  'Professor Corvus is disappointed.',
  'Professor Corvus sighs softly behind his spectacles.',
  'Professor Corvus expected sharper eyes on that one.',
  'Professor Corvus is quietly ruffling his feathers.',
  'Professor Corvus adjusts his glasses in dismay.',
  'Professor Corvus lowers his beak in sorrow.',
  'Professor Corvus mourns the lost altitude.',
  'Professor Corvus gives a gentle, disappointed hoot.',
  'Professor Corvus stares mournfully into the clouds.',
  'Professor Corvus notes this setback in his ledger.',
  'Professor Corvus hides a tiny tear beneath his wing.',
  'Professor Corvus shakes his head with scholarly regret.'
];

export const HUB_POKE_PHRASES = [
  // Generic professorial wit & encouragement (12)
  'Ahem! Kindly direct those taps toward the lies, not my plumage.',
  'Easy now—these spectacles are heirloom brass, scholar!',
  'Splendid curiosity! Now apply it to today’s flight paths.',
  'A sharp beak catches the worm; a sharper mind catches the lie.',
  'Two truths, one fib. Do keep the faculty entertained.',
  'My feathers are impeccably ordered—unlike some hasty guesses.',
  'Do not judge a raven by his bowtie; judge him by his syllabus.',
  'Coffee is optional; skepticism is strictly mandatory.',
  'Even the finest scholars double-check before locking an answer.',
  'Tapping the professor yields bonus wisdom—not bonus points!',
  'Confidence is charming; verification is tenured.',
  'Ah, an eager pupil! Shall we debunk something delightful?',

  // Category invitations covering all 10 enabled categories (16)
  'Care to test your intuition against Newton in Physics today?',
  'Atoms and relativity await in Physics—do mind the quantum quirks.',
  'The Animals flight beckons! Even clever corvids hide a few fibs.',
  'Careful in Animals—nature is stranger than most fiction.',
  'Step into Tech, scholar. Spot the bug hidden in plain sight.',
  'Algorithms never lie, though my Tech trivia certainly does.',
  'Pop Culture is in session—let us separate canon from rumor.',
  'Lights, camera, falsehood! Give Pop Culture a scholarly spin.',
  'Ancient empires await in History. Question every chronicler!',
  'Those who skip History are doomed to pick the wrong statement.',
  'The cosmos calls in Space! Mind the gravity of each claim.',
  'Chart a course through Space—no telescope required today.',
  'Cleared for takeoff in Aviation! Watch out for crosswind myths.',
  'Check your instruments and try Aviation—smooth skies ahead.',
  'Feeling bold? Flat Earth Science is strictly all-hard terrain.',
  'Globe Model Challenge awaits—only seasoned navigators survive!',

  // Remaining category invitations + WW2 (2)
  'History turns sharply in World War 2—verify every dispatch.',
  'World War 2 History demands a cool head and a sharp eye.',

  // Accomplishment dares (10)
  'Dare to claim a ⭐ Perfect Answer? Beat the 15-second chime!',
  'First 15 seconds, full 100 points. Show me your reflexes!',
  'A 🛡️ Clean Sheet demands all seven lies caught. Ready?',
  'Seven for seven earns a Clean Sheet—no ruffled feathers allowed.',
  'The fabled 👑 Ultimate Flight: 700/700. Think you have it?',
  'Seven golden ⭐ stars in one run—immortalize your record!',
  '7,000 meters crowns the Starlight Apex. Care to ascend?',
  'Protect that Daily Streak! A wise bird flies every single UTC day.',
  'Already finished a Daily? Endless Practice keeps talons sharp.',
  'Your global percentile awaits. Climb a notch above the flock!'
];

export function pickQuote(type) {
  const arr = QUOTES[type];
  return arr[Math.floor(Math.random() * arr.length)];
}

let lastDisappointedIdx = -1;
export function pickDisappointedBubble() {
  if (DISAPPOINTED_BUBBLES.length <= 1) return DISAPPOINTED_BUBBLES[0] || '';
  let idx = Math.floor(Math.random() * DISAPPOINTED_BUBBLES.length);
  if (idx === lastDisappointedIdx) {
    idx = (idx + 1 + Math.floor(Math.random() * (DISAPPOINTED_BUBBLES.length - 1))) % DISAPPOINTED_BUBBLES.length;
  }
  lastDisappointedIdx = idx;
  return DISAPPOINTED_BUBBLES[idx];
}

const recentPokeIndices = [];
export function pickHubPokePhrase(randFn = Math.random) {
  const total = HUB_POKE_PHRASES.length;
  if (total === 0) return '';
  if (total === 1) return HUB_POKE_PHRASES[0];
  const maxRecent = Math.min(8, total - 1);
  let idx = Math.floor(randFn() * total);
  for (let tries = 0; tries < 12 && recentPokeIndices.includes(idx); tries++) {
    idx = (idx + 1 + Math.floor(randFn() * (total - 1))) % total;
  }
  if (recentPokeIndices.includes(idx)) {
    idx = (recentPokeIndices[recentPokeIndices.length - 1] + 1) % total;
  }
  recentPokeIndices.push(idx);
  while (recentPokeIndices.length > maxRecent) recentPokeIndices.shift();
  return HUB_POKE_PHRASES[idx];
}
