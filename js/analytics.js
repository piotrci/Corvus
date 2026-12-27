/* =========================================================================
   ANALYTICS — Lightweight, Cookieless Umami Cloud Event Wrapper
   Safe no-op when Umami is not configured, blocked, or disabled (?test=...).
   ========================================================================= */

let analyticsEnabled = true;
let activeMs = 0;
let visibleSince = null;
let flightsCompleted = 0;
let sessionSent = false;
let initialized = false;

export function setAnalyticsEnabled(enabled) {
  analyticsEnabled = Boolean(enabled);
}

export function trackEvent(name, data = undefined) {
  if (!analyticsEnabled || !name) return;
  try {
    const tracker = window.umami;
    if (!tracker || typeof tracker.track !== 'function') return;
    if (data && typeof data === 'object') {
      const cleaned = {};
      for (const [k, v] of Object.entries(data)) {
        if (v !== undefined && v !== null && v !== '') {
          cleaned[k] = v;
        }
      }
      tracker.track(name, cleaned);
    } else {
      tracker.track(name);
    }
  } catch {
    // Analytics must never interrupt gameplay
  }
}

export function recordFlightCompleted() {
  flightsCompleted += 1;
}

function flushVisibleTime() {
  if (visibleSince !== null) {
    activeMs += Math.max(0, Date.now() - visibleSince);
    visibleSince = null;
  }
}

function sendSessionEnd() {
  if (!analyticsEnabled || sessionSent) return;
  flushVisibleTime();
  const activeSec = Math.round(activeMs / 1000);
  if (activeSec < 5 && flightsCompleted === 0) return;
  sessionSent = true;
  trackEvent('session_end', {
    active_sec: activeSec,
    flights_completed: flightsCompleted
  });
}

export function initAnalytics() {
  if (initialized) return;
  initialized = true;

  if (document.visibilityState === 'visible') {
    visibleSince = Date.now();
  }

  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') {
      if (visibleSince === null) visibleSince = Date.now();
      sessionSent = false;
    } else {
      flushVisibleTime();
    }
  });

  window.addEventListener('pagehide', sendSessionEnd);
}
