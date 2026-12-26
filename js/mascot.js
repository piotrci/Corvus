/* =========================================================================
   2. PROFESSOR CORVUS SVG MASCOT GENERATOR
   ========================================================================= */
export function renderCorvusSVG(state = 'idle', size = 84) {
  const sweat = state === 'urgent'
    ? `<path d="M74 28 C74 28 79 35 76 38 C73 41 70 37 74 28 Z" fill="#38bdf8"/>`
    : '';
  const sparkles = state === 'soaring'
    ? `<g fill="#fbbf24">
         <polygon points="14,20 16,25 21,27 16,29 14,34 12,29 7,27 12,25"/>
         <polygon points="86,16 88,20 92,22 88,24 86,28 84,24 80,22 84,20"/>
       </g>`
    : '';
  const eyes = state === 'ruffled'
    ? `<line x1="36" y1="39" x2="45" y2="41" stroke="#eef2ff" stroke-width="2.5" stroke-linecap="round"/>
       <line x1="64" y1="39" x2="55" y2="41" stroke="#eef2ff" stroke-width="2.5" stroke-linecap="round"/>`
    : state === 'urgent'
    ? `<circle cx="41" cy="40" r="4.5" fill="#ffffff"/><circle cx="41" cy="40" r="2" fill="#0b0e1a"/>
       <circle cx="59" cy="40" r="4.5" fill="#ffffff"/><circle cx="59" cy="40" r="2" fill="#0b0e1a"/>`
    : `<circle cx="41" cy="40" r="3.2" fill="#eef2ff"/><circle cx="42" cy="39" r="1.2" fill="#0b0e1a"/>
       <circle cx="59" cy="40" r="3.2" fill="#eef2ff"/><circle cx="60" cy="39" r="1.2" fill="#0b0e1a"/>`;

  return `
    <svg class="raven-svg raven-state-${state}" width="${size}" height="${size}" viewBox="0 0 100 100" aria-label="Professor Corvus">
      ${sparkles}
      <g class="raven-body-group">
        <!-- Wings -->
        <path class="raven-wing-left" d="M35 54 C18 52 12 66 20 76 C26 72 32 68 37 64 Z" fill="#1e243d" stroke="#38bdf8" stroke-width="1.4"/>
        <path class="raven-wing-right" d="M65 54 C82 52 88 66 80 76 C74 72 68 68 63 64 Z" fill="#1e243d" stroke="#38bdf8" stroke-width="1.4"/>
        <!-- Body -->
        <ellipse cx="50" cy="66" rx="19" ry="21" fill="#151a2e" stroke="#2e3961" stroke-width="1.8"/>
        <!-- Chest Sheen -->
        <ellipse cx="50" cy="68" rx="11" ry="13" fill="#202847"/>
        <!-- Scholar Bowtie -->
        <polygon points="43,58 50,62 43,66" fill="#f43f5e"/>
        <polygon points="57,58 50,62 57,66" fill="#f43f5e"/>
        <circle cx="50" cy="62" r="2.2" fill="#fbbf24"/>
        <!-- Head Group -->
        <g class="raven-head-group">
          <!-- Scholar Tuft -->
          <path d="M46 21 L42 12 L50 18 L55 11 L54 21 Z" fill="#1e243d"/>
          <!-- Head -->
          <circle cx="50" cy="40" r="18" fill="#151a2e" stroke="#2e3961" stroke-width="1.8"/>
          <!-- Eyes -->
          ${eyes}
          <!-- Gold Round Glasses -->
          <g class="raven-glasses">
            <circle cx="41" cy="40" r="7.5" fill="rgba(56,189,248,0.12)" stroke="#fbbf24" stroke-width="2.2"/>
            <circle cx="59" cy="40" r="7.5" fill="rgba(56,189,248,0.12)" stroke="#fbbf24" stroke-width="2.2"/>
            <line x1="48.5" y1="40" x2="51.5" y2="40" stroke="#fbbf24" stroke-width="2.2"/>
            <path d="M36 37 L39 35" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round" opacity="0.75"/>
            <path d="M54 37 L57 35" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round" opacity="0.75"/>
          </g>
          <!-- Beak -->
          <polygon points="46,46 54,46 50,55" fill="#fbbf24" stroke="#d97706" stroke-width="1"/>
          ${sweat}
        </g>
        <!-- Feet -->
        <path d="M42 86 L40 93 M42 86 L44 93 M58 86 L56 93 M58 86 L60 93" stroke="#fbbf24" stroke-width="2.2" stroke-linecap="round"/>
      </g>
    </svg>
  `;
}
