/* =========================================================================
   1. SYNTHESIZED WEB AUDIO SOUND EFFECTS
   ========================================================================= */
export const SoundFX = (() => {
  let ctx = null;
  let enabled = localStorage.getItem('corvus_sfx') !== 'off';

  function init() {
    if (!ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) ctx = new AudioCtx();
    }
    if (ctx && ctx.state === 'suspended') ctx.resume();
  }

  function tone(freq, dur, type = 'sine', gainVal = 0.08, delay = 0) {
    if (!enabled) return;
    try {
      init();
      if (!ctx) return;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, ctx.currentTime + delay);
      gain.gain.setValueAtTime(gainVal, ctx.currentTime + delay);
      gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + delay + dur);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(ctx.currentTime + delay);
      osc.stop(ctx.currentTime + delay + dur);
    } catch (e) {}
  }

  return {
    isEnabled: () => enabled,
    toggle: () => {
      enabled = !enabled;
      localStorage.setItem('corvus_sfx', enabled ? 'on' : 'off');
      if (enabled) tone(520, 0.08, 'triangle', 0.07);
      return enabled;
    },
    click: () => tone(440, 0.06, 'triangle', 0.05),
    tick: () => tone(780, 0.04, 'square', 0.03),
    correct: (high) => {
      tone(523.25, 0.12, 'triangle', 0.09, 0);
      tone(659.25, 0.12, 'triangle', 0.09, 0.08);
      tone(783.99, 0.18, 'triangle', 0.1, 0.16);
      if (high) tone(1046.5, 0.25, 'sine', 0.1, 0.24);
    },
    wrong: () => {
      tone(220, 0.16, 'sawtooth', 0.06, 0);
      tone(165, 0.24, 'sawtooth', 0.06, 0.12);
    },
    fanfare: () => {
      [523.25, 659.25, 783.99, 1046.5].forEach((f, i) => tone(f, 0.22, 'triangle', 0.08, i * 0.09));
    }
  };
})();
