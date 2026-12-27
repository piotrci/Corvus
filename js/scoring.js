/* =========================================================================
   5. GAME STATE & SCORING LOGIC
   ========================================================================= */
export const TOTAL_TIME = 45.0;

export function calcPoints(timeRemaining) {
  if (timeRemaining <= 0) return 0;
  return Math.round(20 + 80 * Math.min(1, timeRemaining / Math.max(1, TOTAL_TIME - 2.0)));
}

export function getTier(pts) {
  if (pts >= 90) return { name: 'APEX CORVID', cls: 'tier-apex', emoji: '🟨', color: '#fbbf24' };
  if (pts >= 75) return { name: 'RAZOR BEAK', cls: 'tier-razor', emoji: '🟪', color: '#a78bfa' };
  if (pts >= 55) return { name: 'NIGHT SCOUT', cls: 'tier-scout', emoji: '🟦', color: '#38bdf8' };
  if (pts >= 35) return { name: 'PERCH WATCHER', cls: 'tier-perch', emoji: '🟩', color: '#34d399' };
  if (pts >= 20) return { name: 'LAST FEATHER', cls: 'tier-feather', emoji: '🟧', color: '#f59e0b' };
  return { name: 'FOOLED!', cls: 'tier-miss', emoji: '🟥', color: '#f43f5e' };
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

export function pickQuote(type) {
  const arr = QUOTES[type];
  return arr[Math.floor(Math.random() * arr.length)];
}
