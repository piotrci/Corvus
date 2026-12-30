/**
 * Corvus Cloud Statistics & Global Telemetry — Cloudflare Worker
 *
 * Privacy guarantee:
 * - Never reads, logs, hashes, or stores client IP headers or fine coordinates.
 * - Reads only coarse Cloudflare edge metadata (country, region, city, continent, timezone).
 */

const DEFAULT_ALLOWED_ORIGINS = [
  'https://corvus.expert',
  'https://www.corvus.expert'
];

const UUID_V4_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const USERNAME_RE = /^[A-Za-z0-9 #-]{3,40}$/;
const CHALLENGE_ID_RE = /^[a-zA-Z0-9_-]{1,80}$/;
const PUZZLE_ID_RE = /^[a-z]{2,5}-[0-9]{4,}$/;
const DATE_UTC_RE = /^([0-9]{4})-([0-9]{2})-([0-9]{2})$/;
const PROOF_HASH_RE = /^[0-9a-f]{64}$/;

const ALLOWED_CATEGORIES = new Set([
  'physics',
  'animals',
  'tech',
  'popculture',
  'history',
  'space',
  'aviation',
  'flat-earth-science',
  'globe-model-challenge',
  'ww2',
  'mixed',
  'custom'
]);

const ALLOWED_MODES = new Set(['daily', 'endless', 'challenge', 'archive']);

const ALLOWED_PAYLOAD_KEYS = new Set([
  'sessionId',
  'userId',
  'username',
  'categoryId',
  'mode',
  'challengeId',
  'puzzleIds',
  'score',
  'maxScore',
  'correctCount',
  'totalQuestions',
  'durationMs',
  'avgTimeSec',
  'maxStreak',
  'perfectAnswers',
  'playedDateUtc',
  'clientTimeMs',
  'proofNonce',
  'proofHash'
]);

const MAX_BODY_BYTES = 4096;
const CLIENT_CLOCK_SKEW_MS = 900000; // ±15 minutes
const FLIGHT_COOLDOWN_MS = 10000;    // 10 seconds
const DAILY_FLIGHT_CAP = 50;
const DAILY_FEEDBACK_CAP = 30;
const MAX_POW_NONCE = 100000;
const MAX_STATEMENTS_TEXT_LEN = 1500;
const FEEDBACK_PUZZLE_ID_RE = /^[a-z0-9_-]{1,40}$/i;
const ALLOWED_LETTERS = new Set(['A', 'B', 'C']);
const ALLOWED_DIFFICULTIES = new Set(['easy', 'medium', 'hard']);

const ALLOWED_FEEDBACK_KEYS = new Set([
  'feedbackId',
  'userId',
  'username',
  'sessionId',
  'challengeId',
  'puzzleId',
  'categoryId',
  'mode',
  'playedDateUtc',
  'questionIndex',
  'questionSource',
  'difficulty',
  'statementsText',
  'lieLetter',
  'answered',
  'wasCorrect',
  'selectedLetter',
  'clientTimeMs',
  'proofNonce',
  'proofHash'
]);

function parseAllowedOrigins(env) {
  const raw = env && typeof env.ALLOWED_ORIGINS === 'string' && env.ALLOWED_ORIGINS.trim()
    ? env.ALLOWED_ORIGINS
    : DEFAULT_ALLOWED_ORIGINS.join(',');
  return new Set(
    raw
      .split(',')
      .map((s) => s.trim().replace(/\/+$/, ''))
      .filter(Boolean)
  );
}

function isOriginAllowed(origin, env) {
  if (!origin || typeof origin !== 'string') return false;
  const normalized = origin.trim().replace(/\/+$/, '');
  if (!normalized) return false;
  const allowSet = parseAllowedOrigins(env);
  if (allowSet.has(normalized)) return true;
  if (env && String(env.ALLOW_LOCAL_DEV).toLowerCase() === 'true') {
    return /^https?:\/\/(localhost|127\.0\.0\.1)(:[0-9]{1,5})?$/i.test(normalized);
  }
  return false;
}

function buildCorsHeaders(origin, allowed, extra = {}) {
  const headers = {
    Vary: 'Origin',
    ...extra
  };
  if (origin && allowed) {
    headers['Access-Control-Allow-Origin'] = origin;
  }
  return headers;
}

function jsonResponse(payload, status, origin, allowed, extraHeaders = {}) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: buildCorsHeaders(origin, allowed, {
      'Content-Type': 'application/json; charset=utf-8',
      ...extraHeaders
    })
  });
}

function sanitizeGeoField(val, maxLen = 64) {
  if (typeof val !== 'string') return null;
  const cleaned = val.replace(/[\x00-\x1f\x7f]/g, '').trim();
  if (!cleaned) return null;
  return cleaned.slice(0, maxLen);
}

function extractCoarseLocation(request) {
  const cf = request && request.cf && typeof request.cf === 'object' ? request.cf : {};
  const rawCountry = typeof cf.country === 'string' ? cf.country.trim().toUpperCase() : '';
  const country = /^[A-Z]{2}$/.test(rawCountry) ? rawCountry : null;
  const region = sanitizeGeoField(cf.region, 64);
  const city = sanitizeGeoField(cf.city, 64);
  const rawContinent = typeof cf.continent === 'string' ? cf.continent.trim().toUpperCase() : '';
  const continent = /^[A-Z]{2}$/.test(rawContinent) ? rawContinent : null;
  const timezone = sanitizeGeoField(cf.timezone, 64);

  return {
    country,
    countryStatKey: country || 'UNK',
    region,
    city,
    continent,
    timezone
  };
}

function parseUtcDateMs(dateStr) {
  if (typeof dateStr !== 'string') return null;
  const m = DATE_UTC_RE.exec(dateStr);
  if (!m) return null;
  const y = Number(m[1]);
  const mo = Number(m[2]);
  const d = Number(m[3]);
  const dt = new Date(Date.UTC(y, mo - 1, d));
  if (
    dt.getUTCFullYear() !== y ||
    dt.getUTCMonth() + 1 !== mo ||
    dt.getUTCDate() !== d
  ) {
    return null;
  }
  return dt.getTime();
}

function toUtcDateString(ms) {
  return new Date(ms).toISOString().slice(0, 10);
}

function round2(n) {
  return Math.round(n * 100) / 100;
}

function computePercentile(belowCount, totalCount) {
  const total = Number(totalCount || 0);
  if (total < 2) return null;
  const below = Math.max(0, Math.min(total - 1, Number(belowCount || 0)));
  return Math.round((below / (total - 1)) * 100);
}

async function sha256Hex(text) {
  const bytes = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest('SHA-256', bytes);
  const arr = new Uint8Array(digest);
  let hex = '';
  for (let i = 0; i < arr.length; i++) {
    hex += arr[i].toString(16).padStart(2, '0');
  }
  return hex;
}

function handleOptions(request, env) {
  const origin = request.headers.get('Origin');
  if (!origin || !isOriginAllowed(origin, env)) {
    return jsonResponse({ ok: false, error: 'Origin not allowed' }, 403, origin, false);
  }
  return new Response(null, {
    status: 204,
    headers: {
      'Access-Control-Allow-Origin': origin,
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Access-Control-Max-Age': '86400',
      Vary: 'Origin'
    }
  });
}

async function handlePostSession(request, env) {
  const origin = request.headers.get('Origin');
  const originAllowed = isOriginAllowed(origin, env);
  const secFetchSite = (request.headers.get('Sec-Fetch-Site') || '').trim().toLowerCase();

  if (!origin || !originAllowed || (secFetchSite === 'cross-site' && !originAllowed)) {
    return jsonResponse({ ok: false, error: 'Forbidden origin' }, 403, origin, false);
  }

  const contentType = (request.headers.get('Content-Type') || '').split(';')[0].trim().toLowerCase();
  if (contentType !== 'application/json') {
    return jsonResponse({ ok: false, error: 'Content-Type must be application/json' }, 400, origin, true);
  }

  const declaredLenHeader = request.headers.get('Content-Length');
  if (declaredLenHeader !== null) {
    const declaredLen = Number(declaredLenHeader);
    if (Number.isFinite(declaredLen) && declaredLen > MAX_BODY_BYTES) {
      return jsonResponse({ ok: false, error: 'Payload too large' }, 413, origin, true);
    }
  }

  let rawBuffer;
  try {
    rawBuffer = await request.arrayBuffer();
  } catch {
    return jsonResponse({ ok: false, error: 'Unable to read request body' }, 400, origin, true);
  }

  if (rawBuffer.byteLength > MAX_BODY_BYTES) {
    return jsonResponse({ ok: false, error: 'Payload too large' }, 413, origin, true);
  }

  let body;
  try {
    const rawText = new TextDecoder().decode(rawBuffer);
    body = JSON.parse(rawText);
  } catch {
    return jsonResponse({ ok: false, error: 'Invalid JSON payload' }, 400, origin, true);
  }

  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return jsonResponse({ ok: false, error: 'JSON body must be an object' }, 400, origin, true);
  }

  for (const key of Object.keys(body)) {
    if (!ALLOWED_PAYLOAD_KEYS.has(key)) {
      return jsonResponse({ ok: false, error: `Unknown payload key: ${key}` }, 400, origin, true);
    }
  }

  const {
    sessionId: rawSessionId,
    userId: rawUserId,
    username: rawUsername,
    categoryId,
    mode,
    challengeId: rawChallengeId,
    puzzleIds: rawPuzzleIds,
    score,
    maxScore,
    correctCount,
    totalQuestions,
    durationMs,
    avgTimeSec,
    maxStreak,
    perfectAnswers: rawPerfectAnswers,
    playedDateUtc,
    clientTimeMs,
    proofNonce,
    proofHash: rawProofHash
  } = body;

  if (typeof rawSessionId !== 'string' || !UUID_V4_RE.test(rawSessionId)) {
    return jsonResponse({ ok: false, error: 'Invalid sessionId' }, 400, origin, true);
  }
  if (typeof rawUserId !== 'string' || !UUID_V4_RE.test(rawUserId)) {
    return jsonResponse({ ok: false, error: 'Invalid userId' }, 400, origin, true);
  }
  if (typeof rawUsername !== 'string') {
    return jsonResponse({ ok: false, error: 'Invalid username' }, 400, origin, true);
  }
  const username = rawUsername.trim();
  if (!USERNAME_RE.test(username)) {
    return jsonResponse({ ok: false, error: 'Invalid username format' }, 400, origin, true);
  }
  if (typeof categoryId !== 'string' || !ALLOWED_CATEGORIES.has(categoryId)) {
    return jsonResponse({ ok: false, error: 'Invalid categoryId' }, 400, origin, true);
  }
  if (typeof mode !== 'string' || !ALLOWED_MODES.has(mode)) {
    return jsonResponse({ ok: false, error: 'Invalid mode' }, 400, origin, true);
  }

  let challengeId = null;
  if (rawChallengeId !== null && rawChallengeId !== undefined) {
    if (typeof rawChallengeId !== 'string' || !CHALLENGE_ID_RE.test(rawChallengeId)) {
      return jsonResponse({ ok: false, error: 'Invalid challengeId' }, 400, origin, true);
    }
    challengeId = rawChallengeId;
  }

  let puzzleIdsJson = null;
  if (rawPuzzleIds !== null && rawPuzzleIds !== undefined) {
    if (
      !Array.isArray(rawPuzzleIds) ||
      rawPuzzleIds.length < 1 ||
      rawPuzzleIds.length > 20 ||
      !rawPuzzleIds.every((id) => typeof id === 'string' && PUZZLE_ID_RE.test(id))
    ) {
      return jsonResponse({ ok: false, error: 'Invalid puzzleIds' }, 400, origin, true);
    }
    puzzleIdsJson = JSON.stringify(rawPuzzleIds);
  }

  if (!Number.isInteger(totalQuestions) || totalQuestions < 1 || totalQuestions > 20) {
    return jsonResponse({ ok: false, error: 'Invalid totalQuestions' }, 400, origin, true);
  }
  if (!Number.isInteger(maxScore) || maxScore !== totalQuestions * 100) {
    return jsonResponse({ ok: false, error: 'Invalid maxScore' }, 400, origin, true);
  }
  if (!Number.isInteger(correctCount) || correctCount < 0 || correctCount > totalQuestions) {
    return jsonResponse({ ok: false, error: 'Invalid correctCount' }, 400, origin, true);
  }
  if (!Number.isInteger(score)) {
    return jsonResponse({ ok: false, error: 'Invalid score' }, 400, origin, true);
  }
  const hasExplicitPerfectAnswers = rawPerfectAnswers !== undefined && rawPerfectAnswers !== null;
  let perfectAnswers = 0;
  if (hasExplicitPerfectAnswers) {
    if (!Number.isInteger(rawPerfectAnswers) || rawPerfectAnswers < 0 || rawPerfectAnswers > correctCount) {
      return jsonResponse({ ok: false, error: 'Invalid perfectAnswers' }, 400, origin, true);
    }
    perfectAnswers = rawPerfectAnswers;
    const nonPerfectCorrect = correctCount - perfectAnswers;
    const minScore = perfectAnswers * 100 + nonPerfectCorrect * 20;
    const maxScoreAllowed = perfectAnswers * 100 + nonPerfectCorrect * 99;
    if (correctCount === 0 ? score !== 0 : score < minScore || score > maxScoreAllowed) {
      return jsonResponse({ ok: false, error: 'Score violates perfectAnswers scoring bounds' }, 400, origin, true);
    }
  } else if (correctCount === 0 ? score !== 0 : score < correctCount * 20 || score > correctCount * 100) {
    return jsonResponse({ ok: false, error: 'Score violates scoring bounds' }, 400, origin, true);
  }
  if (!Number.isInteger(durationMs) || durationMs < 0 || durationMs > totalQuestions * 46000) {
    return jsonResponse({ ok: false, error: 'Invalid durationMs' }, 400, origin, true);
  }
  if (typeof avgTimeSec !== 'number' || !Number.isFinite(avgTimeSec) || avgTimeSec < 0 || avgTimeSec > 45) {
    return jsonResponse({ ok: false, error: 'Invalid avgTimeSec' }, 400, origin, true);
  }
  if (!Number.isInteger(maxStreak) || maxStreak < 0 || maxStreak > correctCount) {
    return jsonResponse({ ok: false, error: 'Invalid maxStreak' }, 400, origin, true);
  }

  const nowMs = Date.now();
  const todayUtc = toUtcDateString(nowMs);
  const todayUtcMs = parseUtcDateMs(todayUtc);
  const playedUtcMs = parseUtcDateMs(playedDateUtc);
  if (playedUtcMs === null || Math.abs(playedUtcMs - todayUtcMs) > 86400000) {
    return jsonResponse({ ok: false, error: 'Invalid or out-of-window playedDateUtc' }, 400, origin, true);
  }

  if (!Number.isInteger(clientTimeMs) || Math.abs(nowMs - clientTimeMs) > CLIENT_CLOCK_SKEW_MS) {
    return jsonResponse({ ok: false, error: 'clientTimeMs outside allowed window' }, 400, origin, true);
  }

  if (!Number.isInteger(proofNonce) || proofNonce < 0 || proofNonce > MAX_POW_NONCE) {
    return jsonResponse({ ok: false, error: 'Invalid proofNonce' }, 400, origin, true);
  }
  if (typeof rawProofHash !== 'string' || !PROOF_HASH_RE.test(rawProofHash)) {
    return jsonResponse({ ok: false, error: 'Invalid proofHash format' }, 400, origin, true);
  }

  const powPreimage = `${rawSessionId}:${rawUserId}:${categoryId}:${score}:${correctCount}:${playedDateUtc}:${clientTimeMs}:${proofNonce}`;
  const expectedProofHash = await sha256Hex(powPreimage);
  if (!rawProofHash.startsWith('00') || rawProofHash !== expectedProofHash) {
    return jsonResponse({ ok: false, error: 'Invalid proof of work' }, 403, origin, true);
  }

  const sessionId = rawSessionId.toLowerCase();
  const userId = rawUserId.toLowerCase();

  // Correlate every default daily flight to a deterministic shared set ID; never attach one to endless mode.
  if (mode === 'daily' && !challengeId) {
    challengeId = `utc-${playedDateUtc}-${categoryId}`;
  } else if (mode === 'endless') {
    challengeId = null;
  }

  // Pre-check idempotency by sessionId
  const existingSession = await env.DB
    .prepare('SELECT session_id FROM flight_sessions WHERE session_id = ?')
    .bind(sessionId)
    .first();

  if (existingSession) {
    return jsonResponse(
      { ok: true, status: 'duplicate', duplicate: true, sessionId },
      200,
      origin,
      true
    );
  }

  const existingUser = await env.DB
    .prepare(
      'SELECT user_id, country, last_flight_at, flights_today_date, flights_today_count FROM users WHERE user_id = ?'
    )
    .bind(userId)
    .first();

  if (mode === 'daily') {
    const existingDaily = await env.DB
      .prepare(
        "SELECT session_id FROM flight_sessions WHERE user_id = ? AND played_date_utc = ? AND category_id = ? AND mode = 'daily' LIMIT 1"
      )
      .bind(userId, playedDateUtc, categoryId)
      .first();

    if (existingDaily) {
      return jsonResponse(
        { ok: false, error: 'Daily flight already recorded for this category today' },
        409,
        origin,
        true
      );
    }
  }

  if (existingUser) {
    const elapsedMs = nowMs - Number(existingUser.last_flight_at || 0);
    if (elapsedMs < FLIGHT_COOLDOWN_MS) {
      return jsonResponse(
        { ok: false, error: 'Cooldown active; please wait before recording another flight' },
        429,
        origin,
        true
      );
    }
    if (
      existingUser.flights_today_date === todayUtc &&
      Number(existingUser.flights_today_count || 0) >= DAILY_FLIGHT_CAP
    ) {
      return jsonResponse(
        { ok: false, error: 'Daily flight submission limit reached' },
        429,
        origin,
        true
      );
    }
  }

  const loc = extractCoarseLocation(request);
  const nowIso = new Date(nowMs).toISOString();
  const accuracyPct = round2((correctCount / totalQuestions) * 100);
  const roundedAvgTimeSec = round2(avgTimeSec);
  const isPerfect = correctCount === totalQuestions ? 1 : 0; // Legacy counter preserved for backward compatibility
  const isCleanSheet = totalQuestions >= 7 && correctCount === totalQuestions ? 1 : 0;
  const isUltimateFlight = isCleanSheet && perfectAnswers === totalQuestions && score === maxScore ? 1 : 0;
  const isDaily = mode === 'daily' ? 1 : 0;
  const isEndless = mode === 'endless' ? 1 : 0;
  const dailyScoreDelta = isDaily ? score : 0;
  const endlessScoreDelta = isEndless ? score : 0;

  const stmts = [
    env.DB
      .prepare(
        `INSERT INTO global_stats (
          id, total_flights, daily_flights, endless_flights, unique_users,
          total_score, total_possible_score, total_correct, total_questions,
          perfect_flights, perfect_answers, clean_sheet_flights, ultimate_flights, updated_at
        ) VALUES (
          1, 1, ?, ?,
          (CASE WHEN EXISTS(SELECT 1 FROM users WHERE user_id = ?) THEN 0 ELSE 1 END),
          ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
        ON CONFLICT(id) DO UPDATE SET
          total_flights = global_stats.total_flights + 1,
          daily_flights = global_stats.daily_flights + excluded.daily_flights,
          endless_flights = global_stats.endless_flights + excluded.endless_flights,
          unique_users = global_stats.unique_users + excluded.unique_users,
          total_score = global_stats.total_score + excluded.total_score,
          total_possible_score = global_stats.total_possible_score + excluded.total_possible_score,
          total_correct = global_stats.total_correct + excluded.total_correct,
          total_questions = global_stats.total_questions + excluded.total_questions,
          perfect_flights = global_stats.perfect_flights + excluded.perfect_flights,
          perfect_answers = global_stats.perfect_answers + excluded.perfect_answers,
          clean_sheet_flights = global_stats.clean_sheet_flights + excluded.clean_sheet_flights,
          ultimate_flights = global_stats.ultimate_flights + excluded.ultimate_flights,
          updated_at = excluded.updated_at`
      )
      .bind(
        isDaily,
        isEndless,
        userId,
        score,
        maxScore,
        correctCount,
        totalQuestions,
        isPerfect,
        perfectAnswers,
        isCleanSheet,
        isUltimateFlight,
        nowIso
      ),

    env.DB
      .prepare(
        `INSERT INTO global_country_stats (
          country, flights_count, total_score, unique_users, updated_at
        ) VALUES (
          ?, 1, ?,
          (CASE WHEN EXISTS(SELECT 1 FROM flight_sessions WHERE user_id = ? AND COALESCE(country, 'UNK') = ?) THEN 0 ELSE 1 END),
          ?
        )
        ON CONFLICT(country) DO UPDATE SET
          flights_count = global_country_stats.flights_count + 1,
          total_score = global_country_stats.total_score + excluded.total_score,
          unique_users = global_country_stats.unique_users + excluded.unique_users,
          updated_at = excluded.updated_at`
      )
      .bind(
        loc.countryStatKey,
        score,
        userId,
        loc.countryStatKey,
        nowIso
      ),

    env.DB
      .prepare(
        `INSERT INTO flight_sessions (
          session_id, user_id, mode, category_id, challenge_id, puzzle_ids,
          score, max_score, correct_count, total_questions, accuracy_pct,
          duration_ms, avg_time_sec, max_streak, is_perfect,
          perfect_answers, is_clean_sheet, is_ultimate_flight,
          played_date_utc, played_at, country, region, city
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
      )
      .bind(
        sessionId,
        userId,
        mode,
        categoryId,
        challengeId,
        puzzleIdsJson,
        score,
        maxScore,
        correctCount,
        totalQuestions,
        accuracyPct,
        durationMs,
        roundedAvgTimeSec,
        maxStreak,
        isPerfect,
        perfectAnswers,
        isCleanSheet,
        isUltimateFlight,
        playedDateUtc,
        nowIso,
        loc.country,
        loc.region,
        loc.city
      ),

    env.DB
      .prepare(
        `INSERT INTO users (
          user_id, username, country, region, city, continent, timezone,
          first_seen_at, last_seen_at, last_flight_at,
          flights_today_date, flights_today_count,
          total_flights, daily_flights, endless_flights,
          total_score, total_possible_score, total_correct, total_questions,
          best_flight_score, perfect_flights,
          perfect_answers, clean_sheet_flights, ultimate_flights
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
          username = excluded.username,
          country = COALESCE(excluded.country, users.country),
          region = COALESCE(excluded.region, users.region),
          city = COALESCE(excluded.city, users.city),
          continent = COALESCE(excluded.continent, users.continent),
          timezone = COALESCE(excluded.timezone, users.timezone),
          last_seen_at = excluded.last_seen_at,
          last_flight_at = excluded.last_flight_at,
          flights_today_date = excluded.flights_today_date,
          flights_today_count = CASE
            WHEN users.flights_today_date = excluded.flights_today_date
            THEN users.flights_today_count + 1
            ELSE 1
          END,
          total_flights = users.total_flights + 1,
          daily_flights = users.daily_flights + excluded.daily_flights,
          endless_flights = users.endless_flights + excluded.endless_flights,
          total_score = users.total_score + excluded.total_score,
          total_possible_score = users.total_possible_score + excluded.total_possible_score,
          total_correct = users.total_correct + excluded.total_correct,
          total_questions = users.total_questions + excluded.total_questions,
          best_flight_score = MAX(users.best_flight_score, excluded.best_flight_score),
          perfect_flights = users.perfect_flights + excluded.perfect_flights,
          perfect_answers = users.perfect_answers + excluded.perfect_answers,
          clean_sheet_flights = users.clean_sheet_flights + excluded.clean_sheet_flights,
          ultimate_flights = users.ultimate_flights + excluded.ultimate_flights`
      )
      .bind(
        userId,
        username,
        loc.country,
        loc.region,
        loc.city,
        loc.continent,
        loc.timezone,
        nowIso,
        nowIso,
        nowMs,
        todayUtc,
        isDaily,
        isEndless,
        score,
        maxScore,
        correctCount,
        totalQuestions,
        score,
        isPerfect,
        perfectAnswers,
        isCleanSheet,
        isUltimateFlight
      ),

    env.DB
      .prepare(
        `INSERT INTO user_category_stats (
          user_id, category_id, flights_count, daily_flights, endless_flights,
          total_score, daily_total_score, endless_total_score, total_possible_score, best_score,
          total_correct, total_questions, total_duration_ms, perfect_flights,
          perfect_answers, clean_sheet_flights, ultimate_flights,
          last_played_date_utc, updated_at
        ) VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id, category_id) DO UPDATE SET
          flights_count = user_category_stats.flights_count + 1,
          daily_flights = user_category_stats.daily_flights + excluded.daily_flights,
          endless_flights = user_category_stats.endless_flights + excluded.endless_flights,
          total_score = user_category_stats.total_score + excluded.total_score,
          daily_total_score = user_category_stats.daily_total_score + excluded.daily_total_score,
          endless_total_score = user_category_stats.endless_total_score + excluded.endless_total_score,
          total_possible_score = user_category_stats.total_possible_score + excluded.total_possible_score,
          best_score = MAX(user_category_stats.best_score, excluded.best_score),
          total_correct = user_category_stats.total_correct + excluded.total_correct,
          total_questions = user_category_stats.total_questions + excluded.total_questions,
          total_duration_ms = user_category_stats.total_duration_ms + excluded.total_duration_ms,
          perfect_flights = user_category_stats.perfect_flights + excluded.perfect_flights,
          perfect_answers = user_category_stats.perfect_answers + excluded.perfect_answers,
          clean_sheet_flights = user_category_stats.clean_sheet_flights + excluded.clean_sheet_flights,
          ultimate_flights = user_category_stats.ultimate_flights + excluded.ultimate_flights,
          last_played_date_utc = CASE
            WHEN excluded.last_played_date_utc > user_category_stats.last_played_date_utc
            THEN excluded.last_played_date_utc
            ELSE user_category_stats.last_played_date_utc
          END,
          updated_at = excluded.updated_at`
      )
      .bind(
        userId,
        categoryId,
        isDaily,
        isEndless,
        score,
        dailyScoreDelta,
        endlessScoreDelta,
        maxScore,
        score,
        correctCount,
        totalQuestions,
        durationMs,
        isPerfect,
        perfectAnswers,
        isCleanSheet,
        isUltimateFlight,
        playedDateUtc,
        nowIso
      ),

    env.DB
      .prepare(
        `INSERT INTO user_daily_category_activity (
          user_id, played_date_utc, category_id,
          flights_count, daily_flights, endless_flights,
          total_score, daily_total_score, endless_total_score,
          best_score, total_correct, total_questions
        ) VALUES (?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(user_id, played_date_utc, category_id) DO UPDATE SET
          flights_count = user_daily_category_activity.flights_count + 1,
          daily_flights = user_daily_category_activity.daily_flights + excluded.daily_flights,
          endless_flights = user_daily_category_activity.endless_flights + excluded.endless_flights,
          total_score = user_daily_category_activity.total_score + excluded.total_score,
          daily_total_score = user_daily_category_activity.daily_total_score + excluded.daily_total_score,
          endless_total_score = user_daily_category_activity.endless_total_score + excluded.endless_total_score,
          best_score = MAX(user_daily_category_activity.best_score, excluded.best_score),
          total_correct = user_daily_category_activity.total_correct + excluded.total_correct,
          total_questions = user_daily_category_activity.total_questions + excluded.total_questions`
      )
      .bind(
        userId,
        playedDateUtc,
        categoryId,
        isDaily,
        isEndless,
        score,
        dailyScoreDelta,
        endlessScoreDelta,
        score,
        correctCount,
        totalQuestions
      ),

    env.DB
      .prepare(
        `INSERT INTO global_category_stats (
          category_id, flights_count, daily_flights, endless_flights,
          total_score, daily_total_score, endless_total_score, total_possible_score,
          total_correct, total_questions, best_score, perfect_flights,
          perfect_answers, clean_sheet_flights, ultimate_flights, updated_at
        ) VALUES (?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(category_id) DO UPDATE SET
          flights_count = global_category_stats.flights_count + 1,
          daily_flights = global_category_stats.daily_flights + excluded.daily_flights,
          endless_flights = global_category_stats.endless_flights + excluded.endless_flights,
          total_score = global_category_stats.total_score + excluded.total_score,
          daily_total_score = global_category_stats.daily_total_score + excluded.daily_total_score,
          endless_total_score = global_category_stats.endless_total_score + excluded.endless_total_score,
          total_possible_score = global_category_stats.total_possible_score + excluded.total_possible_score,
          total_correct = global_category_stats.total_correct + excluded.total_correct,
          total_questions = global_category_stats.total_questions + excluded.total_questions,
          best_score = MAX(global_category_stats.best_score, excluded.best_score),
          perfect_flights = global_category_stats.perfect_flights + excluded.perfect_flights,
          perfect_answers = global_category_stats.perfect_answers + excluded.perfect_answers,
          clean_sheet_flights = global_category_stats.clean_sheet_flights + excluded.clean_sheet_flights,
          ultimate_flights = global_category_stats.ultimate_flights + excluded.ultimate_flights,
          updated_at = excluded.updated_at`
      )
      .bind(
        categoryId,
        isDaily,
        isEndless,
        score,
        dailyScoreDelta,
        endlessScoreDelta,
        maxScore,
        correctCount,
        totalQuestions,
        score,
        isPerfect,
        perfectAnswers,
        isCleanSheet,
        isUltimateFlight,
        nowIso
      )
  ];

  if ((mode === 'daily' || mode === 'challenge') && challengeId) {
    stmts.push(
      env.DB
        .prepare(
          `INSERT INTO global_daily_set_stats (
            challenge_id, set_type, played_date_utc, category_id, puzzle_ids,
            flights_count, total_score, total_possible_score,
            total_correct, total_questions, best_score, perfect_flights,
            perfect_answers, clean_sheet_flights, ultimate_flights, updated_at
          ) VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
          ON CONFLICT(challenge_id) DO UPDATE SET
            puzzle_ids = COALESCE(global_daily_set_stats.puzzle_ids, excluded.puzzle_ids),
            flights_count = global_daily_set_stats.flights_count + 1,
            total_score = global_daily_set_stats.total_score + excluded.total_score,
            total_possible_score = global_daily_set_stats.total_possible_score + excluded.total_possible_score,
            total_correct = global_daily_set_stats.total_correct + excluded.total_correct,
            total_questions = global_daily_set_stats.total_questions + excluded.total_questions,
            best_score = MAX(global_daily_set_stats.best_score, excluded.best_score),
            perfect_flights = global_daily_set_stats.perfect_flights + excluded.perfect_flights,
            perfect_answers = global_daily_set_stats.perfect_answers + excluded.perfect_answers,
            clean_sheet_flights = global_daily_set_stats.clean_sheet_flights + excluded.clean_sheet_flights,
            ultimate_flights = global_daily_set_stats.ultimate_flights + excluded.ultimate_flights,
            updated_at = excluded.updated_at`
        )
        .bind(
          challengeId,
          mode,
          playedDateUtc,
          categoryId,
          puzzleIdsJson,
          score,
          maxScore,
          correctCount,
          totalQuestions,
          score,
          isPerfect,
          perfectAnswers,
          isCleanSheet,
          isUltimateFlight,
          nowIso
        )
    );
  }

  try {
    await env.DB.batch(stmts);
  } catch (err) {
    const msg = String(err && err.message ? err.message : err);
    if (/unique/i.test(msg)) {
      const dupeSession = await env.DB
        .prepare('SELECT session_id FROM flight_sessions WHERE session_id = ?')
        .bind(sessionId)
        .first();
      if (dupeSession) {
        return jsonResponse(
          { ok: true, status: 'duplicate', duplicate: true, sessionId },
          200,
          origin,
          true
        );
      }
      if (mode === 'daily') {
        const dupeDaily = await env.DB
          .prepare(
            "SELECT session_id FROM flight_sessions WHERE user_id = ? AND played_date_utc = ? AND category_id = ? AND mode = 'daily' LIMIT 1"
          )
          .bind(userId, playedDateUtc, categoryId)
          .first();
        if (dupeDaily) {
          return jsonResponse(
            { ok: false, error: 'Daily flight already recorded for this category today' },
            409,
            origin,
            true
          );
        }
      }
    }
    return jsonResponse({ ok: false, error: 'Database write failed' }, 500, origin, true);
  }

  return jsonResponse(
    {
      ok: true,
      status: 'created',
      duplicate: false,
      sessionId,
      mode,
      challengeId,
      perfectAnswers,
      isCleanSheet: Boolean(isCleanSheet),
      isUltimateFlight: Boolean(isUltimateFlight),
      location: {
        country: loc.country,
        region: loc.region,
        city: loc.city
      }
    },
    201,
    origin,
    true
  );
}

async function handleGetStats(request, env, url) {
  const origin = request.headers.get('Origin');
  const originAllowed = origin ? isOriginAllowed(origin, env) : false;

  if (origin && !originAllowed) {
    return jsonResponse({ ok: false, error: 'Forbidden origin' }, 403, origin, false, {
      'Cache-Control': 'no-store'
    });
  }

  const rawUserId = (url.searchParams.get('userId') || '').trim();
  if (!rawUserId || !UUID_V4_RE.test(rawUserId)) {
    return jsonResponse({ ok: false, error: 'Invalid or missing userId' }, 400, origin, originAllowed, {
      'Cache-Control': 'no-store'
    });
  }

  const userId = rawUserId.toLowerCase();

  const results = await env.DB.batch([
    env.DB
      .prepare(
        `SELECT user_id, username, country, region, city,
          total_flights, daily_flights, endless_flights,
          total_score, total_possible_score, total_correct, total_questions,
          best_flight_score, perfect_flights,
          perfect_answers, clean_sheet_flights, ultimate_flights
        FROM users WHERE user_id = ?`
      )
      .bind(userId),

    env.DB
      .prepare(
        `SELECT category_id, flights_count, daily_flights, endless_flights,
          total_score, daily_total_score, endless_total_score, total_possible_score, best_score,
          total_correct, total_questions, total_duration_ms,
          perfect_flights, perfect_answers, clean_sheet_flights, ultimate_flights,
          last_played_date_utc
        FROM user_category_stats
        WHERE user_id = ?
        ORDER BY total_score DESC, flights_count DESC`
      )
      .bind(userId),

    env.DB
      .prepare(
        `SELECT played_date_utc, category_id, flights_count,
          daily_flights, endless_flights,
          total_score, daily_total_score, endless_total_score,
          best_score, total_correct, total_questions
        FROM user_daily_category_activity
        WHERE user_id = ? AND played_date_utc >= date('now', '-90 days')
        ORDER BY played_date_utc DESC, category_id ASC
        LIMIT 700`
      )
      .bind(userId),

    env.DB
      .prepare(
        `SELECT total_flights, daily_flights, endless_flights, unique_users,
          total_score, total_possible_score, total_correct, total_questions,
          perfect_flights, perfect_answers, clean_sheet_flights, ultimate_flights
        FROM global_stats WHERE id = 1`
      ),

    env.DB
      .prepare(
        `SELECT category_id, flights_count, daily_flights, endless_flights,
          total_score, daily_total_score, endless_total_score, total_possible_score,
          total_correct, total_questions, best_score,
          perfect_flights, perfect_answers, clean_sheet_flights, ultimate_flights
        FROM global_category_stats
        ORDER BY flights_count DESC, total_score DESC`
      ),

    env.DB
      .prepare(
        `SELECT challenge_id, set_type, played_date_utc, category_id, puzzle_ids,
          flights_count, total_score, total_possible_score,
          total_correct, total_questions, best_score,
          perfect_flights, perfect_answers, clean_sheet_flights, ultimate_flights
        FROM global_daily_set_stats
        WHERE played_date_utc >= date('now', '-30 days')
        ORDER BY played_date_utc DESC, category_id ASC
        LIMIT 60`
      ),

    env.DB
      .prepare(
        `SELECT challenge_id, mode, played_date_utc, category_id, puzzle_ids,
          score, max_score, correct_count, total_questions, accuracy_pct, is_perfect,
          perfect_answers, is_clean_sheet, is_ultimate_flight
        FROM flight_sessions
        WHERE user_id = ? AND mode IN ('daily', 'challenge')
        ORDER BY played_at DESC
        LIMIT 100`
      )
      .bind(userId)
  ]);

  const userRow = (results[0] && results[0].results && results[0].results[0]) || null;
  const userCatRows = (results[1] && results[1].results) || [];
  const heatmapRows = (results[2] && results[2].results) || [];
  const globalRow = (results[3] && results[3].results && results[3].results[0]) || null;
  const globalCatRows = (results[4] && results[4].results) || [];
  const globalDailySetRows = (results[5] && results[5].results) || [];
  const userDailySetRows = (results[6] && results[6].results) || [];

  const uTotalFlights = userRow ? Number(userRow.total_flights || 0) : 0;
  const uTotalScore = userRow ? Number(userRow.total_score || 0) : 0;
  const uTotalCorrect = userRow ? Number(userRow.total_correct || 0) : 0;
  const uTotalQuestions = userRow ? Number(userRow.total_questions || 0) : 0;
  const uBestFlightScore = userRow ? Number(userRow.best_flight_score || 0) : 0;
  const uPerfectFlights = userRow ? Number(userRow.perfect_flights || 0) : 0;
  const uPerfectAnswers = userRow ? Number(userRow.perfect_answers || 0) : 0;
  const uCleanSheetFlights = userRow ? Number(userRow.clean_sheet_flights || 0) : 0;
  const uUltimateFlights = userRow ? Number(userRow.ultimate_flights || 0) : 0;

  let userPercentiles = {
    totalScore: null,
    totalFlights: null,
    accuracyPct: null,
    bestFlightScore: null,
    perfectAnswers: null,
    cleanSheetFlights: null,
    ultimateFlights: null,
    populationSize: 0
  };
  const categoryStandingByCat = new Map();

  if (userRow && uTotalFlights > 0) {
    const pctResults = await env.DB.batch([
      env.DB
        .prepare(
          `SELECT
            COUNT(*) AS total_users,
            SUM(CASE WHEN total_score < ? THEN 1 ELSE 0 END) AS below_score,
            SUM(CASE WHEN total_flights < ? THEN 1 ELSE 0 END) AS below_flights,
            SUM(CASE
              WHEN total_questions > 0
                AND (CAST(total_correct AS REAL) * ?) < (CAST(total_questions AS REAL) * ?)
              THEN 1 ELSE 0
            END) AS below_accuracy,
            SUM(CASE
              WHEN best_flight_score < ?
                OR (best_flight_score = ? AND perfect_flights < ?)
              THEN 1 ELSE 0
            END) AS below_best,
            SUM(CASE WHEN perfect_answers < ? THEN 1 ELSE 0 END) AS below_perfect_answers,
            SUM(CASE WHEN clean_sheet_flights < ? THEN 1 ELSE 0 END) AS below_clean_sheets,
            SUM(CASE WHEN ultimate_flights < ? THEN 1 ELSE 0 END) AS below_ultimate_flights
          FROM users
          WHERE total_flights > 0`
        )
        .bind(
          uTotalScore,
          uTotalFlights,
          uTotalQuestions,
          uTotalCorrect,
          uBestFlightScore,
          uBestFlightScore,
          uPerfectFlights,
          uPerfectAnswers,
          uCleanSheetFlights,
          uUltimateFlights
        ),

      env.DB
        .prepare(
          `SELECT
            ucs.category_id,
            COUNT(*) AS total_users,
            SUM(CASE
              WHEN (CAST(ucs.total_correct AS REAL) * ucs.total_correct * me.total_questions)
                 < (CAST(ucs.total_questions AS REAL) * me.total_correct * me.total_correct)
              THEN 1 ELSE 0
            END) AS below_count
          FROM user_category_stats ucs
          INNER JOIN user_category_stats me
            ON me.user_id = ? AND me.category_id = ucs.category_id
          WHERE ucs.total_questions > 0 AND me.total_questions > 0
          GROUP BY ucs.category_id`
        )
        .bind(userId)
    ]);

    const pRow = (pctResults[0] && pctResults[0].results && pctResults[0].results[0]) || null;
    const popSize = pRow ? Number(pRow.total_users || 0) : 0;
    userPercentiles = {
      totalScore: computePercentile(pRow ? pRow.below_score : 0, popSize),
      totalFlights: computePercentile(pRow ? pRow.below_flights : 0, popSize),
      accuracyPct: uTotalQuestions > 0
        ? computePercentile(pRow ? pRow.below_accuracy : 0, popSize)
        : null,
      bestFlightScore: computePercentile(pRow ? pRow.below_best : 0, popSize),
      perfectAnswers: computePercentile(pRow ? pRow.below_perfect_answers : 0, popSize),
      cleanSheetFlights: computePercentile(pRow ? pRow.below_clean_sheets : 0, popSize),
      ultimateFlights: computePercentile(pRow ? pRow.below_ultimate_flights : 0, popSize),
      populationSize: popSize
    };

    const catStandingRows = (pctResults[1] && pctResults[1].results) || [];
    for (const sr of catStandingRows) {
      const catPop = Number(sr.total_users || 0);
      categoryStandingByCat.set(sr.category_id, {
        standingPercentile: computePercentile(sr.below_count, catPop),
        standingPopulation: catPop
      });
    }
  }

  const user = {
    userId,
    username: userRow ? userRow.username : null,
    location: {
      country: userRow ? (userRow.country ?? null) : null,
      region: userRow ? (userRow.region ?? null) : null,
      city: userRow ? (userRow.city ?? null) : null
    },
    totalFlights: uTotalFlights,
    dailyFlights: userRow ? Number(userRow.daily_flights || 0) : 0,
    endlessFlights: userRow ? Number(userRow.endless_flights || 0) : 0,
    totalScore: uTotalScore,
    totalPossibleScore: userRow ? Number(userRow.total_possible_score || 0) : 0,
    totalCorrect: uTotalCorrect,
    totalQuestions: uTotalQuestions,
    accuracyPct: uTotalQuestions > 0 ? round2((uTotalCorrect / uTotalQuestions) * 100) : 0,
    avgScore: uTotalFlights > 0 ? round2(uTotalScore / uTotalFlights) : 0,
    bestFlightScore: uBestFlightScore,
    perfectFlights: uPerfectFlights,
    perfectAnswers: uPerfectAnswers,
    cleanSheetFlights: uCleanSheetFlights,
    ultimateFlights: uUltimateFlights,
    percentiles: userPercentiles
  };

  const parsePuzzleIds = (raw) => {
    if (typeof raw !== 'string' || !raw) return null;
    try {
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : null;
    } catch {
      return null;
    }
  };

  const userCategories = userCatRows.map((r) => {
    const fc = Number(r.flights_count || 0);
    const df = Number(r.daily_flights || 0);
    const ef = Number(r.endless_flights || 0);
    const ts = Number(r.total_score || 0);
    const dts = Number(r.daily_total_score || 0);
    const ets = Number(r.endless_total_score || 0);
    const tc = Number(r.total_correct || 0);
    const tq = Number(r.total_questions || 0);
    const standing = categoryStandingByCat.get(r.category_id) || {
      standingPercentile: null,
      standingPopulation: 0
    };
    return {
      categoryId: r.category_id,
      flightsCount: fc,
      dailyFlights: df,
      endlessFlights: ef,
      totalScore: ts,
      dailyTotalScore: dts,
      endlessTotalScore: ets,
      dailyAvgScore: df > 0 ? round2(dts / df) : 0,
      endlessAvgScore: ef > 0 ? round2(ets / ef) : 0,
      totalPossibleScore: Number(r.total_possible_score || 0),
      avgScore: fc > 0 ? round2(ts / fc) : 0,
      bestScore: Number(r.best_score || 0),
      totalCorrect: tc,
      totalQuestions: tq,
      accuracyPct: tq > 0 ? round2((tc / tq) * 100) : 0,
      totalDurationMs: Number(r.total_duration_ms || 0),
      perfectFlights: Number(r.perfect_flights || 0),
      perfectAnswers: Number(r.perfect_answers || 0),
      cleanSheetFlights: Number(r.clean_sheet_flights || 0),
      ultimateFlights: Number(r.ultimate_flights || 0),
      lastPlayedDateUtc: r.last_played_date_utc,
      standingPercentile: standing.standingPercentile,
      standingPopulation: standing.standingPopulation
    };
  });

  const userHeatmap = heatmapRows.map((r) => {
    const tc = Number(r.total_correct || 0);
    const tq = Number(r.total_questions || 0);
    return {
      date: r.played_date_utc,
      categoryId: r.category_id,
      flightsCount: Number(r.flights_count || 0),
      dailyFlights: Number(r.daily_flights || 0),
      endlessFlights: Number(r.endless_flights || 0),
      totalScore: Number(r.total_score || 0),
      dailyTotalScore: Number(r.daily_total_score || 0),
      endlessTotalScore: Number(r.endless_total_score || 0),
      bestScore: Number(r.best_score || 0),
      totalCorrect: tc,
      totalQuestions: tq,
      accuracyPct: tq > 0 ? round2((tc / tq) * 100) : 0
    };
  });

  const userDailySets = userDailySetRows.map((r) => ({
    challengeId: r.challenge_id,
    mode: r.mode,
    playedDateUtc: r.played_date_utc,
    categoryId: r.category_id,
    puzzleIds: parsePuzzleIds(r.puzzle_ids),
    score: Number(r.score || 0),
    maxScore: Number(r.max_score || 0),
    correctCount: Number(r.correct_count || 0),
    totalQuestions: Number(r.total_questions || 0),
    accuracyPct: Number(r.accuracy_pct || 0),
    isPerfect: Boolean(r.is_perfect),
    perfectAnswers: Number(r.perfect_answers || 0),
    isCleanSheet: Boolean(r.is_clean_sheet),
    isUltimateFlight: Boolean(r.is_ultimate_flight)
  }));

  const gTotalFlights = globalRow ? Number(globalRow.total_flights || 0) : 0;
  const gTotalScore = globalRow ? Number(globalRow.total_score || 0) : 0;
  const gTotalCorrect = globalRow ? Number(globalRow.total_correct || 0) : 0;
  const gTotalQuestions = globalRow ? Number(globalRow.total_questions || 0) : 0;

  const global = {
    totalFlights: gTotalFlights,
    dailyFlights: globalRow ? Number(globalRow.daily_flights || 0) : 0,
    endlessFlights: globalRow ? Number(globalRow.endless_flights || 0) : 0,
    uniqueUsers: globalRow ? Number(globalRow.unique_users || 0) : 0,
    totalScore: gTotalScore,
    totalPossibleScore: globalRow ? Number(globalRow.total_possible_score || 0) : 0,
    totalCorrect: gTotalCorrect,
    totalQuestions: gTotalQuestions,
    avgScore: gTotalFlights > 0 ? round2(gTotalScore / gTotalFlights) : 0,
    accuracyPct: gTotalQuestions > 0 ? round2((gTotalCorrect / gTotalQuestions) * 100) : 0,
    perfectFlights: globalRow ? Number(globalRow.perfect_flights || 0) : 0,
    perfectAnswers: globalRow ? Number(globalRow.perfect_answers || 0) : 0,
    cleanSheetFlights: globalRow ? Number(globalRow.clean_sheet_flights || 0) : 0,
    ultimateFlights: globalRow ? Number(globalRow.ultimate_flights || 0) : 0,
    categories: globalCatRows.map((r) => {
      const fc = Number(r.flights_count || 0);
      const df = Number(r.daily_flights || 0);
      const ef = Number(r.endless_flights || 0);
      const ts = Number(r.total_score || 0);
      const dts = Number(r.daily_total_score || 0);
      const ets = Number(r.endless_total_score || 0);
      const tc = Number(r.total_correct || 0);
      const tq = Number(r.total_questions || 0);
      return {
        categoryId: r.category_id,
        flightsCount: fc,
        dailyFlights: df,
        endlessFlights: ef,
        totalScore: ts,
        dailyTotalScore: dts,
        endlessTotalScore: ets,
        dailyAvgScore: df > 0 ? round2(dts / df) : 0,
        endlessAvgScore: ef > 0 ? round2(ets / ef) : 0,
        totalPossibleScore: Number(r.total_possible_score || 0),
        avgScore: fc > 0 ? round2(ts / fc) : 0,
        bestScore: Number(r.best_score || 0),
        totalCorrect: tc,
        totalQuestions: tq,
        accuracyPct: tq > 0 ? round2((tc / tq) * 100) : 0,
        perfectFlights: Number(r.perfect_flights || 0),
        perfectAnswers: Number(r.perfect_answers || 0),
        cleanSheetFlights: Number(r.clean_sheet_flights || 0),
        ultimateFlights: Number(r.ultimate_flights || 0)
      };
    }),
    dailySets: globalDailySetRows.map((r) => {
      const fc = Number(r.flights_count || 0);
      const ts = Number(r.total_score || 0);
      const tc = Number(r.total_correct || 0);
      const tq = Number(r.total_questions || 0);
      return {
        challengeId: r.challenge_id,
        setType: r.set_type || 'daily',
        playedDateUtc: r.played_date_utc,
        categoryId: r.category_id,
        puzzleIds: parsePuzzleIds(r.puzzle_ids),
        flightsCount: fc,
        totalScore: ts,
        totalPossibleScore: Number(r.total_possible_score || 0),
        avgScore: fc > 0 ? round2(ts / fc) : 0,
        bestScore: Number(r.best_score || 0),
        totalCorrect: tc,
        totalQuestions: tq,
        accuracyPct: tq > 0 ? round2((tc / tq) * 100) : 0,
        perfectFlights: Number(r.perfect_flights || 0),
        perfectAnswers: Number(r.perfect_answers || 0),
        cleanSheetFlights: Number(r.clean_sheet_flights || 0),
        ultimateFlights: Number(r.ultimate_flights || 0)
      };
    })
  };

  return jsonResponse(
    {
      ok: true,
      generatedAt: new Date().toISOString(),
      user,
      userCategories,
      userHeatmap,
      userDailySets,
      global
    },
    200,
    origin,
    originAllowed,
    { 'Cache-Control': 'no-store' }
  );
}

async function handlePostFeedback(request, env) {
  const origin = request.headers.get('Origin');
  const originAllowed = isOriginAllowed(origin, env);
  const secFetchSite = (request.headers.get('Sec-Fetch-Site') || '').trim().toLowerCase();

  if (!origin || !originAllowed || (secFetchSite === 'cross-site' && !originAllowed)) {
    return jsonResponse({ ok: false, error: 'Forbidden origin' }, 403, origin, false);
  }

  const contentType = (request.headers.get('Content-Type') || '').split(';')[0].trim().toLowerCase();
  if (contentType !== 'application/json') {
    return jsonResponse({ ok: false, error: 'Content-Type must be application/json' }, 400, origin, true);
  }

  const declaredLenHeader = request.headers.get('Content-Length');
  if (declaredLenHeader !== null) {
    const declaredLen = Number(declaredLenHeader);
    if (Number.isFinite(declaredLen) && declaredLen > MAX_BODY_BYTES) {
      return jsonResponse({ ok: false, error: 'Payload too large' }, 413, origin, true);
    }
  }

  let rawBuffer;
  try {
    rawBuffer = await request.arrayBuffer();
  } catch {
    return jsonResponse({ ok: false, error: 'Unable to read request body' }, 400, origin, true);
  }

  if (rawBuffer.byteLength > MAX_BODY_BYTES) {
    return jsonResponse({ ok: false, error: 'Payload too large' }, 413, origin, true);
  }

  let body;
  try {
    body = JSON.parse(new TextDecoder().decode(rawBuffer));
  } catch {
    return jsonResponse({ ok: false, error: 'Invalid JSON payload' }, 400, origin, true);
  }

  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return jsonResponse({ ok: false, error: 'JSON body must be an object' }, 400, origin, true);
  }

  for (const key of Object.keys(body)) {
    if (!ALLOWED_FEEDBACK_KEYS.has(key)) {
      return jsonResponse({ ok: false, error: `Unknown payload key: ${key}` }, 400, origin, true);
    }
  }

  const {
    feedbackId: rawFeedbackId,
    userId: rawUserId,
    username: rawUsername,
    sessionId: rawSessionId,
    challengeId: rawChallengeId,
    puzzleId: rawPuzzleId,
    categoryId,
    mode,
    playedDateUtc,
    questionIndex: rawQuestionIndex,
    questionSource: rawQuestionSource,
    difficulty: rawDifficulty,
    statementsText: rawStatementsText,
    lieLetter: rawLieLetter,
    answered: rawAnswered,
    wasCorrect: rawWasCorrect,
    selectedLetter: rawSelectedLetter,
    clientTimeMs,
    proofNonce,
    proofHash: rawProofHash
  } = body;

  if (typeof rawFeedbackId !== 'string' || !UUID_V4_RE.test(rawFeedbackId)) {
    return jsonResponse({ ok: false, error: 'Invalid feedbackId' }, 400, origin, true);
  }
  if (typeof rawUserId !== 'string' || !UUID_V4_RE.test(rawUserId)) {
    return jsonResponse({ ok: false, error: 'Invalid userId' }, 400, origin, true);
  }
  const feedbackId = rawFeedbackId.toLowerCase();
  const userId = rawUserId.toLowerCase();

  let username = null;
  if (rawUsername !== null && rawUsername !== undefined) {
    if (typeof rawUsername !== 'string' || !USERNAME_RE.test(rawUsername.trim())) {
      return jsonResponse({ ok: false, error: 'Invalid username' }, 400, origin, true);
    }
    username = rawUsername.trim();
  }

  let sessionId = null;
  if (rawSessionId !== null && rawSessionId !== undefined) {
    if (typeof rawSessionId !== 'string' || !UUID_V4_RE.test(rawSessionId)) {
      return jsonResponse({ ok: false, error: 'Invalid sessionId' }, 400, origin, true);
    }
    sessionId = rawSessionId.toLowerCase();
  }

  let challengeId = null;
  if (rawChallengeId !== null && rawChallengeId !== undefined) {
    if (typeof rawChallengeId !== 'string' || !CHALLENGE_ID_RE.test(rawChallengeId)) {
      return jsonResponse({ ok: false, error: 'Invalid challengeId' }, 400, origin, true);
    }
    challengeId = rawChallengeId;
  }

  let puzzleId = null;
  if (rawPuzzleId !== null && rawPuzzleId !== undefined) {
    if (typeof rawPuzzleId !== 'string' || !FEEDBACK_PUZZLE_ID_RE.test(rawPuzzleId.trim())) {
      return jsonResponse({ ok: false, error: 'Invalid puzzleId' }, 400, origin, true);
    }
    puzzleId = rawPuzzleId.trim();
  }

  if (typeof categoryId !== 'string' || !ALLOWED_CATEGORIES.has(categoryId)) {
    return jsonResponse({ ok: false, error: 'Invalid categoryId' }, 400, origin, true);
  }
  if (typeof mode !== 'string' || !ALLOWED_MODES.has(mode)) {
    return jsonResponse({ ok: false, error: 'Invalid mode' }, 400, origin, true);
  }

  const nowMs = Date.now();
  const playedDateMs = parseUtcDateMs(playedDateUtc);
  const todayUtcMs = parseUtcDateMs(toUtcDateString(nowMs));
  if (playedDateMs === null || Math.abs(playedDateMs - todayUtcMs) > 86400000) {
    return jsonResponse({ ok: false, error: 'Invalid playedDateUtc' }, 400, origin, true);
  }

  let questionIndex = null;
  if (rawQuestionIndex !== null && rawQuestionIndex !== undefined) {
    if (!Number.isInteger(rawQuestionIndex) || rawQuestionIndex < 1 || rawQuestionIndex > 20) {
      return jsonResponse({ ok: false, error: 'Invalid questionIndex' }, 400, origin, true);
    }
    questionIndex = rawQuestionIndex;
  }

  let questionSource = null;
  if (rawQuestionSource !== null && rawQuestionSource !== undefined) {
    if (typeof rawQuestionSource !== 'string') {
      return jsonResponse({ ok: false, error: 'Invalid questionSource' }, 400, origin, true);
    }
    questionSource = sanitizeGeoField(rawQuestionSource, 40);
  }

  let difficulty = null;
  if (rawDifficulty !== null && rawDifficulty !== undefined) {
    const normDiff = typeof rawDifficulty === 'string' ? rawDifficulty.trim().toLowerCase() : '';
    if (!ALLOWED_DIFFICULTIES.has(normDiff)) {
      return jsonResponse({ ok: false, error: 'Invalid difficulty' }, 400, origin, true);
    }
    difficulty = normDiff;
  }

  if (typeof rawStatementsText !== 'string') {
    return jsonResponse({ ok: false, error: 'Invalid statementsText' }, 400, origin, true);
  }
  const statementsText = rawStatementsText
    .replace(/\r\n?/g, '\n')
    .replace(/[\x00-\x09\x0b-\x1f\x7f]/g, '')
    .trim();
  if (!statementsText || statementsText.length > MAX_STATEMENTS_TEXT_LEN) {
    return jsonResponse({ ok: false, error: 'Invalid statementsText length' }, 400, origin, true);
  }

  let lieLetter = null;
  if (rawLieLetter !== null && rawLieLetter !== undefined) {
    const l = typeof rawLieLetter === 'string' ? rawLieLetter.trim().toUpperCase() : '';
    if (!ALLOWED_LETTERS.has(l)) {
      return jsonResponse({ ok: false, error: 'Invalid lieLetter' }, 400, origin, true);
    }
    lieLetter = l;
  }

  if (typeof rawAnswered !== 'boolean') {
    return jsonResponse({ ok: false, error: 'Invalid answered flag' }, 400, origin, true);
  }
  const answered = rawAnswered ? 1 : 0;

  let wasCorrect = null;
  if (rawWasCorrect !== null && rawWasCorrect !== undefined) {
    if (typeof rawWasCorrect !== 'boolean') {
      return jsonResponse({ ok: false, error: 'Invalid wasCorrect flag' }, 400, origin, true);
    }
    wasCorrect = rawWasCorrect ? 1 : 0;
  }

  let selectedLetter = null;
  if (rawSelectedLetter !== null && rawSelectedLetter !== undefined) {
    const s = typeof rawSelectedLetter === 'string' ? rawSelectedLetter.trim().toUpperCase() : '';
    if (!ALLOWED_LETTERS.has(s)) {
      return jsonResponse({ ok: false, error: 'Invalid selectedLetter' }, 400, origin, true);
    }
    selectedLetter = s;
  }

  if (
    typeof clientTimeMs !== 'number' ||
    !Number.isFinite(clientTimeMs) ||
    !Number.isInteger(clientTimeMs) ||
    Math.abs(nowMs - clientTimeMs) > CLIENT_CLOCK_SKEW_MS
  ) {
    return jsonResponse({ ok: false, error: 'Invalid clientTimeMs' }, 400, origin, true);
  }

  if (
    typeof proofNonce !== 'number' ||
    !Number.isInteger(proofNonce) ||
    proofNonce < 0 ||
    proofNonce > MAX_POW_NONCE
  ) {
    return jsonResponse({ ok: false, error: 'Invalid proofNonce' }, 400, origin, true);
  }
  if (typeof rawProofHash !== 'string' || !PROOF_HASH_RE.test(rawProofHash)) {
    return jsonResponse({ ok: false, error: 'Invalid proofHash' }, 400, origin, true);
  }
  const expectedProofHash = await sha256Hex(
    `${feedbackId}:${userId}:${puzzleId || ''}:${categoryId}:${playedDateUtc}:${clientTimeMs}:${proofNonce}`
  );
  if (rawProofHash.toLowerCase() !== expectedProofHash || !expectedProofHash.startsWith('00')) {
    return jsonResponse({ ok: false, error: 'Proof-of-work verification failed' }, 400, origin, true);
  }

  // Idempotency & dedup checks
  const existing = await env.DB
    .prepare('SELECT feedback_id FROM question_feedback WHERE feedback_id = ?')
    .bind(feedbackId)
    .first();
  if (existing) {
    return jsonResponse({ ok: true, duplicate: true, feedbackId }, 200, origin, true);
  }

  if (sessionId && puzzleId) {
    const dupRow = await env.DB
      .prepare('SELECT feedback_id FROM question_feedback WHERE user_id = ? AND session_id = ? AND puzzle_id = ?')
      .bind(userId, sessionId, puzzleId)
      .first();
    if (dupRow) {
      return jsonResponse({ ok: false, duplicate: true, error: 'Already reported for this session' }, 409, origin, true);
    }
  }

  const todayRow = await env.DB
    .prepare('SELECT COUNT(*) AS cnt FROM question_feedback WHERE user_id = ? AND played_date_utc = ?')
    .bind(userId, playedDateUtc)
    .first();
  if (todayRow && Number(todayRow.cnt || 0) >= DAILY_FEEDBACK_CAP) {
    return jsonResponse({ ok: false, error: 'Daily feedback limit reached' }, 429, origin, true);
  }

  const geo = extractCoarseLocation(request);
  const reportedAt = new Date(nowMs).toISOString();

  try {
    await env.DB
      .prepare(
        `INSERT INTO question_feedback (
          feedback_id, user_id, username, session_id, challenge_id, puzzle_id,
          category_id, mode, played_date_utc, question_index, question_source,
          difficulty, statements_text, lie_letter, answered, was_correct,
          selected_letter, country, region, city, reported_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
      )
      .bind(
        feedbackId,
        userId,
        username,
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
        geo.country,
        geo.region,
        geo.city,
        reportedAt
      )
      .run();
  } catch (err) {
    const msg = err && err.message ? String(err.message) : '';
    if (/UNIQUE constraint/i.test(msg)) {
      return jsonResponse({ ok: false, duplicate: true, error: 'Already reported for this session' }, 409, origin, true);
    }
    throw err;
  }

  return jsonResponse({ ok: true, feedbackId, reportedAt }, 201, origin, true);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const method = request.method.toUpperCase();

    if (method === 'OPTIONS') {
      return handleOptions(request, env);
    }

    if (url.pathname === '/api/health' && method === 'GET') {
      const origin = request.headers.get('Origin');
      const allowed = origin ? isOriginAllowed(origin, env) : false;
      if (origin && !allowed) {
        return jsonResponse({ ok: false, error: 'Forbidden origin' }, 403, origin, false);
      }
      return jsonResponse(
        { ok: true, service: 'corvus-stats' },
        200,
        origin,
        allowed,
        { 'Cache-Control': 'no-store' }
      );
    }

    if (url.pathname === '/api/session' && method === 'POST') {
      return handlePostSession(request, env);
    }

    if (url.pathname === '/api/feedback' && method === 'POST') {
      return handlePostFeedback(request, env);
    }

    if (url.pathname === '/api/stats' && method === 'GET') {
      return handleGetStats(request, env, url);
    }

    const origin = request.headers.get('Origin');
    const allowed = origin ? isOriginAllowed(origin, env) : false;
    return jsonResponse({ ok: false, error: 'Not found' }, 404, origin, allowed);
  }
};
