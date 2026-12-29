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

  function chord(freqs, dur, type = 'triangle', gainVal = 0.06, delay = 0) {
    freqs.forEach(f => tone(f, dur, type, gainVal, delay));
  }

  return {
    isEnabled: () => enabled,
    unlock: () => init(),
    toggle: () => {
      enabled = !enabled;
      localStorage.setItem('corvus_sfx', enabled ? 'on' : 'off');
      if (enabled) tone(520, 0.08, 'triangle', 0.07);
      return enabled;
    },
    click: () => tone(440, 0.06, 'triangle', 0.05),
    // Playful startled chirp when the user pokes Professor Corvus on the Hub
    poke: () => {
      tone(520, 0.06, 'triangle', 0.058, 0);
      tone(780, 0.08, 'sine', 0.064, 0.055);
      tone(660, 0.09, 'triangle', 0.048, 0.12);
    },
    tick: (sec = 5) => {
      if (sec <= 3) tone(960, 0.055, 'square', 0.0546);
      else if (sec <= 6) tone(780, 0.045, 'square', 0.0442);
      else tone(620, 0.045, 'triangle', 0.0416);
    },
    // Short crisp beep played once when the 15s Perfect window ends (30s left)
    perfectWindowEnd: () => {
      tone(880, 0.09, 'triangle', 0.068, 0);
      tone(660, 0.11, 'sine', 0.052, 0.075);
    },
    // Bright golden-star chime for a Perfect answer (within first 15s, 100 pts)
    perfectAnswer: () => {
      tone(587.33, 0.11, 'triangle', 0.085, 0);     // D5
      tone(880.0, 0.12, 'triangle', 0.09, 0.065);   // A5
      tone(1174.66, 0.16, 'triangle', 0.095, 0.13); // D6
      chord([1174.66, 1479.98, 1760.0], 0.36, 'sine', 0.052, 0.2);
      tone(2349.32, 0.28, 'sine', 0.032, 0.26);     // D7 sparkle
    },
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
    },
    // Celebratory fanfare for a Clean Sheet (7/7 correct, mixed speeds) (~1.5s)
    cleanSheet: () => {
      tone(523.25, 0.14, 'triangle', 0.085, 0.0);    // C5
      tone(659.25, 0.14, 'triangle', 0.085, 0.1);    // E5
      tone(783.99, 0.16, 'triangle', 0.09, 0.2);     // G5
      chord([1046.5, 1318.5], 0.36, 'triangle', 0.06, 0.32);
      tone(880.0, 0.14, 'triangle', 0.08, 0.56);     // A5
      tone(987.77, 0.14, 'triangle', 0.085, 0.68);   // B5
      tone(261.63, 0.85, 'triangle', 0.06, 0.82);    // C4 bass
      chord([523.25, 659.25, 783.99, 1046.5], 0.8, 'triangle', 0.05, 0.82);
      tone(1567.98, 0.55, 'sine', 0.036, 0.9);       // G6 shimmer
    },
    // Short upbeat rising chime for 3-in-a-row streak (~0.75s)
    streak: () => {
      const notes = [523.25, 659.25, 783.99, 1046.5, 1318.5];
      notes.forEach((f, i) => {
        const t = i * 0.085;
        tone(f, 0.2, 'triangle', 0.085, t);
        if (i >= 3) tone(f * 2, 0.18, 'sine', 0.035, t + 0.02);
      });
      chord([1046.5, 1318.5, 1568.0], 0.38, 'sine', 0.045, 0.36);
    },
    // Short heroic chordal jingle for answering a "hard" question correctly (~0.95s)
    hardWin: () => {
      tone(293.66, 0.18, 'triangle', 0.075, 0);    // D4
      tone(369.99, 0.18, 'triangle', 0.075, 0.08); // F#4
      tone(440.0, 0.22, 'triangle', 0.08, 0.16);   // A4
      chord([587.33, 880.0], 0.34, 'triangle', 0.065, 0.26); // D5 + A5
      tone(1174.66, 0.42, 'sine', 0.05, 0.42);     // D6 shimmer
      chord([587.33, 739.99, 880.0, 1174.66], 0.52, 'triangle', 0.042, 0.44);
    },
    // Grand extended celebration jingle for 7/7 Perfect Flight (~2.6s)
    perfectFlight: () => {
      // Opening drum/sparkle pickup
      tone(392.0, 0.14, 'triangle', 0.08, 0.0);    // G4
      tone(523.25, 0.14, 'triangle', 0.085, 0.11); // C5
      tone(659.25, 0.14, 'triangle', 0.09, 0.22);  // E5
      tone(783.99, 0.26, 'triangle', 0.095, 0.33); // G5
      // Bass grounding under brass-like hit
      tone(196.0, 0.34, 'sawtooth', 0.035, 0.33);  // G3
      // Quick triumphant call
      tone(659.25, 0.12, 'triangle', 0.085, 0.58); // E5
      tone(783.99, 0.12, 'triangle', 0.09, 0.7);   // G5
      tone(987.77, 0.14, 'triangle', 0.09, 0.82);  // B5
      // Peak golden fanfare arpeggio
      const arp = [1046.5, 1318.5, 1567.98, 2093.0];
      arp.forEach((f, i) => tone(f, 0.32, 'sine', 0.05, 0.96 + i * 0.075));
      // Warm sustained bass + triumphant major chord
      tone(130.81, 1.35, 'triangle', 0.07, 0.96);  // C3
      chord([261.63, 392.0, 523.25], 0.95, 'triangle', 0.045, 0.96);
      // Secondary joyful lift (F -> G -> C resolution)
      chord([523.25, 698.46, 880.0], 0.32, 'triangle', 0.055, 1.38);  // F
      chord([587.33, 783.99, 987.77], 0.32, 'triangle', 0.055, 1.66); // G
      // Final grand shimmering major-9th resolve
      tone(130.81, 1.0, 'triangle', 0.065, 1.94);  // C3
      chord([261.63, 523.25, 659.25, 783.99], 0.95, 'triangle', 0.048, 1.94);
      chord([1046.5, 1174.66, 1318.5, 1567.98], 0.9, 'sine', 0.032, 2.0);
    }
  };
})();
