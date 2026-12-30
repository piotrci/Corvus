/* =========================================================================
   7. STARFIELD & PARTICLE BURST CANVAS
   Optimized to minimize idle CPU/GPU usage:
   - Pauses completely when the tab is hidden or window loses focus.
   - Caps ambient starfield twinkling to ~15 FPS using setTimeout (instead
     of spinning requestAnimationFrame at 60–144 FPS).
   - Skips clearing/redrawing #particles-canvas whenever no particles exist.
   - Keeps full refresh-rate smoothness during active bursts & confetti.
   ========================================================================= */
const STARFIELD_INTERVAL_MS = 66; // ~15 FPS for gentle ambient twinkle
const FRAME_BASE_MS = 1000 / 60;
const CONFETTI_PALETTE = ['#fbbf24', '#38bdf8', '#a78bfa', '#34d399', '#f43f5e', '#fde68a'];

const starCanvas = document.getElementById('starfield');
const starCtx = starCanvas.getContext('2d');
const partCanvas = document.getElementById('particles-canvas');
const partCtx = partCanvas.getContext('2d');

let stars = [];
let particles = [];
let partCanvasDirty = false;
let confettiUntil = 0;
let lastConfettiSpawn = 0;
let lastStarDrawMs = 0;
let lastTickMs = 0;
let rafId = null;
let idleTimerId = null;
let visualsStarted = false;
let visualsPaused = false;

function prefersReducedMotion() {
  try {
    return typeof window !== 'undefined'
      && typeof window.matchMedia === 'function'
      && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  } catch {
    return false;
  }
}

function clearScheduledFrames() {
  if (rafId !== null) {
    cancelAnimationFrame(rafId);
    rafId = null;
  }
  if (idleTimerId !== null) {
    clearTimeout(idleTimerId);
    idleTimerId = null;
  }
}

function hasActiveParticles(now) {
  return particles.length > 0 || now < confettiUntil;
}

function drawStarfield(now, dtScale) {
  lastStarDrawMs = now;
  starCtx.clearRect(0, 0, starCanvas.width, starCanvas.height);
  for (let i = 0; i < stars.length; i++) {
    const s = stars[i];
    if (dtScale > 0) {
      s.phase += s.speed * dtScale;
    }
    const alpha = Math.round((0.2 + 0.55 * (0.5 + 0.5 * Math.sin(s.phase))) * 100) / 100;
    starCtx.fillStyle = `rgba(226, 232, 240, ${alpha})`;
    starCtx.fillRect(s.x, s.y, s.size, s.size);
  }
}

function drawParticles(now, dtScale) {
  if (now < confettiUntil && now - lastConfettiSpawn > 85) {
    lastConfettiSpawn = now;
    spawnConfettiWave();
  }

  if (particles.length === 0) {
    if (partCanvasDirty) {
      partCtx.clearRect(0, 0, partCanvas.width, partCanvas.height);
      partCanvasDirty = false;
    }
    return;
  }

  partCanvasDirty = true;
  partCtx.clearRect(0, 0, partCanvas.width, partCanvas.height);
  for (let i = particles.length - 1; i >= 0; i--) {
    const p = particles[i];
    p.x += p.vx * dtScale;
    p.y += p.vy * dtScale;
    p.vy += (p.gravity ?? 0.12) * dtScale;
    p.rot = (p.rot || 0) + (p.vrot || 0) * dtScale;
    p.life -= (p.decay ?? 0.025) * dtScale;
    if (p.life <= 0 || p.y > partCanvas.height + 24) {
      particles.splice(i, 1);
    } else {
      partCtx.save();
      partCtx.globalAlpha = Math.max(0, p.life);
      partCtx.fillStyle = p.color;
      partCtx.translate(p.x, p.y);
      if (p.rot) partCtx.rotate(p.rot);
      if (p.shape === 'rect') {
        partCtx.fillRect(-p.size * 0.6, -p.size * 0.35, p.size * 1.2, p.size * 0.7);
      } else if (p.shape === 'diamond') {
        partCtx.rotate(Math.PI / 4);
        partCtx.fillRect(-p.size * 0.45, -p.size * 0.45, p.size * 0.9, p.size * 0.9);
      } else {
        partCtx.fillRect(-p.size * 0.5, -p.size * 0.5, p.size, p.size);
      }
      partCtx.restore();
    }
  }
  if (particles.length === 0) {
    partCanvasDirty = false;
  }
  partCtx.globalAlpha = 1;
}

function scheduleNextFrame(now) {
  if (visualsPaused || !visualsStarted) return;
  clearScheduledFrames();

  if (hasActiveParticles(now)) {
    rafId = requestAnimationFrame(renderFrame);
  } else if (!prefersReducedMotion()) {
    const elapsedSinceStar = now - lastStarDrawMs;
    const delay = Math.max(16, STARFIELD_INTERVAL_MS - elapsedSinceStar);
    idleTimerId = setTimeout(() => {
      idleTimerId = null;
      if (!visualsPaused && visualsStarted) {
        rafId = requestAnimationFrame(renderFrame);
      }
    }, delay);
  }
}

function renderFrame(timestamp) {
  rafId = null;
  if (visualsPaused) return;

  const now = typeof timestamp === 'number' ? timestamp : performance.now();
  const rawDt = lastTickMs > 0 ? now - lastTickMs : FRAME_BASE_MS;
  lastTickMs = now;
  const clampedDt = Math.min(120, Math.max(4, rawDt));
  const dtScale = clampedDt / FRAME_BASE_MS;

  if (lastStarDrawMs === 0 || now - lastStarDrawMs >= STARFIELD_INTERVAL_MS - 4) {
    const starDtScale = lastStarDrawMs > 0
      ? Math.min(8, (now - lastStarDrawMs) / FRAME_BASE_MS)
      : 0;
    drawStarfield(now, prefersReducedMotion() ? 0 : starDtScale);
  }

  drawParticles(now, dtScale);
  scheduleNextFrame(now);
}

function wakeVisuals() {
  if (!visualsStarted || visualsPaused) return;
  if (rafId !== null) return;
  if (idleTimerId !== null) {
    clearTimeout(idleTimerId);
    idleTimerId = null;
  }
  lastTickMs = performance.now();
  rafId = requestAnimationFrame(renderFrame);
}

export function resizeCanvases() {
  starCanvas.width = window.innerWidth;
  starCanvas.height = window.innerHeight;
  partCanvas.width = window.innerWidth;
  partCanvas.height = window.innerHeight;
  stars = Array.from({ length: 75 }, () => ({
    x: Math.random() * starCanvas.width,
    y: Math.random() * starCanvas.height,
    size: Math.random() < 0.7 ? 2 : 3,
    phase: Math.random() * Math.PI * 2,
    speed: 0.015 + Math.random() * 0.03
  }));
  partCanvasDirty = particles.length > 0;
  drawStarfield(performance.now(), 0);
}

export function spawnParticles(color) {
  const cx = window.innerWidth * 0.5;
  const cy = window.innerHeight * 0.42;
  for (let i = 0; i < 28; i++) {
    const angle = Math.random() * Math.PI * 2;
    const speed = 2 + Math.random() * 5.5;
    particles.push({
      x: cx, y: cy,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed - 1.5,
      life: 1,
      decay: 0.025,
      gravity: 0.12,
      size: 3 + Math.random() * 4,
      color: i % 3 === 0 ? '#fbbf24' : color,
      shape: 'square',
      rot: 0,
      vrot: 0
    });
  }
  partCanvasDirty = true;
  wakeVisuals();
}

export function spawnCelebrationBurst({
  x = window.innerWidth * 0.5,
  y = window.innerHeight * 0.42,
  count = 46,
  colors = CONFETTI_PALETTE,
  power = 7.5
} = {}) {
  for (let i = 0; i < count; i++) {
    const angle = Math.random() * Math.PI * 2;
    const speed = 2.2 + Math.random() * power;
    particles.push({
      x,
      y,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed - 2.2,
      life: 1,
      decay: 0.014 + Math.random() * 0.01,
      gravity: 0.14,
      size: 4 + Math.random() * 5,
      color: colors[i % colors.length],
      shape: i % 4 === 0 ? 'diamond' : 'rect',
      rot: Math.random() * Math.PI * 2,
      vrot: (Math.random() - 0.5) * 0.28
    });
  }
  partCanvasDirty = true;
  wakeVisuals();
}

export function startConfettiShower(durationMs = 4200) {
  confettiUntil = Math.max(confettiUntil, performance.now() + durationMs);
  spawnCelebrationBurst({
    x: window.innerWidth * 0.5,
    y: window.innerHeight * 0.45,
    count: 90,
    power: 10.5
  });
  spawnCelebrationBurst({
    x: window.innerWidth * 0.22,
    y: window.innerHeight * 0.35,
    count: 42,
    power: 8.5
  });
  spawnCelebrationBurst({
    x: window.innerWidth * 0.78,
    y: window.innerHeight * 0.35,
    count: 42,
    power: 8.5
  });
}

export function stopConfettiShower() {
  confettiUntil = 0;
}

function spawnConfettiWave() {
  const w = window.innerWidth;
  for (let i = 0; i < 6; i++) {
    particles.push({
      x: Math.random() * w,
      y: -12,
      vx: (Math.random() - 0.5) * 2.6,
      vy: 2.2 + Math.random() * 3.4,
      life: 1,
      decay: 0.0055 + Math.random() * 0.003,
      gravity: 0.035,
      size: 5 + Math.random() * 6,
      color: CONFETTI_PALETTE[Math.floor(Math.random() * CONFETTI_PALETTE.length)],
      shape: Math.random() < 0.3 ? 'diamond' : 'rect',
      rot: Math.random() * Math.PI * 2,
      vrot: (Math.random() - 0.5) * 0.22
    });
  }
}

export function setVisualsPaused(paused) {
  const next = Boolean(paused);
  if (visualsPaused === next) return;
  visualsPaused = next;
  if (visualsPaused) {
    clearScheduledFrames();
  } else if (visualsStarted) {
    lastTickMs = performance.now();
    lastStarDrawMs = 0;
    wakeVisuals();
  }
}

export function animateVisuals() {
  visualsStarted = true;
  if (visualsPaused) return;
  const now = performance.now();
  drawStarfield(now, 0);
  drawParticles(now, 1);
  scheduleNextFrame(now);
}
