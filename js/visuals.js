/* =========================================================================
   7. STARFIELD & PARTICLE BURST CANVAS
   ========================================================================= */
const starCanvas = document.getElementById('starfield');
const starCtx = starCanvas.getContext('2d');
let stars = [];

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
}

const partCanvas = document.getElementById('particles-canvas');
const partCtx = partCanvas.getContext('2d');
let particles = [];
let confettiUntil = 0;
let lastConfettiSpawn = 0;

const CONFETTI_PALETTE = ['#fbbf24', '#38bdf8', '#a78bfa', '#34d399', '#f43f5e', '#fde68a'];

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

export function animateVisuals() {
  const now = performance.now();
  if (now < confettiUntil && now - lastConfettiSpawn > 85) {
    lastConfettiSpawn = now;
    spawnConfettiWave();
  }

  starCtx.clearRect(0, 0, starCanvas.width, starCanvas.height);
  stars.forEach(s => {
    s.phase += s.speed;
    const alpha = 0.2 + 0.55 * (0.5 + 0.5 * Math.sin(s.phase));
    starCtx.fillStyle = `rgba(226, 232, 240, ${alpha})`;
    starCtx.fillRect(s.x, s.y, s.size, s.size);
  });

  partCtx.clearRect(0, 0, partCanvas.width, partCanvas.height);
  for (let i = particles.length - 1; i >= 0; i--) {
    const p = particles[i];
    p.x += p.vx;
    p.y += p.vy;
    p.vy += p.gravity ?? 0.12;
    p.rot = (p.rot || 0) + (p.vrot || 0);
    p.life -= p.decay ?? 0.025;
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
  partCtx.globalAlpha = 1;
  requestAnimationFrame(animateVisuals);
}
