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
      size: 3 + Math.random() * 4,
      color: i % 3 === 0 ? '#fbbf24' : color
    });
  }
}

export function animateVisuals() {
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
    p.vy += 0.12;
    p.life -= 0.025;
    if (p.life <= 0) {
      particles.splice(i, 1);
    } else {
      partCtx.globalAlpha = p.life;
      partCtx.fillStyle = p.color;
      partCtx.fillRect(p.x, p.y, p.size, p.size);
    }
  }
  partCtx.globalAlpha = 1;
  requestAnimationFrame(animateVisuals);
}
