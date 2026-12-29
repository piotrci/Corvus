/* =========================================================================
   AUTO-UPDATE — Zero-Build version.json Watcher & Cache-Busted Reload
   Safely detects new GitHub Pages deploys without interrupting active flights.
   ========================================================================= */

export const UPDATE_CHECK_INTERVAL_MS = 10 * 60 * 1000; // 10 min while visible
export const MIN_CHECK_GAP_MS = 30 * 1000; // Avoid hammering on rapid tab switches
export const RELOAD_GUARD_KEY = 'corvus_update_reload_sha_v1';

const SHA_RE = /^[0-9a-f]{7,40}$/i;

export function normalizeVersionPayload(data) {
  if (!data || typeof data !== 'object') return null;
  const rawSha = typeof data.sha === 'string' ? data.sha.trim() : '';
  const rawShort = typeof data.shortSha === 'string' ? data.shortSha.trim() : '';
  const sha = SHA_RE.test(rawSha) ? rawSha.toLowerCase() : (SHA_RE.test(rawShort) ? rawShort.toLowerCase() : '');
  const shortSha = rawShort && SHA_RE.test(rawShort)
    ? rawShort.toLowerCase()
    : (sha ? sha.slice(0, 7) : 'local');
  const builtAt = typeof data.builtAt === 'string' ? data.builtAt.trim() : '';
  return {
    sha,
    shortSha,
    rawSha,
    builtAt,
    isDeploySha: Boolean(sha)
  };
}

export function isNewVersionAvailable(currentSha, remoteSha) {
  if (typeof currentSha !== 'string' || typeof remoteSha !== 'string') return false;
  const cur = currentSha.trim().toLowerCase();
  const rem = remoteSha.trim().toLowerCase();
  if (!SHA_RE.test(cur) || !SHA_RE.test(rem)) return false;
  return cur !== rem;
}

export function canTriggerAutoReload(targetSha, storage) {
  if (!targetSha || !storage) return false;
  try {
    const prev = storage.getItem(RELOAD_GUARD_KEY);
    return !prev || prev.toLowerCase() !== String(targetSha).toLowerCase();
  } catch {
    return false;
  }
}

export function markReloadAttempt(targetSha, storage) {
  if (!targetSha || !storage) return;
  try {
    storage.setItem(RELOAD_GUARD_KEY, String(targetSha).toLowerCase());
  } catch {}
}

export function clearReloadAttemptIfMatched(currentSha, storage) {
  if (!currentSha || !storage) return false;
  try {
    const prev = storage.getItem(RELOAD_GUARD_KEY);
    if (prev && prev.toLowerCase() === String(currentSha).toLowerCase()) {
      storage.removeItem(RELOAD_GUARD_KEY);
      return true;
    }
  } catch {}
  return false;
}

export function buildCacheBustedUrl(currentHref, shortSha) {
  const url = new URL(String(currentHref));
  const tag = (typeof shortSha === 'string' && SHA_RE.test(shortSha.trim()))
    ? shortSha.trim().toLowerCase().slice(0, 7)
    : String(Date.now());
  url.searchParams.set('v', tag);
  return url.toString();
}

export function stripUpdateQueryParam(windowObj) {
  try {
    const loc = windowObj?.location;
    const hist = windowObj?.history;
    if (!loc || !hist || typeof hist.replaceState !== 'function') return false;
    const url = new URL(loc.href);
    if (!url.searchParams.has('v')) return false;
    url.searchParams.delete('v');
    hist.replaceState(hist.state ?? null, '', url.toString());
    return true;
  } catch {
    return false;
  }
}

export function shouldReloadImmediately({ isInGameplay = false, isSplashOpen = false, isModalOpen = false } = {}) {
  return !isInGameplay && !isSplashOpen && !isModalOpen;
}

export function createAutoUpdater({
  onVersionInfo = () => {},
  onUpdateAvailable = () => {},
  isSafeToReload = () => true,
  fetchImpl = (...args) => fetch(...args),
  storage = typeof sessionStorage !== 'undefined' ? sessionStorage : null,
  windowObj = typeof window !== 'undefined' ? window : null,
  documentObj = typeof document !== 'undefined' ? document : null,
  nowFn = () => Date.now(),
  intervalMs = UPDATE_CHECK_INTERVAL_MS,
  minCheckGapMs = MIN_CHECK_GAP_MS
} = {}) {
  let initialVersion = null;
  let pendingVersion = null;
  let lastCheckMs = 0;
  let inFlight = null;
  let intervalId = null;
  let started = false;
  let autoReloadDisabledForSha = null;

  function applyUpdate({ manual = false } = {}) {
    if (!pendingVersion || !windowObj?.location) return false;
    const targetSha = pendingVersion.sha;
    if (!manual) {
      if (autoReloadDisabledForSha === targetSha || !canTriggerAutoReload(targetSha, storage)) {
        return false;
      }
      autoReloadDisabledForSha = targetSha;
      markReloadAttempt(targetSha, storage);
    } else {
      markReloadAttempt(targetSha, storage);
    }
    const nextUrl = buildCacheBustedUrl(windowObj.location.href, pendingVersion.shortSha);
    if (typeof windowObj.location.replace === 'function') {
      windowObj.location.replace(nextUrl);
    } else {
      windowObj.location.href = nextUrl;
    }
    return true;
  }

  function maybeApplyPendingOnSafeBoundary() {
    if (!pendingVersion) return false;
    if (!isSafeToReload()) return false;
    return applyUpdate({ manual: false });
  }

  async function checkVersion({ force = false, trigger = 'manual' } = {}) {
    if (windowObj?.navigator && windowObj.navigator.onLine === false) {
      return { status: 'offline' };
    }
    const now = nowFn();
    if (!force && lastCheckMs > 0 && now - lastCheckMs < minCheckGapMs) {
      return { status: 'throttled', pendingVersion };
    }
    if (inFlight) return inFlight;

    lastCheckMs = now;
    inFlight = (async () => {
      try {
        const res = await fetchImpl(`version.json?t=${now}`, { cache: 'no-store' });
        if (!res || !res.ok) return { status: 'unavailable' };
        const raw = await res.json();
        const info = normalizeVersionPayload(raw);
        if (!info) return { status: 'invalid' };

        if (!initialVersion) {
          initialVersion = info;
          if (info.isDeploySha) {
            clearReloadAttemptIfMatched(info.sha, storage);
          }
          onVersionInfo(info);
          return { status: 'initialized', version: info };
        }

        if (!info.isDeploySha || !initialVersion.isDeploySha) {
          return { status: 'unchanged', version: info };
        }

        if (!isNewVersionAvailable(initialVersion.sha, info.sha)) {
          return { status: 'unchanged', version: info };
        }

        pendingVersion = info;
        const canAuto = (trigger === 'visibility' || trigger === 'interval' || trigger === 'safe-nav')
          && isSafeToReload()
          && autoReloadDisabledForSha !== info.sha
          && canTriggerAutoReload(info.sha, storage);

        if (canAuto) {
          applyUpdate({ manual: false });
          return { status: 'reloading', version: info };
        }

        onUpdateAvailable(info, { trigger });
        return { status: 'update-available', version: info };
      } catch {
        return { status: 'error' };
      } finally {
        inFlight = null;
      }
    })();

    return inFlight;
  }

  function handleVisibilityChange() {
    if (documentObj && documentObj.visibilityState === 'visible') {
      checkVersion({ trigger: 'visibility' });
    }
  }

  function start() {
    if (started) return;
    started = true;
    if (documentObj && typeof documentObj.addEventListener === 'function') {
      documentObj.addEventListener('visibilitychange', handleVisibilityChange);
    }
    if (windowObj && typeof windowObj.setInterval === 'function' && intervalMs > 0) {
      intervalId = windowObj.setInterval(() => {
        if (!documentObj || documentObj.visibilityState === 'visible') {
          checkVersion({ trigger: 'interval' });
        }
      }, intervalMs);
    }
  }

  function stop() {
    started = false;
    if (documentObj && typeof documentObj.removeEventListener === 'function') {
      documentObj.removeEventListener('visibilitychange', handleVisibilityChange);
    }
    if (intervalId !== null && windowObj && typeof windowObj.clearInterval === 'function') {
      windowObj.clearInterval(intervalId);
      intervalId = null;
    }
  }

  return {
    checkVersion,
    applyUpdate,
    maybeApplyPendingOnSafeBoundary,
    start,
    stop,
    getState: () => ({ initialVersion, pendingVersion })
  };
}
