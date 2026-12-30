/* =========================================================================
   CLOUD STATS — Anonymous Identity, Proof-of-Work & Cached D1 Telemetry Client
   Zero-build ES module compatible with GitHub Pages and scripts/bank_tool.py.
   ========================================================================= */

export const CLOUD_STATS_ENDPOINT = "https://corvus-stats.corvus-expert.workers.dev";

const UID_STORAGE_KEY = "corvus_cloud_uid_v1";
const USERNAME_STORAGE_KEY = "corvus_cloud_username_v1";
const STATS_CACHE_KEY = "corvus_cloud_stats_cache_v1";

const UUID_V4_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const USERNAME_RE = /^[A-Za-z0-9 #-]{3,40}$/;
const CHALLENGE_ID_RE = /^[a-zA-Z0-9_-]{1,80}$/;
const PUZZLE_ID_RE = /^[a-z]{2,5}-[0-9]{4,}$/;

const KNOWN_CLOUD_CATEGORIES = new Set([
  "physics",
  "animals",
  "tech",
  "popculture",
  "history",
  "space",
  "aviation",
  "flat-earth-science",
  "globe-model-challenge",
  "ww2",
  "mixed",
  "custom"
]);

const VALID_MODES = new Set(["daily", "endless", "challenge", "archive"]);

const ADJECTIVES = [
  "Quantum", "Astro", "Cosmic", "Nebula", "Photon", "Orbital", "Relativistic", "Spectral",
  "Kinetic", "Magnetic", "Thermal", "Cryo", "Solar", "Lunar", "Stellar", "Galactic",
  "Binary", "Recursive", "Boolean", "Fractal", "Heuristic", "Algorithmic", "Encrypted", "Silicon",
  "Bionic", "Cellular", "Fossil", "Tectonic", "Volcanic", "Glacial", "Abyssal", "Pelagic",
  "Jurassic", "Cambrian", "Nocturnal", "Clever", "Nimble", "Skeptical", "Bookish", "Archival",
  "Brass", "Obsidian", "Gilded", "Velvet", "Electric", "Sonic", "Atomic", "Isotope",
  "Curious", "Mythic"
];

const NOUNS = [
  "Raven", "Crow", "Magpie", "Jackdaw", "Rook", "Jay", "Owl", "Falcon",
  "Kestrel", "Albatross", "Puffin", "Penguin", "Octopus", "Nautilus", "Trilobite", "Narwhal",
  "Quark", "Boson", "Neutrino", "Pulsar", "Quasar", "Comet", "Supernova", "Magnetar",
  "Prism", "Pendulum", "Telescope", "Astrolabe", "Sextant", "Compass", "Barometer", "Gyroscope",
  "Cipher", "Kernel", "Compiler", "Bytecode", "Router", "Server", "Pixel", "Vector",
  "Scholar", "Curator", "Archivist", "Alchemist", "Geometer", "Botanist", "Physicist", "Navigator",
  "Fossil", "Feather"
];

let cloudStatsEnabled = true;
const memoryStorage = new Map();
const submittedSessionIds = new Set();
const reportedFeedbackKeys = new Set();
let memoryStatsCache = null;
let inFlightStatsPromise = null;
let inFlightStatsUserId = null;

function hasWorkingLocalStorage() {
  try {
    return typeof localStorage !== "undefined" && localStorage !== null;
  } catch {
    return false;
  }
}

function readStorageItem(key) {
  if (hasWorkingLocalStorage()) {
    try {
      const val = localStorage.getItem(key);
      if (val !== null) return val;
    } catch {}
  }
  return memoryStorage.has(key) ? memoryStorage.get(key) : null;
}

function writeStorageItem(key, value) {
  if (hasWorkingLocalStorage()) {
    try {
      localStorage.setItem(key, value);
      return;
    } catch {}
  }
  memoryStorage.set(key, value);
}

function removeStorageItem(key) {
  memoryStorage.delete(key);
  if (hasWorkingLocalStorage()) {
    try {
      localStorage.removeItem(key);
    } catch {}
  }
}

function fnv1a32(str) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return function next() {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function generateUuidV4() {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID().toLowerCase();
  }
  const bytes = new Uint8Array(16);
  if (typeof crypto !== "undefined" && typeof crypto.getRandomValues === "function") {
    crypto.getRandomValues(bytes);
  } else {
    for (let i = 0; i < 16; i++) {
      bytes[i] = Math.floor(Math.random() * 256);
    }
  }
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20, 32)}`;
}

function encodeUtf8Bytes(str) {
  if (typeof TextEncoder !== "undefined") {
    return new TextEncoder().encode(str);
  }
  const out = [];
  for (let i = 0; i < str.length; i++) {
    let code = str.charCodeAt(i);
    if (code < 0x80) {
      out.push(code);
    } else if (code < 0x800) {
      out.push(0xc0 | (code >> 6), 0x80 | (code & 0x3f));
    } else if (code >= 0xd800 && code <= 0xdbff && i + 1 < str.length) {
      const next = str.charCodeAt(++i);
      code = 0x10000 + (((code & 0x3ff) << 10) | (next & 0x3ff));
      out.push(
        0xf0 | (code >> 18),
        0x80 | ((code >> 12) & 0x3f),
        0x80 | ((code >> 6) & 0x3f),
        0x80 | (code & 0x3f)
      );
    } else {
      out.push(0xe0 | (code >> 12), 0x80 | ((code >> 6) & 0x3f), 0x80 | (code & 0x3f));
    }
  }
  return new Uint8Array(out);
}

const SHA256_K = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
]);

function sha256HexSync(input) {
  const bytes = encodeUtf8Bytes(String(input));
  const bitLenHi = Math.floor((bytes.length * 8) / 0x100000000);
  const bitLenLo = (bytes.length * 8) >>> 0;
  const paddedLen = Math.ceil((bytes.length + 9) / 64) * 64;
  const padded = new Uint8Array(paddedLen);
  padded.set(bytes);
  padded[bytes.length] = 0x80;
  const view = new DataView(padded.buffer);
  view.setUint32(paddedLen - 8, bitLenHi, false);
  view.setUint32(paddedLen - 4, bitLenLo, false);

  let h0 = 0x6a09e667;
  let h1 = 0xbb67ae85;
  let h2 = 0x3c6ef372;
  let h3 = 0xa54ff53a;
  let h4 = 0x510e527f;
  let h5 = 0x9b05688c;
  let h6 = 0x1f83d9ab;
  let h7 = 0x5be0cd19;

  const w = new Uint32Array(64);
  for (let offset = 0; offset < paddedLen; offset += 64) {
    for (let i = 0; i < 16; i++) {
      w[i] = view.getUint32(offset + i * 4, false);
    }
    for (let i = 16; i < 64; i++) {
      const s0 = ((w[i - 15] >>> 7) | (w[i - 15] << 25))
        ^ ((w[i - 15] >>> 18) | (w[i - 15] << 14))
        ^ (w[i - 15] >>> 3);
      const s1 = ((w[i - 2] >>> 17) | (w[i - 2] << 15))
        ^ ((w[i - 2] >>> 19) | (w[i - 2] << 13))
        ^ (w[i - 2] >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
    }

    let a = h0;
    let b = h1;
    let c = h2;
    let d = h3;
    let e = h4;
    let f = h5;
    let g = h6;
    let h = h7;

    for (let i = 0; i < 64; i++) {
      const S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      const ch = (e & f) ^ ((~e) & g);
      const temp1 = (h + S1 + ch + SHA256_K[i] + w[i]) >>> 0;
      const S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const temp2 = (S0 + maj) >>> 0;

      h = g;
      g = f;
      f = e;
      e = (d + temp1) >>> 0;
      d = c;
      c = b;
      b = a;
      a = (temp1 + temp2) >>> 0;
    }

    h0 = (h0 + a) >>> 0;
    h1 = (h1 + b) >>> 0;
    h2 = (h2 + c) >>> 0;
    h3 = (h3 + d) >>> 0;
    h4 = (h4 + e) >>> 0;
    h5 = (h5 + f) >>> 0;
    h6 = (h6 + g) >>> 0;
    h7 = (h7 + h) >>> 0;
  }

  return [h0, h1, h2, h3, h4, h5, h6, h7]
    .map(n => (n >>> 0).toString(16).padStart(8, "0"))
    .join("");
}

async function sha256Hex(input) {
  if (typeof crypto !== "undefined" && crypto.subtle && typeof crypto.subtle.digest === "function") {
    const digest = await crypto.subtle.digest("SHA-256", encodeUtf8Bytes(String(input)));
    const bytes = new Uint8Array(digest);
    return Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
  }
  return sha256HexSync(input);
}

function getTodayUtcDate() {
  const now = new Date();
  const y = now.getUTCFullYear();
  const m = String(now.getUTCMonth() + 1).padStart(2, "0");
  const d = String(now.getUTCDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

export function getCloudStatsEndpoint() {
  return CLOUD_STATS_ENDPOINT;
}

export function setCloudStatsEnabled(enabled) {
  cloudStatsEnabled = Boolean(enabled);
}

export function generateFunnyUsername(seed = "") {
  const seedStr = seed ? String(seed) : generateUuidV4();
  const rng = mulberry32(fnv1a32(seedStr));
  const adj = ADJECTIVES[Math.floor(rng() * ADJECTIVES.length)];
  const noun = NOUNS[Math.floor(rng() * NOUNS.length)];
  const tag = 10 + Math.floor(rng() * 90);
  return `${adj} ${noun} #${tag}`;
}

export function getOrCreateClientIdentity() {
  let userId = readStorageItem(UID_STORAGE_KEY);
  let username = readStorageItem(USERNAME_STORAGE_KEY);

  if (typeof userId !== "string" || !UUID_V4_RE.test(userId.trim())) {
    userId = generateUuidV4();
    writeStorageItem(UID_STORAGE_KEY, userId);
    // Regenerate username alongside a newly created/repaired userId if missing/corrupt
    if (typeof username !== "string" || !USERNAME_RE.test(username.trim())) {
      username = generateFunnyUsername(userId);
      writeStorageItem(USERNAME_STORAGE_KEY, username);
    }
  } else {
    userId = userId.trim().toLowerCase();
  }

  if (typeof username !== "string" || !USERNAME_RE.test(username.trim())) {
    username = generateFunnyUsername(userId);
    writeStorageItem(USERNAME_STORAGE_KEY, username);
  } else {
    username = username.trim();
  }

  return { userId, username };
}

export function normalizeCloudCategoryId(catId) {
  const raw = typeof catId === "string" ? catId.trim().toLowerCase() : "";
  if (KNOWN_CLOUD_CATEGORIES.has(raw)) return raw;
  return "custom";
}

export async function computeFlightProof(fields) {
  const {
    sessionId,
    userId,
    categoryId,
    score,
    correctCount,
    playedDateUtc,
    clientTimeMs
  } = fields || {};

  const prefix = `${sessionId}:${userId}:${categoryId}:${score}:${correctCount}:${playedDateUtc}:${clientTimeMs}:`;
  for (let proofNonce = 0; proofNonce <= 100000; proofNonce++) {
    const proofHash = await sha256Hex(`${prefix}${proofNonce}`);
    if (proofHash.startsWith("00")) {
      return { proofNonce, proofHash };
    }
  }
  throw new Error("Could not find valid flight proof nonce within bounds.");
}

export async function buildSessionPayload(flightSummary = {}, identity = null) {
  const resolvedIdentity = identity && UUID_V4_RE.test(String(identity.userId || ""))
    ? {
        userId: String(identity.userId).trim().toLowerCase(),
        username: USERNAME_RE.test(String(identity.username || "").trim())
          ? String(identity.username).trim()
          : generateFunnyUsername(identity.userId)
      }
    : getOrCreateClientIdentity();

  const rawSessionId = typeof flightSummary.sessionId === "string" ? flightSummary.sessionId.trim() : "";
  const sessionId = UUID_V4_RE.test(rawSessionId) ? rawSessionId.toLowerCase() : generateUuidV4();

  const categoryId = normalizeCloudCategoryId(flightSummary.categoryId || flightSummary.catId);
  const rawMode = typeof flightSummary.mode === "string" ? flightSummary.mode.trim().toLowerCase() : "daily";
  const mode = VALID_MODES.has(rawMode) ? rawMode : "daily";

  const rawChallengeId = typeof flightSummary.challengeId === "string" ? flightSummary.challengeId.trim() : "";
  const challengeId = mode === "endless"
    ? null
    : (rawChallengeId && CHALLENGE_ID_RE.test(rawChallengeId) ? rawChallengeId : null);

  let puzzleIds = null;
  if (Array.isArray(flightSummary.puzzleIds) && flightSummary.puzzleIds.length > 0 && flightSummary.puzzleIds.length <= 20) {
    const cleaned = flightSummary.puzzleIds
      .map(id => (typeof id === "string" ? id.trim() : ""))
      .filter(id => PUZZLE_ID_RE.test(id));
    if (cleaned.length > 0) puzzleIds = cleaned;
  }

  const totalQuestions = Math.min(20, Math.max(1, Math.round(Number(flightSummary.totalQuestions) || 7)));
  const maxScore = totalQuestions * 100;
  const correctCount = Math.min(totalQuestions, Math.max(0, Math.round(Number(flightSummary.correctCount) || 0)));

  const rawScore = Math.round(Number(flightSummary.score) || 0);
  const score = correctCount === 0
    ? 0
    : Math.min(correctCount * 100, Math.max(correctCount * 20, rawScore));

  const durationMs = Math.min(
    totalQuestions * 46000,
    Math.max(0, Math.round(Number(flightSummary.durationMs) || 0))
  );

  const rawAvg = Number(flightSummary.avgTimeSec);
  const avgTimeSec = Number.isFinite(rawAvg)
    ? Math.min(45, Math.max(0, Number(rawAvg.toFixed(2))))
    : Number(Math.min(45, durationMs / 1000 / totalQuestions).toFixed(2));

  const maxStreak = Math.min(correctCount, Math.max(0, Math.round(Number(flightSummary.maxStreak) || 0)));

  const hasPerfectAnswers = flightSummary.perfectAnswers !== undefined && flightSummary.perfectAnswers !== null;
  const perfectAnswers = hasPerfectAnswers
    ? Math.min(correctCount, Math.max(0, Math.round(Number(flightSummary.perfectAnswers) || 0)))
    : undefined;

  const rawDate = typeof flightSummary.playedDateUtc === "string" ? flightSummary.playedDateUtc.trim() : "";
  const playedDateUtc = /^\d{4}-\d{2}-\d{2}$/.test(rawDate) ? rawDate : getTodayUtcDate();

  const clientTimeMs = Number.isFinite(Number(flightSummary.clientTimeMs))
    ? Math.round(Number(flightSummary.clientTimeMs))
    : Date.now();

  const { proofNonce, proofHash } = await computeFlightProof({
    sessionId,
    userId: resolvedIdentity.userId,
    categoryId,
    score,
    correctCount,
    playedDateUtc,
    clientTimeMs
  });

  const payload = {
    sessionId,
    userId: resolvedIdentity.userId,
    username: resolvedIdentity.username,
    categoryId,
    mode,
    challengeId,
    puzzleIds,
    score,
    maxScore,
    correctCount,
    totalQuestions,
    durationMs,
    avgTimeSec,
    maxStreak,
    playedDateUtc,
    clientTimeMs,
    proofNonce,
    proofHash
  };
  if (hasPerfectAnswers) {
    payload.perfectAnswers = perfectAnswers;
  }
  return payload;
}

export async function submitFlightToCloud(flightSummary = {}) {
  if (!cloudStatsEnabled) {
    return { ok: false, skipped: true, reason: "disabled" };
  }

  try {
    const identity = getOrCreateClientIdentity();
    const rawSessionId = typeof flightSummary.sessionId === "string" ? flightSummary.sessionId.trim() : "";
    const sessionId = UUID_V4_RE.test(rawSessionId) ? rawSessionId.toLowerCase() : generateUuidV4();

    if (submittedSessionIds.has(sessionId)) {
      return { ok: true, skipped: true, duplicate: true, sessionId };
    }
    submittedSessionIds.add(sessionId);

    const payload = await buildSessionPayload({ ...flightSummary, sessionId }, identity);
    const resp = await fetch(`${CLOUD_STATS_ENDPOINT}/api/session`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      keepalive: true
    });

    let body = null;
    try {
      body = await resp.json();
    } catch {}

    if (!resp.ok) {
      return { ok: false, status: resp.status, error: body?.error || `HTTP ${resp.status}` };
    }
    return body || { ok: true, sessionId };
  } catch (err) {
    return { ok: false, error: err?.message || "Network error" };
  }
}

export function getCachedCloudStats(userId) {
  if (!userId) return null;
  const raw = readStorageItem(STATS_CACHE_KEY);
  if (!raw) {
    memoryStatsCache = null;
    return null;
  }
  try {
    const parsed = JSON.parse(raw);
    if (parsed && parsed.userId === userId && parsed.data && typeof parsed.data === "object") {
      memoryStatsCache = parsed;
      return parsed;
    }
  } catch {}
  return null;
}

export function clearCachedCloudStats() {
  memoryStatsCache = null;
  removeStorageItem(STATS_CACHE_KEY);
}

export const STATS_REFRESH_COOLDOWN_MS = 30_000;

export function getStatsRefreshCooldownRemainingMs(userId, nowMs = Date.now(), minIntervalMs = STATS_REFRESH_COOLDOWN_MS) {
  if (!userId || !(minIntervalMs > 0)) return 0;
  const cached = getCachedCloudStats(userId);
  if (!cached || typeof cached.fetchedAt !== "string") return 0;
  const fetchedMs = Date.parse(cached.fetchedAt);
  if (!Number.isFinite(fetchedMs)) return 0;
  const elapsedMs = nowMs - fetchedMs;
  if (elapsedMs < 0 || elapsedMs >= minIntervalMs) return 0;
  return minIntervalMs - elapsedMs;
}

export async function fetchCloudStats({ forceRefresh = false, minIntervalMs = 0 } = {}) {
  const { userId } = getOrCreateClientIdentity();

  if (!forceRefresh) {
    const cached = getCachedCloudStats(userId);
    if (cached) {
      return {
        ...cached.data,
        ok: true,
        fromCache: true,
        fetchedAt: cached.fetchedAt
      };
    }
  } else if (minIntervalMs > 0) {
    const cached = getCachedCloudStats(userId);
    const remainingMs = getStatsRefreshCooldownRemainingMs(userId, Date.now(), minIntervalMs);
    if (cached && remainingMs > 0) {
      return {
        ...cached.data,
        ok: true,
        fromCache: true,
        cooldownActive: true,
        retryAfterMs: remainingMs,
        fetchedAt: cached.fetchedAt
      };
    }
  }

  if (!cloudStatsEnabled) {
    return { ok: false, skipped: true, error: "Cloud stats disabled in test mode." };
  }

  if (inFlightStatsPromise && inFlightStatsUserId === userId) {
    return inFlightStatsPromise;
  }

  inFlightStatsUserId = userId;
  inFlightStatsPromise = (async () => {
    try {
      const url = `${CLOUD_STATS_ENDPOINT}/api/stats?userId=${encodeURIComponent(userId)}`;
      const resp = await fetch(url, { method: "GET", cache: "no-store" });
      let data = null;
      try {
        data = await resp.json();
      } catch {}

      if (!resp.ok || !data || data.ok !== true) {
        return {
          ok: false,
          status: resp.status,
          error: data?.error || `HTTP ${resp.status}`,
          fallback: getCachedCloudStats(userId)
        };
      }

      const fetchedAt = new Date().toISOString();
      const cacheEntry = { userId, fetchedAt, data };
      memoryStatsCache = cacheEntry;
      writeStorageItem(STATS_CACHE_KEY, JSON.stringify(cacheEntry));

      return {
        ...data,
        fromCache: false,
        fetchedAt
      };
    } catch (err) {
      return {
        ok: false,
        error: err?.message || "Network error",
        fallback: getCachedCloudStats(userId)
      };
    } finally {
      inFlightStatsPromise = null;
      inFlightStatsUserId = null;
    }
  })();

  return inFlightStatsPromise;
}

const FEEDBACK_PUZZLE_ID_RE = /^[a-z0-9_-]{1,40}$/i;
const VALID_LETTERS = new Set(["A", "B", "C"]);
const VALID_DIFFICULTIES = new Set(["easy", "medium", "hard"]);

export function formatStatementsForFeedback(statements) {
  if (!Array.isArray(statements) || statements.length === 0) return "";
  const letters = ["A", "B", "C"];
  return statements
    .slice(0, 3)
    .map((st, idx) => {
      const raw = typeof st === "string" ? st : (st && typeof st.text === "string" ? st.text : "");
      const clean = raw.replace(/[\r\n\x00-\x1f\x7f]+/g, " ").replace(/\s+/g, " ").trim();
      const label = letters[idx] || String(idx + 1);
      return `${label}: ${clean}`;
    })
    .filter(line => line.length > 3)
    .join("\n");
}

export function hasReportedQuestionInSession(key) {
  if (!key) return false;
  return reportedFeedbackKeys.has(String(key));
}

export function markQuestionReportedInSession(key) {
  if (!key) return;
  reportedFeedbackKeys.add(String(key));
}

export async function computeFeedbackProof(fields) {
  const {
    feedbackId,
    userId,
    puzzleId,
    categoryId,
    playedDateUtc,
    clientTimeMs
  } = fields || {};

  const prefix = `${feedbackId}:${userId}:${puzzleId || ""}:${categoryId}:${playedDateUtc}:${clientTimeMs}:`;
  for (let proofNonce = 0; proofNonce <= 100000; proofNonce++) {
    const proofHash = await sha256Hex(`${prefix}${proofNonce}`);
    if (proofHash.startsWith("00")) {
      return { proofNonce, proofHash };
    }
  }
  throw new Error("Could not find valid feedback proof nonce within bounds.");
}

export async function buildFeedbackPayload(report = {}, identity = null) {
  const resolvedIdentity = identity && UUID_V4_RE.test(String(identity.userId || ""))
    ? {
        userId: String(identity.userId).trim().toLowerCase(),
        username: USERNAME_RE.test(String(identity.username || "").trim())
          ? String(identity.username).trim()
          : generateFunnyUsername(identity.userId)
      }
    : getOrCreateClientIdentity();

  const rawFeedbackId = typeof report.feedbackId === "string" ? report.feedbackId.trim() : "";
  const feedbackId = UUID_V4_RE.test(rawFeedbackId) ? rawFeedbackId.toLowerCase() : generateUuidV4();

  const rawSessionId = typeof report.sessionId === "string" ? report.sessionId.trim() : "";
  const sessionId = UUID_V4_RE.test(rawSessionId) ? rawSessionId.toLowerCase() : null;

  const rawChallengeId = typeof report.challengeId === "string" ? report.challengeId.trim() : "";
  const challengeId = rawChallengeId && CHALLENGE_ID_RE.test(rawChallengeId) ? rawChallengeId : null;

  const rawPuzzleId = typeof report.puzzleId === "string" ? report.puzzleId.trim() : "";
  const puzzleId = rawPuzzleId && FEEDBACK_PUZZLE_ID_RE.test(rawPuzzleId) ? rawPuzzleId : null;

  const categoryId = normalizeCloudCategoryId(report.categoryId || report.catId);
  const rawMode = typeof report.mode === "string" ? report.mode.trim().toLowerCase() : "daily";
  const mode = VALID_MODES.has(rawMode) ? rawMode : "daily";

  const rawDate = typeof report.playedDateUtc === "string" ? report.playedDateUtc.trim() : "";
  const playedDateUtc = /^\d{4}-\d{2}-\d{2}$/.test(rawDate) ? rawDate : getTodayUtcDate();

  const questionIndex = Number.isInteger(report.questionIndex) && report.questionIndex >= 1 && report.questionIndex <= 20
    ? report.questionIndex
    : null;

  const rawSource = typeof report.questionSource === "string"
    ? report.questionSource.replace(/[\x00-\x1f\x7f]/g, "").trim().slice(0, 40)
    : "";
  const questionSource = rawSource || null;

  const rawDiff = typeof report.difficulty === "string" ? report.difficulty.trim().toLowerCase() : "";
  const difficulty = VALID_DIFFICULTIES.has(rawDiff) ? rawDiff : null;

  const rawStatements = typeof report.statementsText === "string"
    ? report.statementsText
    : formatStatementsForFeedback(report.statements);
  const statementsText = rawStatements
    .replace(/\r\n?/g, "\n")
    .replace(/[\x00-\x09\x0b-\x1f\x7f]/g, "")
    .trim()
    .slice(0, 1500);

  const rawLie = typeof report.lieLetter === "string" ? report.lieLetter.trim().toUpperCase() : "";
  const lieLetter = VALID_LETTERS.has(rawLie) ? rawLie : null;

  const answered = Boolean(report.answered);
  const wasCorrect = typeof report.wasCorrect === "boolean" ? report.wasCorrect : null;

  const rawSel = typeof report.selectedLetter === "string" ? report.selectedLetter.trim().toUpperCase() : "";
  const selectedLetter = VALID_LETTERS.has(rawSel) ? rawSel : null;

  const clientTimeMs = Number.isFinite(Number(report.clientTimeMs))
    ? Math.round(Number(report.clientTimeMs))
    : Date.now();

  const { proofNonce, proofHash } = await computeFeedbackProof({
    feedbackId,
    userId: resolvedIdentity.userId,
    puzzleId,
    categoryId,
    playedDateUtc,
    clientTimeMs
  });

  return {
    feedbackId,
    userId: resolvedIdentity.userId,
    username: resolvedIdentity.username,
    sessionId,
    challengeId,
    puzzleId,
    categoryId,
    mode,
    playedDateUtc,
    questionIndex,
    questionSource,
    difficulty,
    statementsText,
    lieLetter,
    answered,
    wasCorrect,
    selectedLetter,
    clientTimeMs,
    proofNonce,
    proofHash
  };
}

export async function submitQuestionFeedback(report = {}) {
  const dedupKey = (typeof report.puzzleId === "string" && report.puzzleId.trim())
    ? report.puzzleId.trim()
    : `${normalizeCloudCategoryId(report.categoryId || report.catId)}:${(report.statementsText || formatStatementsForFeedback(report.statements)).trim()}`;

  if (dedupKey && hasReportedQuestionInSession(dedupKey)) {
    return { ok: true, duplicate: true, skipped: true };
  }

  if (!cloudStatsEnabled) {
    return { ok: false, skipped: true, error: "Feedback disabled in test mode." };
  }

  try {
    const identity = getOrCreateClientIdentity();
    const payload = await buildFeedbackPayload(report, identity);
    const resp = await fetch(`${CLOUD_STATS_ENDPOINT}/api/feedback`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      keepalive: true
    });

    let body = null;
    try {
      body = await resp.json();
    } catch {}

    if (resp.status === 409) {
      if (dedupKey) markQuestionReportedInSession(dedupKey);
      return { ok: false, duplicate: true, status: 409, error: body?.error || "Already reported" };
    }
    if (!resp.ok) {
      return { ok: false, status: resp.status, error: body?.error || `HTTP ${resp.status}` };
    }

    if (dedupKey) markQuestionReportedInSession(dedupKey);
    return body || { ok: true, feedbackId: payload.feedbackId };
  } catch (err) {
    return { ok: false, error: err?.message || "Network error" };
  }
}
