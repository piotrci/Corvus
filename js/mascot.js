/* =========================================================================
   2. PROFESSOR CORVUS SVG MASCOT GENERATOR
   ========================================================================= */
export function renderCorvusSVG(state = 'idle', size = 84) {
  const sweat = state === 'urgent'
    ? `<path d="M74 28 C74 28 79 35 76 38 C73 41 70 37 74 28 Z" fill="#38bdf8"/>`
    : '';

  const isCelebration = state === 'streak' || state === 'heroic' || state === 'champion';
  const isHappy = isCelebration || state === 'soaring';

  const aura = state === 'streak'
    ? `<circle class="raven-aura" cx="50" cy="52" r="42" fill="none" stroke="#fbbf24" stroke-width="2.5" stroke-dasharray="6 5" opacity="0.85"/>`
    : state === 'heroic'
    ? `<circle class="raven-aura" cx="50" cy="52" r="42" fill="none" stroke="#a78bfa" stroke-width="2.8" stroke-dasharray="10 4" opacity="0.9"/>
       <circle class="raven-aura-inner" cx="50" cy="52" r="36" fill="none" stroke="#38bdf8" stroke-width="1.6" opacity="0.7"/>`
    : state === 'champion'
    ? `<circle class="raven-aura" cx="50" cy="52" r="45" fill="rgba(251,191,36,0.09)" stroke="#fbbf24" stroke-width="2.8" stroke-dasharray="8 4" opacity="0.95"/>`
    : '';

  const crown = state === 'champion'
    ? `<g class="raven-crown">
         <polygon points="34,25 36,11 43,19 50,8 57,19 64,11 66,25" fill="#fbbf24" stroke="#f59e0b" stroke-width="1.5" stroke-linejoin="round"/>
         <circle cx="50" cy="8" r="2.2" fill="#38bdf8"/>
         <circle cx="36" cy="11" r="1.8" fill="#f43f5e"/>
         <circle cx="64" cy="11" r="1.8" fill="#34d399"/>
       </g>`
    : '';

  const sparkles = state === 'soaring'
    ? `<g class="raven-sparkles" fill="#34d399">
         <polygon points="14,18 16,23 21,25 16,27 14,32 12,27 7,25 12,23" fill="#fbbf24"/>
         <polygon points="86,15 88,19 92,21 88,23 86,27 84,23 80,21 84,19" fill="#38bdf8"/>
         <polygon points="15,74 17,77 20,79 17,81 15,84 13,81 10,79 13,77" fill="#34d399"/>
         <polygon points="85,73 87,76 90,78 87,80 85,83 83,80 80,78 83,76" fill="#fde68a"/>
       </g>`
    : state === 'streak'
    ? `<g class="raven-sparkles" fill="#fbbf24">
         <polygon points="12,18 15,24 21,26 15,29 12,35 9,29 3,26 9,24"/>
         <polygon points="88,16 90,21 96,23 90,26 88,31 86,26 80,23 86,21"/>
         <polygon points="84,74 86,78 90,80 86,82 84,86 82,82 78,80 82,78" fill="#f59e0b"/>
       </g>`
    : state === 'heroic'
    ? `<g class="raven-sparkles" fill="#a78bfa">
         <polygon points="14,16 17,22 23,24 17,27 14,33 11,27 5,24 11,22"/>
         <polygon points="86,18 89,23 94,25 89,27 86,32 83,27 78,25 83,23" fill="#38bdf8"/>
         <polygon points="16,74 18,78 22,80 18,82 16,86 14,82 10,80 14,78" fill="#fbbf24"/>
       </g>`
    : state === 'champion'
    ? `<g class="raven-sparkles">
         <polygon points="10,16 13,22 19,24 13,27 10,33 7,27 1,24 7,22" fill="#fbbf24"/>
         <polygon points="90,14 93,20 99,22 93,25 90,31 87,25 81,22 87,20" fill="#38bdf8"/>
         <polygon points="12,72 14,77 19,79 14,81 12,86 10,81 5,79 10,77" fill="#34d399"/>
         <polygon points="88,72 90,77 95,79 90,81 88,86 86,81 81,79 86,77" fill="#a78bfa"/>
         <polygon points="50,1 52,4 55,5 52,6 50,9 48,6 45,5 48,4" fill="#fde68a"/>
       </g>`
    : '';

  const tear = state === 'ruffled'
    ? `<path class="raven-tear" d="M36 44 C36 44 39.2 49 36.8 51.4 C34.5 53.5 32.5 50.2 36 44 Z" fill="#60a5fa" opacity="0.92"/>`
    : '';

  const sigh = state === 'ruffled'
    ? `<g class="raven-sigh" stroke="#64748b" stroke-width="2" stroke-linecap="round" fill="none" opacity="0.8">
         <path d="M77 22 Q82 18 80 12"/>
         <path d="M84 26 Q89 22 87 16"/>
         <path d="M18 16 L18 22 M24 12 L24 18" stroke="#60a5fa" opacity="0.7"/>
       </g>`
    : state === 'poked'
    ? `<g class="raven-ruffle-marks" stroke="#fbbf24" stroke-width="2.4" stroke-linecap="round" fill="none">
         <path d="M14 28 L6 23"/>
         <path d="M13 36 L4 36"/>
         <path d="M86 28 L94 23"/>
         <path d="M87 36 L96 36"/>
         <text x="50" y="13" text-anchor="middle" font-family="monospace" font-weight="900" font-size="14" fill="#fde047" stroke="none">!</text>
       </g>`
    : '';

  const eyes = state === 'ruffled'
    ? `<line x1="36" y1="40.5" x2="45" y2="37.5" stroke="#cbd5e1" stroke-width="2.4" stroke-linecap="round"/>
       <line x1="64" y1="40.5" x2="55" y2="37.5" stroke="#cbd5e1" stroke-width="2.4" stroke-linecap="round"/>
       <path d="M37 43 Q41 45 45 43" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-linecap="round"/>
       <path d="M55 43 Q59 45 63 43" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-linecap="round"/>`
    : state === 'poked'
    ? `<g class="raven-eye-group">
         <path d="M34 32.5 Q41 28 46.5 31.5" fill="none" stroke="#fbbf24" stroke-width="2" stroke-linecap="round"/>
         <path d="M53.5 33.5 Q59 31.5 66 32.5" fill="none" stroke="#fbbf24" stroke-width="2" stroke-linecap="round"/>
         <circle cx="41" cy="40" r="4.8" fill="#ffffff"/>
         <circle cx="59" cy="40" r="4.8" fill="#ffffff"/>
         <g class="raven-pupils">
           <circle cx="41" cy="40" r="2.0" fill="#0b0e1a"/>
           <circle cx="59" cy="40" r="2.0" fill="#0b0e1a"/>
           <circle cx="42" cy="38.8" r="0.8" fill="#ffffff"/>
           <circle cx="60" cy="38.8" r="0.8" fill="#ffffff"/>
         </g>
       </g>`
    : state === 'urgent'
    ? `<circle cx="41" cy="40" r="4.5" fill="#ffffff"/><circle cx="41" cy="40" r="2" fill="#0b0e1a"/>
       <circle cx="59" cy="40" r="4.5" fill="#ffffff"/><circle cx="59" cy="40" r="2" fill="#0b0e1a"/>`
    : isHappy
    ? `<path d="M36 42 Q41 35 46 42" fill="none" stroke="#eef2ff" stroke-width="2.4" stroke-linecap="round"/>
       <path d="M54 42 Q59 35 64 42" fill="none" stroke="#eef2ff" stroke-width="2.4" stroke-linecap="round"/>`
    : `<circle cx="41" cy="40" r="3.2" fill="#eef2ff"/>
       <circle cx="59" cy="40" r="3.2" fill="#eef2ff"/>
       <g class="raven-idle-pupils">
         <circle cx="41" cy="40" r="1.25" fill="#0b0e1a"/>
         <circle cx="59" cy="40" r="1.25" fill="#0b0e1a"/>
       </g>`;

  const wingStroke = state === 'streak'
    ? '#fbbf24'
    : state === 'poked'
    ? '#fde047'
    : state === 'heroic'
    ? '#a78bfa'
    : state === 'champion'
    ? '#fde68a'
    : state === 'soaring'
    ? '#34d399'
    : state === 'ruffled'
    ? '#64748b'
    : '#38bdf8';

  return `
    <svg class="raven-svg raven-state-${state}" width="${size}" height="${size}" viewBox="0 0 100 100" aria-label="Professor Corvus">
      ${aura}
      ${sparkles}
      ${sigh}
      <g class="raven-body-group">
        <!-- Wings -->
        <path class="raven-wing-left" d="M35 54 C18 52 12 66 20 76 C26 72 32 68 37 64 Z" fill="#1e243d" stroke="${wingStroke}" stroke-width="1.6"/>
        <path class="raven-wing-right" d="M65 54 C82 52 88 66 80 76 C74 72 68 68 63 64 Z" fill="#1e243d" stroke="${wingStroke}" stroke-width="1.6"/>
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
          ${crown}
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
          ${tear}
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
