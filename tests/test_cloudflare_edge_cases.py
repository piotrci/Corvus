import hashlib
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS_PATH = REPO_ROOT / "tests" / "run_js_harness.mjs"
SCHEMA_PATH = REPO_ROOT / "cloudflare" / "schema.sql"
WORKER_PATH = REPO_ROOT / "cloudflare" / "worker.js"
CLOUD_STATS_PATH = REPO_ROOT / "js" / "cloud-stats.js"
SCORING_PATH = REPO_ROOT / "js" / "scoring.js"


def run_gjs_script(script_body: str, timeout: int = 30) -> dict:
    with tempfile.TemporaryDirectory() as tmpdir:
        script_file = Path(tmpdir) / "edge_case.mjs"
        script_file.write_text(script_body, encoding="utf-8")
        proc = subprocess.run(
            ["gjs", "-m", str(HARNESS_PATH), str(script_file), tmpdir],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if proc.returncode != 0:
            raise AssertionError(
                f"gjs exited with {proc.returncode}\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
            )
        lines = [ln for ln in proc.stdout.strip().splitlines() if ln.strip()]
        return json.loads(lines[-1]) if lines else {}


WORKER_HELPERS = f"""
import worker from {json.dumps(WORKER_PATH.resolve().as_uri())};

const encoder = new TextEncoder();

async function sha256Hex(str) {{
  const buf = await crypto.subtle.digest("SHA-256", encoder.encode(str));
  return Array.from(new Uint8Array(buf), b => b.toString(16).padStart(2, "0")).join("");
}}

async function makeProof(fields) {{
  for (let nonce = 0; nonce <= 100000; nonce++) {{
    const raw = `${{fields.sessionId}}:${{fields.userId}}:${{fields.categoryId}}:${{fields.score}}:${{fields.correctCount}}:${{fields.playedDateUtc}}:${{fields.clientTimeMs}}:${{nonce}}`;
    const hash = await sha256Hex(raw);
    if (hash.startsWith("00")) {{
      return {{ proofNonce: nonce, proofHash: hash }};
    }}
  }}
  throw new Error("Failed to find PoW nonce");
}}

async function buildSignedPayload(overrides = {{}}) {{
  const now = Date.now();
  const todayUtc = new Date(now).toISOString().slice(0, 10);
  const base = {{
    sessionId: crypto.randomUUID(),
    userId: crypto.randomUUID(),
    username: "Quantum Raven #42",
    categoryId: "physics",
    mode: "daily",
    challengeId: null,
    score: 520,
    maxScore: 700,
    correctCount: 6,
    totalQuestions: 7,
    durationMs: 42000,
    avgTimeSec: 6.0,
    maxStreak: 4,
    playedDateUtc: todayUtc,
    clientTimeMs: now,
    ...overrides
  }};
  return {{ ...base, ...(await makeProof(base)) }};
}}

async function postSession(env, payload, {{ origin = "https://corvus.expert", cf = {{ country: "US", region: "Texas", city: "Austin", continent: "NA", timezone: "America/Chicago" }}, extraHeaders = {{}}, rawBody = null }} = {{}}) {{
  const headers = {{ "Content-Type": "application/json", ...extraHeaders }};
  if (origin !== null) headers["Origin"] = origin;
  const req = new Request("https://corvus-expert.workers.dev/api/session", {{
    method: "POST",
    headers,
    body: rawBody !== null ? rawBody : JSON.stringify(payload),
    cf
  }});
  const res = await worker.fetch(req, env, {{}});
  const text = await res.text();
  let json = null;
  try {{ json = JSON.parse(text); }} catch {{}}
  return {{ status: res.status, json, text }};
}}
"""


class TestCloudflareEdgeCases(unittest.TestCase):
    def test_pure_js_sha256_padding_boundaries_and_utf8_differential(self):
        """Differential test of pure-JS SHA-256 fallback across 55/56/64/120-byte & UTF-8 boundaries."""
        cs_src = CLOUD_STATS_PATH.read_text(encoding="utf-8")
        inputs = [
            "",
            "A" * 54,
            "A" * 55,
            "A" * 56,
            "A" * 57,
            "A" * 63,
            "A" * 64,
            "A" * 65,
            "A" * 119,
            "A" * 120,
            "A" * 128,
            "café",
            "🐦‍⬛",
            "é" * 28,
            "🚀" * 14,
            "🚀" * 16,
            "Quantum Raven #42: 日本語 🚀 café — 55bytes?",
        ]
        expected = {s: hashlib.sha256(s.encode("utf-8")).hexdigest() for s in inputs}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            probe_mod = tmp / "cloud_stats_sha.mjs"
            probe_mod.write_text(
                cs_src + "\nexport { sha256HexSync };\n", encoding="utf-8"
            )
            no_te_mod = tmp / "cloud_stats_no_te.mjs"
            no_te_mod.write_text(
                cs_src.replace('if (typeof TextEncoder !== "undefined")', "if (false)")
                + "\nexport { sha256HexSync };\n",
                encoding="utf-8",
            )

            res = run_gjs_script(
                f"""
import {{ sha256HexSync as shaTE }} from {json.dumps(probe_mod.resolve().as_uri())};
import {{ sha256HexSync as shaNoTE }} from {json.dumps(no_te_mod.resolve().as_uri())};

export default async function(h) {{
  const expected = {json.dumps(expected)};
  const mismatches = [];
  for (const [s, expHex] of Object.entries(expected)) {{
    const h1 = shaTE(s);
    const h2 = shaNoTE(s);
    if (h1 !== expHex) mismatches.push({{ mode: "TextEncoder", s, h1, expHex }});
    if (h2 !== expHex) mismatches.push({{ mode: "manualUtf8", s, h2, expHex }});
  }}
  print(JSON.stringify({{ checked: Object.keys(expected).length * 2, mismatches }}));
}}
"""
            )
        self.assertEqual(res["mismatches"], [])

    def test_worker_utc_midnight_rollover_resets_daily_cap(self):
        """A user at 50 flights yesterday resets to flights_today_count=1 today (UTC) instead of 429."""
        res = run_gjs_script(
            f"""
{WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{ DB: db, ALLOWED_ORIGINS: "https://corvus.expert" }};
  const userId = crypto.randomUUID();
  const yesterday = new Date(Date.now() - 86400000).toISOString().slice(0, 10);
  const today = new Date().toISOString().slice(0, 10);

  const first = await postSession(env, await buildSignedPayload({{ userId, mode: "endless", playedDateUtc: yesterday }}));
  h.assertEqual(first.status, 201);

  await db.prepare(
    "UPDATE users SET last_flight_at = last_flight_at - 60000, flights_today_date = ?, flights_today_count = 50 WHERE user_id = ?"
  ).bind(yesterday, userId).run();

  const todayRes = await postSession(env, await buildSignedPayload({{ userId, mode: "endless", playedDateUtc: today }}));
  const row = await db.prepare("SELECT flights_today_date, flights_today_count FROM users WHERE user_id = ?").bind(userId).first();
  print(JSON.stringify({{ status: todayRes.status, row, today }}));
}}
"""
        )
        self.assertEqual(res["status"], 201)
        self.assertEqual(res["row"]["flights_today_date"], res["today"])
        self.assertEqual(res["row"]["flights_today_count"], 1)

    def test_worker_played_date_utc_window_and_calendar_validation(self):
        """Accept [-1, 0, +1] UTC day window; reject -2/+2 days and invalid calendar dates."""
        res = run_gjs_script(
            f"""
{WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{ DB: db, ALLOWED_ORIGINS: "https://corvus.expert" }};
  const now = Date.now();
  const day = (offset) => new Date(now + offset * 86400000).toISOString().slice(0, 10);
  const outcomes = {{}};
  for (const [label, d] of [
    ["minus2", day(-2)],
    ["minus1", day(-1)],
    ["today", day(0)],
    ["plus1", day(1)],
    ["plus2", day(2)],
    ["feb29_2026", "2026-02-29"],
    ["month13", "2026-13-01"]
  ]) {{
    const r = await postSession(env, await buildSignedPayload({{ mode: "endless", playedDateUtc: d }}));
    outcomes[label] = r.status;
  }}
  print(JSON.stringify({{ outcomes }}));
}}
"""
        )
        self.assertEqual(
            res["outcomes"],
            {
                "minus2": 400,
                "minus1": 201,
                "today": 201,
                "plus1": 201,
                "plus2": 400,
                "feb29_2026": 400,
                "month13": 400,
            },
        )

    def test_worker_concurrent_daily_race_rollback_returns_409(self):
        """If concurrent daily insert wins before batch(), batch() rolls back aggregates and returns 409."""
        res = run_gjs_script(
            f"""
{WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const userId = crypto.randomUUID();
  const today = new Date().toISOString().slice(0, 10);
  let skippedDailyCheck = false;

  const racingDb = {{
    prepare(sql) {{
      const st = db.prepare(sql);
      return {{
        bind(...args) {{
          const bound = st.bind(...args);
          return {{
            _sql: bound._sql,
            _params: bound._params,
            async first(col) {{
              if (!skippedDailyCheck && sql.includes("mode = 'daily'")) {{
                skippedDailyCheck = true;
                return null;
              }}
              return await bound.first(col);
            }},
            all: () => bound.all(),
            run: () => bound.run(),
            raw: () => bound.raw()
          }};
        }}
      }};
    }},
    async batch(stmts) {{
      await db.prepare(
        "INSERT INTO flight_sessions (session_id, user_id, mode, challenge_id, category_id, score, max_score, correct_count, total_questions, accuracy_pct, duration_ms, avg_time_sec, max_streak, is_perfect, played_date_utc, played_at, country, region, city) VALUES (?, ?, 'daily', NULL, 'physics', 500, 700, 5, 7, 71.4, 20000, 2.8, 3, 0, ?, datetime('now'), 'US', 'Texas', 'Austin')"
      ).bind(crypto.randomUUID(), userId, today).run();
      return await db.batch(stmts);
    }}
  }};

  const r = await postSession(
    {{ DB: racingDb, ALLOWED_ORIGINS: "https://corvus.expert" }},
    await buildSignedPayload({{ userId, mode: "daily", categoryId: "physics", playedDateUtc: today }})
  );
  const g = await db.prepare("SELECT total_flights FROM global_stats WHERE id = 1").first();
  print(JSON.stringify({{ status: r.status, error: r.json?.error, globalFlights: g.total_flights }}));
}}
"""
        )
        self.assertEqual(res["status"], 409)
        self.assertEqual(res["globalFlights"], 0)

    def test_worker_input_bounds_utf8_size_and_heatmap_limit(self):
        """Verify numeric/type rejections, UTF-8 byte-length > 4096 check, and 700-row heatmap cap."""
        res = run_gjs_script(
            f"""
{WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{ DB: db, ALLOWED_ORIGINS: "https://corvus.expert" }};

  const invalidCases = [
    {{ username: "<script>alert(1)</script>" }},
    {{ username: "Raven\\n#12" }},
    {{ username: "A".repeat(41) }},
    {{ score: 520.5 }},
    {{ avgTimeSec: -0.1 }},
    {{ avgTimeSec: 45.01 }},
    {{ totalQuestions: 0, maxScore: 0, correctCount: 0, score: 0 }},
    {{ totalQuestions: 21, maxScore: 2100, correctCount: 7, score: 700 }},
    {{ challengeId: "bad/id" }},
    {{ challengeId: "a".repeat(81) }}
  ];
  const statuses = [];
  for (const ov of invalidCases) {{
    const r = await postSession(env, await buildSignedPayload(ov));
    statuses.push(r.status);
  }}

  // Multi-byte UTF-8 > 4096 bytes -> 413
  const base = await buildSignedPayload({{ mode: "endless" }});
  const overUtf8 = JSON.stringify({{ ...base, username: "🐦".repeat(1100) }});
  const utf8Res = await postSession(env, base, {{ rawBody: overUtf8 }});

  // Float proofNonce -> 400
  const floatNonceRes = await postSession(env, {{ ...base, proofNonce: 1.5 }});

  // >700 heatmap rows capped at 700
  const uid = crypto.randomUUID();
  const now = Date.now();
  const stmts = [];
  for (let i = 0; i < 750; i++) {{
    const dStr = new Date(now - (i % 80) * 86400000).toISOString().slice(0, 10);
    const cat = "cat" + Math.floor(i / 80);
    stmts.push(
      db.prepare(
        "INSERT OR IGNORE INTO user_daily_category_activity (user_id, played_date_utc, category_id, flights_count, total_score, best_score, total_correct, total_questions) VALUES (?, ?, ?, 1, 500, 500, 5, 7)"
      ).bind(uid, dStr, cat)
    );
  }}
  await db.batch(stmts);
  const statsRes = await worker.fetch(
    new Request(`https://corvus-expert.workers.dev/api/stats?userId=${{uid}}`, {{ headers: {{ Origin: "https://corvus.expert" }} }}),
    env,
    {{}}
  );
  const statsJson = await statsRes.json();

  print(JSON.stringify({{
    all400: statuses.every(s => s === 400),
    utf8Status: utf8Res.status,
    floatNonceStatus: floatNonceRes.status,
    heatmapLen: statsJson.userHeatmap.length
  }}));
}}
"""
        )
        self.assertTrue(res["all400"])
        self.assertEqual(res["utf8Status"], 413)
        self.assertEqual(res["floatNonceStatus"], 400)
        self.assertEqual(res["heatmapLen"], 700)

    def test_scoring_and_cloud_payload_integration(self):
        """Verify js/scoring.js points + 1..20 question lengths produce payloads accepted by Worker."""
        res = run_gjs_script(
            f"""
import * as scoring from {json.dumps(SCORING_PATH.resolve().as_uri())};
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};
{WORKER_HELPERS}

export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{ DB: db, ALLOWED_ORIGINS: "https://corvus.expert" }};
  const identity = cs.getOrCreateClientIdentity();

  // Check calcPoints & 15s Perfect window boundary invariants
  h.assertEqual(scoring.PERFECT_WINDOW, 15.0);
  h.assertEqual(scoring.isPerfectAnswer(45.0), true);
  h.assertEqual(scoring.isPerfectAnswer(30.0), true);
  h.assertEqual(scoring.calcPoints(45.0), 100);
  h.assertEqual(scoring.calcPoints(30.0), 100);
  h.assertEqual(scoring.isPerfectAnswer(29.999), false);
  h.assert(scoring.calcPoints(29.999) <= 99, `expected <= 99 after 15s window, got ${{scoring.calcPoints(29.999)}}`);
  for (const t of [45.0, 43.0, 30.0, 29.999, 10.0, 1.0, 0.0001]) {{
    const pts = scoring.calcPoints(t);
    h.assert(pts >= 20 && pts <= 100, `calcPoints(${{t}})=${{pts}}`);
  }}
  h.assertEqual(scoring.calcPoints(0), 0);

  // Test 1-question (0.0s instant) and 10-question (45.0s max) flights end-to-end
  const p1 = await cs.buildSessionPayload({{
    sessionId: crypto.randomUUID(),
    categoryId: "mixed",
    mode: "challenge",
    challengeId: "sprint-1",
    score: scoring.calcPoints(45.0),
    correctCount: 1,
    totalQuestions: 1,
    durationMs: 0,
    avgTimeSec: 0,
    maxStreak: 1
  }}, identity);
  const r1 = await postSession(env, p1);

  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(identity.userId).run();

  const p10 = await cs.buildSessionPayload({{
    sessionId: crypto.randomUUID(),
    categoryId: "custom_astronomy",
    mode: "endless",
    score: 10 * scoring.calcPoints(0.1),
    correctCount: 10,
    totalQuestions: 10,
    durationMs: 10 * 45000,
    avgTimeSec: 45.0,
    maxStreak: 10
  }}, identity);
  const r10 = await postSession(env, p10);

  print(JSON.stringify({{ r1: r1.status, r10: r10.status, cat10: p10.categoryId }}));
}}
"""
        )
        self.assertEqual(res["r1"], 201)
        self.assertEqual(res["r10"], 201)
        self.assertEqual(res["cat10"], "custom")

    def test_worker_multi_country_unique_users_counts_per_country(self):
        """Existing user playing across US -> CA -> CA increments unique_users once per country."""
        res = run_gjs_script(
            f"""
{WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{ DB: db, ALLOWED_ORIGINS: "https://corvus.expert" }};

  const u1 = crypto.randomUUID();
  const r1 = await postSession(env, await buildSignedPayload({{ userId: u1, mode: "endless" }}), {{ cf: {{ country: "US", region: "Texas", city: "Austin" }} }});
  h.assertEqual(r1.status, 201);

  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(u1).run();
  const r2 = await postSession(env, await buildSignedPayload({{ userId: u1, mode: "endless" }}), {{ cf: {{ country: "CA", region: "Ontario", city: "Toronto" }} }});
  h.assertEqual(r2.status, 201);

  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(u1).run();
  const r3 = await postSession(env, await buildSignedPayload({{ userId: u1, mode: "endless" }}), {{ cf: {{ country: "CA", region: "Quebec", city: "Montreal" }} }});
  h.assertEqual(r3.status, 201);

  // Second user starts with missing country (UNK), then plays in US
  const u2 = crypto.randomUUID();
  const r4 = await postSession(env, await buildSignedPayload({{ userId: u2, mode: "endless" }}), {{ cf: {{}} }});
  h.assertEqual(r4.status, 201);

  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(u2).run();
  const r5 = await postSession(env, await buildSignedPayload({{ userId: u2, mode: "endless" }}), {{ cf: {{ country: "US", region: "California", city: "San Jose" }} }});
  h.assertEqual(r5.status, 201);

  const countryRows = (await db.prepare("SELECT country, flights_count, unique_users FROM global_country_stats ORDER BY country").all()).results;
  const globalRow = await db.prepare("SELECT total_flights, unique_users FROM global_stats WHERE id = 1").first();
  print(JSON.stringify({{ countryRows, globalRow }}));
}}
"""
        )
        self.assertEqual(res["globalRow"], {"total_flights": 5, "unique_users": 2})
        self.assertEqual(
            res["countryRows"],
            [
                {"country": "CA", "flights_count": 2, "unique_users": 1},
                {"country": "UNK", "flights_count": 1, "unique_users": 1},
                {"country": "US", "flights_count": 2, "unique_users": 2},
            ],
        )

    def test_worker_concurrent_first_flights_same_user_no_unique_user_double_count(self):
        """Concurrent first-ever flights for the same userId must not double-count unique_users."""
        res = run_gjs_script(
            f"""
{WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{ DB: db, ALLOWED_ORIGINS: "https://corvus.expert" }};
  const userId = crypto.randomUUID();

  const p1 = await buildSignedPayload({{ userId, mode: "daily", categoryId: "physics" }});
  const p2 = await buildSignedPayload({{ userId, mode: "daily", categoryId: "space" }});

  const [r1, r2] = await Promise.all([postSession(env, p1), postSession(env, p2)]);
  const usersCount = (await db.prepare("SELECT COUNT(*) AS cnt FROM users WHERE user_id = ?").bind(userId).first()).cnt;
  const globalRow = await db.prepare("SELECT total_flights, unique_users FROM global_stats WHERE id = 1").first();
  const countryRow = await db.prepare("SELECT flights_count, unique_users FROM global_country_stats WHERE country = 'US'").first();

  print(JSON.stringify({{
    statuses: [r1.status, r2.status],
    usersCount,
    globalRow,
    countryRow
  }}));
}}
"""
        )
        self.assertEqual(res["statuses"], [201, 201])
        self.assertEqual(res["usersCount"], 1)
        self.assertEqual(res["globalRow"], {"total_flights": 2, "unique_users": 1})
        self.assertEqual(res["countryRow"], {"flights_count": 2, "unique_users": 1})

    def test_daily_set_correlation_and_endless_separation(self):
        """Daily flights correlate to shared daily set IDs & puzzleIds; endless mode stays excluded."""
        res = run_gjs_script(
            f"""
{WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{ DB: db, ALLOWED_ORIGINS: "https://corvus.expert" }};
  const todayUtc = new Date().toISOString().slice(0, 10);
  const expectedSetId = `utc-${{todayUtc}}-physics`;
  const pids = ["phy-0001", "phy-0002", "phy-0003", "phy-0004", "phy-0005", "phy-0006", "phy-0007"];

  const u1 = crypto.randomUUID();
  const u2 = crypto.randomUUID();

  // 1. User 1 plays default daily with challengeId omitted -> server derives utc-YYYY-MM-DD-physics
  const d1 = await postSession(env, await buildSignedPayload({{
    userId: u1,
    mode: "daily",
    categoryId: "physics",
    challengeId: null,
    puzzleIds: pids,
    score: 600,
    correctCount: 7,
    maxStreak: 7
  }}));
  h.assertEqual(d1.status, 201);
  h.assertEqual(d1.json.challengeId, expectedSetId);

  // 2. User 2 plays the exact same daily set
  const d2 = await postSession(env, await buildSignedPayload({{
    userId: u2,
    mode: "daily",
    categoryId: "physics",
    challengeId: expectedSetId,
    puzzleIds: pids,
    score: 400,
    correctCount: 5,
    maxStreak: 3
  }}));
  h.assertEqual(d2.status, 201);

  // 3. User 1 plays endless (even passing a bogus challengeId -> forced to null & excluded from daily sets)
  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(u1).run();
  const e1 = await postSession(env, await buildSignedPayload({{
    userId: u1,
    mode: "endless",
    categoryId: "physics",
    challengeId: expectedSetId,
    puzzleIds: ["phy-0010", "phy-0011", "phy-0012", "phy-0013", "phy-0014", "phy-0015", "phy-0016"],
    score: 300,
    correctCount: 4,
    maxStreak: 2
  }}));
  h.assertEqual(e1.status, 201);
  h.assertEqual(e1.json.challengeId, null);

  // 4. Invalid puzzleIds rejected with 400
  const bad = await postSession(env, await buildSignedPayload({{
    userId: u2,
    mode: "endless",
    categoryId: "physics",
    puzzleIds: ["BAD ID!"]
  }}));
  h.assertEqual(bad.status, 400);

  const statsRes = await worker.fetch(
    new Request(`https://corvus-stats.corvus-expert.workers.dev/api/stats?userId=${{u1}}`, {{ headers: {{ Origin: "https://corvus.expert" }} }}),
    env,
    {{}}
  );
  const stats = await statsRes.json();

  print(JSON.stringify({{
    expectedSetId,
    userCat: stats.userCategories[0],
    globalCat: stats.global.categories[0],
    dailySets: stats.global.dailySets,
    userDailySets: stats.userDailySets,
    heatmap: stats.userHeatmap[0],
    badStatus: bad.status
  }}));
}}
"""
        )
        self.assertEqual(res["badStatus"], 400)
        self.assertEqual(res["userCat"]["flightsCount"], 2)
        self.assertEqual(res["userCat"]["dailyFlights"], 1)
        self.assertEqual(res["userCat"]["endlessFlights"], 1)
        self.assertEqual(res["userCat"]["dailyTotalScore"], 600)
        self.assertEqual(res["userCat"]["endlessTotalScore"], 300)
        self.assertEqual(res["globalCat"]["flightsCount"], 3)
        self.assertEqual(res["globalCat"]["dailyFlights"], 2)
        self.assertEqual(res["globalCat"]["endlessFlights"], 1)
        self.assertEqual(res["globalCat"]["dailyTotalScore"], 1000)
        self.assertEqual(res["globalCat"]["endlessTotalScore"], 300)
        self.assertEqual(len(res["dailySets"]), 1)
        ds = res["dailySets"][0]
        self.assertEqual(ds["challengeId"], res["expectedSetId"])
        self.assertEqual(ds["flightsCount"], 2)
        self.assertEqual(ds["avgScore"], 500)
        self.assertEqual(ds["bestScore"], 600)
        self.assertEqual(ds["perfectFlights"], 1)
        self.assertEqual(len(ds["puzzleIds"]), 7)
        self.assertEqual(len(res["userDailySets"]), 1)
        self.assertEqual(res["userDailySets"][0]["score"], 600)
        self.assertEqual(res["heatmap"]["dailyFlights"], 1)
        self.assertEqual(res["heatmap"]["endlessFlights"], 1)


if __name__ == "__main__":
    unittest.main()
