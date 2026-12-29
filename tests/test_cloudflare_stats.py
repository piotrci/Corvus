import json
import os
import re
import sqlite3
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS_PATH = REPO_ROOT / "tests" / "run_js_harness.mjs"
SCHEMA_PATH = REPO_ROOT / "cloudflare" / "schema.sql"
WORKER_PATH = REPO_ROOT / "cloudflare" / "worker.js"
CLOUD_STATS_PATH = REPO_ROOT / "js" / "cloud-stats.js"

UUID_V4_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)


def run_gjs_script(script_body: str, timeout: int = 30) -> dict:
    """Execute an ES module test script under gjs -m with Web/D1 shims."""
    with tempfile.TemporaryDirectory() as tmpdir:
        script_file = Path(tmpdir) / "case.mjs"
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
        if not lines:
            return {}
        return json.loads(lines[-1])


JS_WORKER_HELPERS = f"""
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
  const proof = await makeProof(base);
  return {{ ...base, ...proof }};
}}

function makeEnv(db, overrides = {{}}) {{
  return {{
    DB: db,
    ALLOWED_ORIGINS: "https://corvus.expert,https://www.corvus.expert",
    ALLOW_LOCAL_DEV: "false",
    ...overrides
  }};
}}

async function postSession(env, payload, {{ origin = "https://corvus.expert", cf = {{ country: "US", region: "Texas", city: "Austin", continent: "NA", timezone: "America/Chicago" }}, extraHeaders = {{}}, includeCf = true, rawBody = null, contentType = "application/json" }} = {{}}) {{
  const headers = {{ ...extraHeaders }};
  if (contentType !== null) headers["Content-Type"] = contentType;
  if (origin !== null) headers["Origin"] = origin;
  const init = {{
    method: "POST",
    headers,
    body: rawBody !== null ? rawBody : JSON.stringify(payload)
  }};
  if (includeCf && cf !== undefined) {{
    init.cf = cf;
  }}
  const req = new Request("https://corvus-expert.workers.dev/api/session", init);
  const res = await worker.fetch(req, env, {{}});
  const text = await res.text();
  let json = null;
  try {{ json = JSON.parse(text); }} catch {{}}
  return {{ status: res.status, headers: Object.fromEntries(res.headers.entries()), json, text }};
}}

async function getStats(env, query, {{ origin = "https://corvus.expert" }} = {{}}) {{
  const headers = {{}};
  if (origin !== null) headers["Origin"] = origin;
  const req = new Request(`https://corvus-expert.workers.dev/api/stats${{query}}`, {{ method: "GET", headers }});
  const res = await worker.fetch(req, env, {{}});
  const json = await res.json();
  return {{ status: res.status, headers: Object.fromEntries(res.headers.entries()), json }};
}}
"""


class TestD1Schema(unittest.TestCase):
    def test_schema_idempotency_and_seed(self):
        self.assertTrue(SCHEMA_PATH.is_file(), "cloudflare/schema.sql is missing")
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

        conn = sqlite3.connect(":memory:")
        try:
            # Execute twice to verify idempotency
            conn.executescript(schema_sql)
            conn.executescript(schema_sql)

            tables = {
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            expected_tables = {
                "users",
                "flight_sessions",
                "user_category_stats",
                "user_daily_category_activity",
                "global_stats",
                "global_category_stats",
                "global_country_stats",
            }
            self.assertTrue(
                expected_tables.issubset(tables),
                f"Missing tables: {expected_tables - tables}",
            )

            global_rows = conn.execute("SELECT id, total_flights FROM global_stats").fetchall()
            self.assertEqual(len(global_rows), 1)
            self.assertEqual(global_rows[0][0], 1)
            self.assertEqual(global_rows[0][1], 0)
        finally:
            conn.close()

    def test_schema_partial_unique_index_and_country_not_null(self):
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(schema_sql)

            indexes = {
                r[0]
                for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='index'"
                ).fetchall()
            }
            self.assertIn("idx_sessions_user_daily_unique", indexes)

            # Non-null guard on global_country_stats.country
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO global_country_stats (country, flights_count, total_score, unique_users, updated_at) "
                    "VALUES (NULL, 1, 100, 1, datetime('now'))"
                )

            # Partial unique index enforces uniqueness only when mode = 'daily'
            base_params = (
                "u1", "daily", "physics", None, 500, 700, 5, 7, 71.4, 25000, 3.57, 3, 0,
                "2026-12-28", "2026-12-28T00:00:00Z", "US", "Texas", "Austin",
            )
            insert_sql = (
                "INSERT INTO flight_sessions "
                "(session_id, user_id, mode, challenge_id, category_id, score, max_score, correct_count, "
                "total_questions, accuracy_pct, duration_ms, avg_time_sec, max_streak, is_perfect, "
                "played_date_utc, played_at, country, region, city) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
            )
            conn.execute(
                insert_sql,
                ("s1", "u1", "daily", None, "physics", 500, 700, 5, 7, 71.4, 25000, 3.57, 3, 0, "2026-12-28", "2026-12-28T00:00:00Z", "US", "Texas", "Austin"),
            )
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    insert_sql,
                    ("s2", "u1", "daily", None, "physics", 600, 700, 6, 7, 85.7, 20000, 2.85, 5, 0, "2026-12-28", "2026-12-28T00:01:00Z", "US", "Texas", "Austin"),
                )

            # Multiple endless flights on same date & category are allowed
            for sid in ("s3", "s4"):
                conn.execute(
                    insert_sql,
                    (sid, "u1", "endless", None, "physics", 400, 700, 4, 7, 57.1, 30000, 4.28, 2, 0, "2026-12-28", "2026-12-28T00:02:00Z", "US", "Texas", "Austin"),
                )
            count = conn.execute("SELECT COUNT(*) FROM flight_sessions").fetchone()[0]
            self.assertEqual(count, 3)
        finally:
            conn.close()


class TestCloudflareWorker(unittest.TestCase):
    def test_options_preflight_and_cors(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);

  const okRes = await worker.fetch(
    new Request("https://corvus-expert.workers.dev/api/session", {{
      method: "OPTIONS",
      headers: {{ Origin: "https://corvus.expert" }}
    }}),
    env,
    {{}}
  );
  h.assertEqual(okRes.status, 204, "allowed OPTIONS status");
  h.assertEqual(okRes.headers.get("Access-Control-Allow-Origin"), "https://corvus.expert");
  h.assert(okRes.headers.get("Access-Control-Allow-Methods").includes("POST"));
  h.assert(okRes.headers.get("Access-Control-Allow-Headers").toLowerCase().includes("content-type"));
  h.assertEqual(okRes.headers.get("Access-Control-Max-Age"), "86400");
  h.assert(okRes.headers.get("Vary").includes("Origin"));

  const evilRes = await worker.fetch(
    new Request("https://corvus-expert.workers.dev/api/session", {{
      method: "OPTIONS",
      headers: {{ Origin: "https://evil.example" }}
    }}),
    env,
    {{}}
  );
  h.assertEqual(evilRes.status, 403, "disallowed OPTIONS status");

  const localDisallowed = await worker.fetch(
    new Request("https://corvus-expert.workers.dev/api/session", {{
      method: "OPTIONS",
      headers: {{ Origin: "http://localhost:8000" }}
    }}),
    env,
    {{}}
  );
  h.assertEqual(localDisallowed.status, 403, "localhost disallowed when ALLOW_LOCAL_DEV=false");

  const localAllowed = await worker.fetch(
    new Request("https://corvus-expert.workers.dev/api/session", {{
      method: "OPTIONS",
      headers: {{ Origin: "http://localhost:8000" }}
    }}),
    makeEnv(db, {{ ALLOW_LOCAL_DEV: "true" }}),
    {{}}
  );
  h.assertEqual(localAllowed.status, 204, "localhost allowed when ALLOW_LOCAL_DEV=true");
  h.assertEqual(localAllowed.headers.get("Access-Control-Allow-Origin"), "http://localhost:8000");

  print(JSON.stringify({{ ok: true }}));
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])

    def test_health_endpoint(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);
  const res = await worker.fetch(new Request("https://corvus-expert.workers.dev/api/health"), env, {{}});
  const body = await res.json();
  print(JSON.stringify({{ status: res.status, body }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(res["status"], 200)
        self.assertTrue(res["body"]["ok"])
        self.assertEqual(res["body"]["service"], "corvus-stats")

    def test_post_session_modes_categories_geo_and_zero_raw_ips(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);
  const userId = crypto.randomUUID();
  const fakeIps = {{
    "CF-Connecting-IP": "203.0.113.42",
    "X-Forwarded-For": "198.51.100.7",
    "True-Client-IP": "192.0.2.9",
    "X-Real-IP": "10.0.0.5"
  }};

  const cases = [
    {{ mode: "daily", categoryId: "physics", durationMs: 0, score: 700, correctCount: 7, totalQuestions: 7, maxScore: 700, maxStreak: 7 }},
    {{ mode: "endless", categoryId: "mixed", durationMs: 7 * 46000, avgTimeSec: 45, score: 340, correctCount: 4, totalQuestions: 7, maxScore: 700, maxStreak: 2 }},
    {{ mode: "challenge", categoryId: "custom", challengeId: "weekly-mix-01", durationMs: 18500, avgTimeSec: 3.7, score: 480, correctCount: 5, totalQuestions: 5, maxScore: 500, maxStreak: 5 }},
    {{ mode: "archive", categoryId: "space", durationMs: 21000, avgTimeSec: 3.0, score: 200, correctCount: 2, totalQuestions: 7, maxScore: 700, maxStreak: 1 }}
  ];

  const responses = [];
  for (let i = 0; i < cases.length; i++) {{
    const c = cases[i];
    if (i > 0) {{
      await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(userId).run();
    }}
    db.resetMetrics();
    const payload = await buildSignedPayload({{ userId, ...c }});
    const r = await postSession(env, payload, {{ extraHeaders: fakeIps }});
    h.assertEqual(r.status, 201, `expected 201 for ${{c.mode}}/${{c.categoryId}}`);
    h.assertEqual(db.getMetrics().batchCalls, 1, "must persist in exactly 1 D1 batch");
    responses.push(r.json);
  }}

  const usersRow = await db.prepare("SELECT * FROM users WHERE user_id = ?").bind(userId).first();
  const sessionsAll = (await db.prepare("SELECT * FROM flight_sessions WHERE user_id = ?").bind(userId).all()).results;
  const catRows = (await db.prepare("SELECT * FROM user_category_stats WHERE user_id = ?").bind(userId).all()).results;
  const heatRows = (await db.prepare("SELECT * FROM user_daily_category_activity WHERE user_id = ?").bind(userId).all()).results;
  const globalRow = await db.prepare("SELECT * FROM global_stats WHERE id = 1").first();
  const globalCatRows = (await db.prepare("SELECT * FROM global_category_stats").all()).results;
  const countryRow = await db.prepare("SELECT * FROM global_country_stats WHERE country = 'US'").first();

  const dumpStr = JSON.stringify({{ usersRow, sessionsAll, catRows, heatRows, globalRow, globalCatRows, countryRow, responses }});
  for (const ip of Object.values(fakeIps)) {{
    h.assert(!dumpStr.includes(ip), `Raw IP ${{ip}} leaked into DB or response`);
  }}

  print(JSON.stringify({{ usersRow, sessionsCount: sessionsAll.length, catCount: catRows.length, heatCount: heatRows.length, globalRow, globalCatCount: globalCatRows.length, countryRow, firstResponse: responses[0] }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(res["sessionsCount"], 4)
        self.assertEqual(res["catCount"], 4)
        self.assertEqual(res["heatCount"], 4)
        self.assertEqual(res["globalCatCount"], 4)
        self.assertEqual(res["usersRow"]["total_flights"], 4)
        self.assertEqual(res["usersRow"]["total_score"], 1720)
        self.assertEqual(res["usersRow"]["country"], "US")
        self.assertEqual(res["usersRow"]["region"], "Texas")
        self.assertEqual(res["usersRow"]["city"], "Austin")
        self.assertEqual(res["usersRow"]["continent"], "NA")
        self.assertEqual(res["usersRow"]["timezone"], "America/Chicago")
        self.assertEqual(res["globalRow"]["total_flights"], 4)
        self.assertEqual(res["globalRow"]["unique_users"], 1)
        self.assertEqual(res["countryRow"]["flights_count"], 4)
        self.assertEqual(res["countryRow"]["unique_users"], 1)
        self.assertEqual(
            res["firstResponse"]["location"],
            {"country": "US", "region": "Texas", "city": "Austin"},
        )

    def test_missing_cf_country_normalizes_to_unk(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);

  const p1 = await buildSignedPayload({{ mode: "daily", categoryId: "tech" }});
  const r1 = await postSession(env, p1, {{ cf: {{}} }});
  h.assertEqual(r1.status, 201);

  const p2 = await buildSignedPayload({{ mode: "endless", categoryId: "tech" }});
  const r2 = await postSession(env, p2, {{ includeCf: false }});
  h.assertEqual(r2.status, 201);

  const rows = (await db.prepare("SELECT * FROM global_country_stats").all()).results;
  print(JSON.stringify({{ rows }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(len(res["rows"]), 1)
        self.assertEqual(res["rows"][0]["country"], "UNK")
        self.assertEqual(res["rows"][0]["flights_count"], 2)
        self.assertEqual(res["rows"][0]["unique_users"], 2)

    def test_idempotency_and_unique_constraint_rollback(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);

  const payload = await buildSignedPayload({{ mode: "daily", categoryId: "history", score: 450, correctCount: 5 }});
  const first = await postSession(env, payload);
  h.assertEqual(first.status, 201);

  // 1. Standard idempotent retry (caught at pre-check)
  const retry = await postSession(env, payload);
  h.assertEqual(retry.status, 200);
  h.assertEqual(retry.json.status, "duplicate");
  h.assertEqual(retry.json.duplicate, true);

  let g = await db.prepare("SELECT total_flights, total_score FROM global_stats WHERE id = 1").first();
  h.assertEqual(g.total_flights, 1);
  h.assertEqual(g.total_score, 450);

  // 2. Simulate race condition: pre-check misses duplicate, batch() hits UNIQUE constraint
  //    Verify batch() rolls back users/global_stats updates cleanly!
  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(payload.userId).run();
  const racePayload = await buildSignedPayload({{
    userId: payload.userId,
    mode: "daily",
    categoryId: "animals",
    score: 600,
    correctCount: 6
  }});

  // Wrap DB so pre-check on flight_sessions returns null ONCE, then concurrent row is inserted right before batch()
  let precheckIntercepted = false;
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
              if (!precheckIntercepted && sql.includes("FROM flight_sessions") && sql.includes("session_id = ?") && args[0] === racePayload.sessionId) {{
                precheckIntercepted = true;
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
      // Inject winning concurrent insert with same session_id before batch executes
      await db.prepare(
        "INSERT INTO flight_sessions (session_id, user_id, mode, challenge_id, category_id, score, max_score, correct_count, total_questions, accuracy_pct, duration_ms, avg_time_sec, max_streak, is_perfect, played_date_utc, played_at, country, region, city) VALUES (?, ?, 'daily', NULL, 'animals', 600, 700, 6, 7, 85.7, 30000, 4.2, 4, 0, ?, datetime('now'), 'US', 'Texas', 'Austin')"
      ).bind(racePayload.sessionId, racePayload.userId, racePayload.playedDateUtc).run();
      return await db.batch(stmts);
    }}
  }};

  const raceRes = await postSession(makeEnv(racingDb), racePayload);
  h.assertEqual(raceRes.status, 200, "race duplicate sessionId should return 200");
  h.assertEqual(raceRes.json.duplicate, true);

  // Because batch rolled back, global_stats and user_category_stats(animals) must NOT have incremented!
  const gAfterRace = await db.prepare("SELECT total_flights, total_score FROM global_stats WHERE id = 1").first();
  const animalsCat = await db.prepare("SELECT * FROM user_category_stats WHERE user_id = ? AND category_id = 'animals'").bind(payload.userId).first();
  h.assertEqual(gAfterRace.total_flights, 1, "global_stats total_flights rolled back");
  h.assertEqual(gAfterRace.total_score, 450, "global_stats total_score rolled back");
  h.assertEqual(animalsCat, null, "user_category_stats rolled back");

  print(JSON.stringify({{ ok: true }}));
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])

    def test_duplicate_daily_flight_returns_409_without_corruption(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);
  const userId = crypto.randomUUID();

  const p1 = await buildSignedPayload({{ userId, mode: "daily", categoryId: "popculture", score: 500, correctCount: 5 }});
  const r1 = await postSession(env, p1);
  h.assertEqual(r1.status, 201);

  // Advance last_flight_at back by 30s so cooldown does not trigger before 409 check
  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 30000 WHERE user_id = ?").bind(userId).run();

  const p2 = await buildSignedPayload({{ userId, mode: "daily", categoryId: "popculture", score: 700, correctCount: 7 }});
  const r2 = await postSession(env, p2);
  h.assertEqual(r2.status, 409, "duplicate daily flight must return 409");

  // Endless mode on same user/date/category is still allowed
  const p3 = await buildSignedPayload({{ userId, mode: "endless", categoryId: "popculture", score: 600, correctCount: 6 }});
  const r3 = await postSession(env, p3);
  h.assertEqual(r3.status, 201);

  const u = await db.prepare("SELECT total_flights, daily_flights, endless_flights, total_score FROM users WHERE user_id = ?").bind(userId).first();
  print(JSON.stringify({{ u }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(res["u"]["total_flights"], 2)
        self.assertEqual(res["u"]["daily_flights"], 1)
        self.assertEqual(res["u"]["endless_flights"], 1)
        self.assertEqual(res["u"]["total_score"], 1100)

    def test_anti_spam_rejections(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);

  // 1. Missing and disallowed Origin -> 403
  const basePayload = await buildSignedPayload();
  const missingOrigin = await postSession(env, basePayload, {{ origin: null }});
  h.assertEqual(missingOrigin.status, 403, "missing Origin");

  const badOrigin = await postSession(env, basePayload, {{ origin: "https://attacker.invalid" }});
  h.assertEqual(badOrigin.status, 403, "disallowed Origin");

  // 2. Invalid PoW -> 403 or 400
  const badPowPayload = {{ ...basePayload, proofHash: "ff" + basePayload.proofHash.slice(2) }};
  const badPow = await postSession(env, badPowPayload);
  h.assert(badPow.status === 403 || badPow.status === 400, `invalid PoW got ${{badPow.status}}`);

  // 3. Oversized payload > 4096 bytes -> 413
  const hugeBody = JSON.stringify({{ ...basePayload, username: "A".repeat(4200) }});
  const hugeRes = await postSession(env, basePayload, {{ rawBody: hugeBody }});
  h.assertEqual(hugeRes.status, 413, "oversized payload");

  // 4. Unknown fields -> 400
  const unknownPayload = await buildSignedPayload({{ extraEvilField: "x" }});
  const unknownRes = await postSession(env, unknownPayload);
  h.assertEqual(unknownRes.status, 400, "unknown field");

  // 5. Impossible score math / bounds -> 400
  const badCases = [
    {{ score: 601, correctCount: 6 }},        // > correctCount * 100
    {{ score: 119, correctCount: 6 }},        // < correctCount * 20
    {{ score: 20, correctCount: 0 }},         // correctCount == 0 && score > 0
    {{ maxScore: 600, totalQuestions: 7 }},   // maxScore !== totalQuestions * 100
    {{ maxStreak: 5, correctCount: 4 }},      // maxStreak > correctCount
    {{ durationMs: -1 }},                     // negative durationMs
    {{ durationMs: 7 * 46000 + 1 }},          // durationMs > totalQuestions * 46000
    {{ categoryId: "not-a-category" }},       // invalid category
    {{ mode: "cheating" }},                   // invalid mode
    {{ playedDateUtc: new Date(Date.now() - 3 * 86400000).toISOString().slice(0, 10) }}, // out-of-window date
    {{ clientTimeMs: Date.now() - 20 * 60000 }} // out-of-window clientTimeMs
  ];
  for (const bc of badCases) {{
    const p = await buildSignedPayload(bc);
    const r = await postSession(env, p);
    h.assertEqual(r.status, 400, `expected 400 for ${{JSON.stringify(bc)}}, got ${{r.status}} (${{r.text}})`);
  }}

  // 6. Cooldown < 10s -> 429
  const spamUser = crypto.randomUUID();
  const s1 = await postSession(env, await buildSignedPayload({{ userId: spamUser, mode: "endless" }}));
  h.assertEqual(s1.status, 201);
  const s2 = await postSession(env, await buildSignedPayload({{ userId: spamUser, mode: "endless" }}));
  h.assertEqual(s2.status, 429, "cooldown < 10s should return 429");

  // 7. Daily cap >= 50 -> 429
  const todayUtc = new Date().toISOString().slice(0, 10);
  await db.prepare(
    "UPDATE users SET last_flight_at = last_flight_at - 60000, flights_today_date = ?, flights_today_count = 50 WHERE user_id = ?"
  ).bind(todayUtc, spamUser).run();
  const s3 = await postSession(env, await buildSignedPayload({{ userId: spamUser, mode: "endless" }}));
  h.assertEqual(s3.status, 429, "daily cap >= 50 should return 429");

  print(JSON.stringify({{ ok: true, testedBadCases: badCases.length }}));
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])
        self.assertGreaterEqual(res["testedBadCases"], 10)

    def test_get_stats_validation_zero_user_populated_and_90_day_heatmap(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);

  // Missing / malformed userId -> 400
  const missingRes = await getStats(env, "");
  h.assertEqual(missingRes.status, 400);
  const badRes = await getStats(env, "?userId=not-a-uuid");
  h.assertEqual(badRes.status, 400);
  const badOriginRes = await getStats(env, `?userId=${{crypto.randomUUID()}}`, {{ origin: "https://evil.example" }});
  h.assertEqual(badOriginRes.status, 403);

  // Populate 2 users across multiple categories
  const u1 = crypto.randomUUID();
  const u2 = crypto.randomUUID();
  await postSession(env, await buildSignedPayload({{ userId: u1, username: "Nova Crow #11", categoryId: "physics", mode: "daily", score: 700, correctCount: 7 }}));
  await db.prepare("UPDATE users SET last_flight_at = last_flight_at - 60000 WHERE user_id = ?").bind(u1).run();
  await postSession(env, await buildSignedPayload({{ userId: u1, username: "Nova Crow #11", categoryId: "space", mode: "endless", score: 500, correctCount: 5 }}));
  await postSession(env, await buildSignedPayload({{ userId: u2, username: "Quasar Owl #22", categoryId: "physics", mode: "daily", score: 400, correctCount: 4 }}));

  // Insert an old (>90 day) heatmap row for u1 to verify 90-day cutoff
  const oldDate = new Date(Date.now() - 120 * 86400000).toISOString().slice(0, 10);
  await db.prepare(
    "INSERT INTO user_daily_category_activity (user_id, played_date_utc, category_id, flights_count, total_score, best_score, total_correct, total_questions) VALUES (?, ?, 'physics', 1, 300, 300, 3, 7)"
  ).bind(u1, oldDate).run();

  // Zero-flight valid userId
  const uZero = crypto.randomUUID();
  const zeroRes = await getStats(env, `?userId=${{uZero}}`);
  h.assertEqual(zeroRes.status, 200);
  h.assertEqual(zeroRes.headers["cache-control"], "no-store");

  // Populated user u1
  const popRes = await getStats(env, `?userId=${{u1}}`);
  h.assertEqual(popRes.status, 200);

  print(JSON.stringify({{ zero: zeroRes.json, pop: popRes.json, oldDate }}));
}}
"""
        res = run_gjs_script(script)
        zero = res["zero"]
        self.assertTrue(zero["ok"])
        self.assertIsNone(zero["user"]["username"])
        self.assertEqual(zero["user"]["totalFlights"], 0)
        self.assertEqual(zero["user"]["location"], {"country": None, "region": None, "city": None})
        self.assertEqual(zero["userCategories"], [])
        self.assertEqual(zero["userHeatmap"], [])
        self.assertEqual(zero["global"]["totalFlights"], 3)
        self.assertEqual(zero["global"]["uniqueUsers"], 2)

        pop = res["pop"]
        self.assertEqual(pop["user"]["username"], "Nova Crow #11")
        self.assertEqual(pop["user"]["totalFlights"], 2)
        self.assertEqual(pop["user"]["totalScore"], 1200)
        self.assertEqual(pop["user"]["bestFlightScore"], 700)
        self.assertEqual(pop["user"]["perfectFlights"], 1)
        self.assertEqual(len(pop["userCategories"]), 2)
        self.assertEqual(len(pop["userHeatmap"]), 2)
        self.assertNotIn(res["oldDate"], [row["date"] for row in pop["userHeatmap"]])
        self.assertEqual(pop["global"]["totalFlights"], 3)
        self.assertEqual(pop["global"]["totalScore"], 1600)
        self.assertTrue(len(pop["global"]["categories"]) >= 2)

    def test_personal_and_category_percentiles(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);
  const now = Date.now();
  const today = new Date(now).toISOString().slice(0, 10);
  const uNew = crypto.randomUUID();
  const u1 = crypto.randomUUID();
  const u2 = crypto.randomUUID();
  const u3 = crypto.randomUUID();

  // Helper to insert a valid flight session with cooldown reset
  const postFlight = async (userId, username, score, correctCount, mode = "endless") => {{
    const p = await buildSignedPayload({{
      userId,
      username,
      categoryId: "physics",
      mode,
      score,
      correctCount,
      maxStreak: Math.min(2, correctCount),
      totalQuestions: 7,
      playedDateUtc: today,
      clientTimeMs: now
    }});
    const r = await postSession(env, p);
    h.assertEqual(r.status, 201, `postFlight failed for ${{username}}: ${{r.text}}`);
    await db.prepare("UPDATE users SET last_flight_at = 0 WHERE user_id = ?").bind(userId).run();
  }};

  const fetchStats = async (userId) => {{
    const r = await getStats(env, `?userId=${{userId}}`);
    h.assertEqual(r.status, 200);
    return r.json;
  }};

  // 0. Brand-new user with zero flights -> all null
  const zeroStats = await fetchStats(uNew);

  // 1. Solo pilot -> populationSize 1, percentiles null
  await postFlight(u1, "Solo One #01", 700, 7);
  const soloStats = await fetchStats(u1);

  // 2. Add u2 (2 flights, 6/7 each = 85.7%, total 1200) and u3 (3 flights, 2/7 each = 28.6%, total 300)
  await postFlight(u2, "Steady Two #02", 600, 6);
  await postFlight(u2, "Steady Two #02", 600, 6);
  await postFlight(u3, "Volume Three #03", 100, 2);
  await postFlight(u3, "Volume Three #03", 100, 2);
  await postFlight(u3, "Volume Three #03", 100, 2);

  const s1 = await fetchStats(u1);
  const s2 = await fetchStats(u2);
  const s3 = await fetchStats(u3);

  // 3. Add u4 with identical 7/7 accuracy but lower best score (650/1*) to test exact tie & tie-break
  const u4 = crypto.randomUUID();
  await postFlight(u4, "Tie Four #04", 650, 7);
  const s1After = await fetchStats(u1);
  const s4After = await fetchStats(u4);

  print(JSON.stringify({{ zeroStats, soloStats, s1, s2, s3, s1After, s4After }}));
}}
"""
        res = run_gjs_script(script)

        # Zero flights
        z = res["zeroStats"]["user"]["percentiles"]
        self.assertEqual(z["populationSize"], 0)
        self.assertIsNone(z["totalScore"])
        self.assertIsNone(z["totalFlights"])
        self.assertIsNone(z["accuracyPct"])
        self.assertIsNone(z["bestFlightScore"])

        # Solo pilot
        solo_p = res["soloStats"]["user"]["percentiles"]
        self.assertEqual(solo_p["populationSize"], 1)
        self.assertIsNone(solo_p["totalScore"])
        solo_cat = res["soloStats"]["userCategories"][0]
        self.assertEqual(solo_cat["standingPopulation"], 1)
        self.assertIsNone(solo_cat["standingPercentile"])

        # 3-pilot population
        self.assertEqual(res["s1"]["user"]["percentiles"], {
            "totalScore": 50,
            "totalFlights": 0,
            "accuracyPct": 100,
            "bestFlightScore": 100,
            "perfectAnswers": 0,
            "cleanSheetFlights": 100,
            "ultimateFlights": 0,
            "populationSize": 3,
        })
        self.assertEqual(res["s1"]["userCategories"][0]["standingPercentile"], 50)
        self.assertEqual(res["s1"]["userCategories"][0]["standingPopulation"], 3)

        # u2 (2 flights @ 85.7%, c^2/q = 10.29) beats both u1 (7.00) and u3 (1.71)
        self.assertEqual(res["s2"]["user"]["percentiles"], {
            "totalScore": 100,
            "totalFlights": 50,
            "accuracyPct": 50,
            "bestFlightScore": 50,
            "perfectAnswers": 0,
            "cleanSheetFlights": 0,
            "ultimateFlights": 0,
            "populationSize": 3,
        })
        self.assertEqual(res["s2"]["userCategories"][0]["standingPercentile"], 100)

        # u3 (3 flights @ 28.6%, c^2/q = 1.71) leads in flights but ranks last in weighted category standing
        self.assertEqual(res["s3"]["user"]["percentiles"], {
            "totalScore": 0,
            "totalFlights": 100,
            "accuracyPct": 0,
            "bestFlightScore": 0,
            "perfectAnswers": 0,
            "cleanSheetFlights": 0,
            "ultimateFlights": 0,
            "populationSize": 3,
        })
        self.assertEqual(res["s3"]["userCategories"][0]["standingPercentile"], 0)

        # Exact accuracy tie between u1 (7/7) and u4 (7/7): both strictly beat 2/3 others -> 67%
        self.assertEqual(res["s1After"]["user"]["percentiles"]["accuracyPct"], 67)
        self.assertEqual(res["s4After"]["user"]["percentiles"]["accuracyPct"], 67)
        # Best score: u1 (700/1*) beats u4 (650/1*)
        self.assertEqual(res["s1After"]["user"]["percentiles"]["bestFlightScore"], 100)
        self.assertEqual(res["s4After"]["user"]["percentiles"]["bestFlightScore"], 67)
        # Global section remains untouched (no percentile fields injected on global)
        self.assertNotIn("percentiles", res["s1After"]["global"])

    def test_perfect_answers_clean_sheet_and_ultimate_flight(self):
        script = f"""
{JS_WORKER_HELPERS}
export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);
  const u1 = crypto.randomUUID();
  const u2 = crypto.randomUUID();

  // 1. Reject invalid perfectAnswers bounds
  const badCases = [
    {{ score: 600, correctCount: 6, perfectAnswers: 7 }},   // > correctCount
    {{ score: 600, correctCount: 6, perfectAnswers: -1 }},  // negative
    {{ score: 600, correctCount: 6, perfectAnswers: 2.5 }}, // float
    {{ score: 600, correctCount: 6, perfectAnswers: 0 }},   // max allowed with 0 perfect is 6*99 = 594
    {{ score: 299, correctCount: 5, perfectAnswers: 2 }},   // min allowed is 2*100 + 3*20 = 260 (ok) -> test 259
    {{ score: 0, correctCount: 0, perfectAnswers: 1 }}      // perfectAnswers > 0 on 0 correct
  ];
  badCases[4] = {{ score: 259, correctCount: 5, perfectAnswers: 2 }};
  for (const bc of badCases) {{
    const r = await postSession(env, await buildSignedPayload({{ mode: "endless", ...bc }}));
    h.assertEqual(r.status, 400, `expected 400 for ${{JSON.stringify(bc)}}, got ${{r.status}} (${{r.text}})`);
  }}

  // 2. u1: 5/5 challenge flight (legacy isPerfect=1, NOT cleanSheet or ultimate because < 7)
  const c5 = await postSession(env, await buildSignedPayload({{
    userId: u1,
    username: "Pilot One #01",
    mode: "challenge",
    categoryId: "physics",
    challengeId: "mini-5",
    totalQuestions: 5,
    maxScore: 500,
    correctCount: 5,
    perfectAnswers: 5,
    score: 500,
    maxStreak: 5
  }}));
  h.assertEqual(c5.status, 201);
  h.assertEqual(c5.json.isCleanSheet, false);
  h.assertEqual(c5.json.isUltimateFlight, false);
  h.assertEqual(c5.json.perfectAnswers, 5);

  await db.prepare("UPDATE users SET last_flight_at = 0 WHERE user_id = ?").bind(u1).run();

  // 3. u1: 7/7 Clean Sheet (3 perfect, 4 non-perfect -> score 300 + 4*85 = 640)
  const cs7 = await postSession(env, await buildSignedPayload({{
    userId: u1,
    username: "Pilot One #01",
    mode: "daily",
    categoryId: "physics",
    totalQuestions: 7,
    maxScore: 700,
    correctCount: 7,
    perfectAnswers: 3,
    score: 640,
    maxStreak: 7
  }}));
  h.assertEqual(cs7.status, 201);
  h.assertEqual(cs7.json.isCleanSheet, true);
  h.assertEqual(cs7.json.isUltimateFlight, false);
  h.assertEqual(cs7.json.perfectAnswers, 3);

  // 4. u2: 7/7 Ultimate Flight (all 7 perfect -> 700/700)
  const uf7 = await postSession(env, await buildSignedPayload({{
    userId: u2,
    username: "Pilot Two #02",
    mode: "daily",
    categoryId: "physics",
    totalQuestions: 7,
    maxScore: 700,
    correctCount: 7,
    perfectAnswers: 7,
    score: 700,
    maxStreak: 7
  }}));
  h.assertEqual(uf7.status, 201);
  h.assertEqual(uf7.json.isCleanSheet, true);
  h.assertEqual(uf7.json.isUltimateFlight, true);
  h.assertEqual(uf7.json.perfectAnswers, 7);

  const s1 = (await getStats(env, `?userId=${{u1}}`)).json;
  const s2 = (await getStats(env, `?userId=${{u2}}`)).json;
  print(JSON.stringify({{ s1, s2 }}));
}}
"""
        res = run_gjs_script(script)
        s1 = res["s1"]
        s2 = res["s2"]

        self.assertEqual(s1["user"]["perfectAnswers"], 8)
        self.assertEqual(s1["user"]["cleanSheetFlights"], 1)
        self.assertEqual(s1["user"]["ultimateFlights"], 0)
        self.assertEqual(s1["user"]["perfectFlights"], 2)  # legacy 5/5 + 7/7
        self.assertEqual(s1["user"]["percentiles"]["perfectAnswers"], 100)
        self.assertEqual(s1["user"]["percentiles"]["cleanSheetFlights"], 0)
        self.assertEqual(s1["user"]["percentiles"]["ultimateFlights"], 0)

        self.assertEqual(s2["user"]["perfectAnswers"], 7)
        self.assertEqual(s2["user"]["cleanSheetFlights"], 1)
        self.assertEqual(s2["user"]["ultimateFlights"], 1)
        self.assertEqual(s2["user"]["percentiles"]["perfectAnswers"], 0)
        self.assertEqual(s2["user"]["percentiles"]["cleanSheetFlights"], 0)
        self.assertEqual(s2["user"]["percentiles"]["ultimateFlights"], 100)

        self.assertEqual(s2["global"]["perfectAnswers"], 15)
        self.assertEqual(s2["global"]["cleanSheetFlights"], 2)
        self.assertEqual(s2["global"]["ultimateFlights"], 1)
        self.assertEqual(s2["global"]["categories"][0]["perfectAnswers"], 15)
        self.assertEqual(s2["global"]["categories"][0]["cleanSheetFlights"], 2)
        self.assertEqual(s2["global"]["categories"][0]["ultimateFlights"], 1)

    def test_migration_0002_backfills_legacy_database(self):
        migration_path = REPO_ROOT / "cloudflare" / "migrations" / "0002_perfect_clean_ultimate.sql"
        self.assertTrue(migration_path.is_file(), "migration 0002 is missing")
        migration_sql = migration_path.read_text(encoding="utf-8")

        # Minimal pre-0002 legacy schema
        legacy_sql = """
CREATE TABLE users (
  user_id TEXT PRIMARY KEY, username TEXT NOT NULL,
  first_seen_at TEXT NOT NULL, last_seen_at TEXT NOT NULL,
  total_flights INTEGER NOT NULL DEFAULT 0, perfect_flights INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE flight_sessions (
  session_id TEXT PRIMARY KEY, user_id TEXT NOT NULL, mode TEXT NOT NULL,
  category_id TEXT NOT NULL, challenge_id TEXT,
  score INTEGER NOT NULL, max_score INTEGER NOT NULL,
  correct_count INTEGER NOT NULL, total_questions INTEGER NOT NULL,
  is_perfect INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE user_category_stats (
  user_id TEXT NOT NULL, category_id TEXT NOT NULL,
  flights_count INTEGER NOT NULL DEFAULT 0, perfect_flights INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (user_id, category_id)
);
CREATE TABLE global_stats (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  total_flights INTEGER NOT NULL DEFAULT 0, perfect_flights INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE global_category_stats (
  category_id TEXT PRIMARY KEY NOT NULL,
  flights_count INTEGER NOT NULL DEFAULT 0, perfect_flights INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE global_daily_set_stats (
  challenge_id TEXT PRIMARY KEY NOT NULL,
  flights_count INTEGER NOT NULL DEFAULT 0, perfect_flights INTEGER NOT NULL DEFAULT 0
);
INSERT INTO users VALUES ('u1', 'Legacy Pilot #1', '2026-12-01', '2026-12-01', 3, 3);
INSERT INTO flight_sessions VALUES
  ('s1', 'u1', 'daily', 'physics', 'utc-2026-12-01-physics', 640, 700, 7, 7, 1),
  ('s2', 'u1', 'daily', 'history', 'utc-2026-12-01-history', 700, 700, 7, 7, 1),
  ('s3', 'u1', 'challenge', 'physics', 'mini-5', 500, 500, 5, 5, 1);
INSERT INTO user_category_stats VALUES ('u1', 'physics', 2, 2), ('u1', 'history', 1, 1);
INSERT INTO global_stats VALUES (1, 3, 3);
INSERT INTO global_category_stats VALUES ('physics', 2, 2), ('history', 1, 1);
INSERT INTO global_daily_set_stats VALUES ('utc-2026-12-01-physics', 1, 1), ('utc-2026-12-01-history', 1, 1);
"""
        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(legacy_sql)
            conn.executescript(migration_sql)

            u = conn.execute("SELECT perfect_answers, clean_sheet_flights, ultimate_flights FROM users WHERE user_id='u1'").fetchone()
            self.assertEqual(u, (7, 2, 1))

            g = conn.execute("SELECT perfect_answers, clean_sheet_flights, ultimate_flights FROM global_stats WHERE id=1").fetchone()
            self.assertEqual(g, (7, 2, 1))

            phy_cat = conn.execute("SELECT perfect_answers, clean_sheet_flights, ultimate_flights FROM user_category_stats WHERE user_id='u1' AND category_id='physics'").fetchone()
            his_cat = conn.execute("SELECT perfect_answers, clean_sheet_flights, ultimate_flights FROM user_category_stats WHERE user_id='u1' AND category_id='history'").fetchone()
            self.assertEqual(phy_cat, (0, 1, 0))
            self.assertEqual(his_cat, (7, 1, 1))
        finally:
            conn.close()


class TestFrontendCloudStatsAndIntegration(unittest.TestCase):
    def test_identity_persistence_uniqueness_and_storage_fallback(self):
        script = f"""
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};

export default async function(h) {{
  const id1 = cs.getOrCreateClientIdentity();
  h.assertMatch(id1.userId, /^[0-9a-f]{{8}}-[0-9a-f]{{4}}-4[0-9a-f]{{3}}-[89ab][0-9a-f]{{3}}-[0-9a-f]{{12}}$/);
  h.assertMatch(id1.username, /^[A-Za-z0-9 #-]+$/);
  h.assertEqual(localStorage.getItem("corvus_cloud_uid_v1"), id1.userId);
  h.assertEqual(localStorage.getItem("corvus_cloud_username_v1"), id1.username);

  // Simulated page reload via fresh module instance sharing the same localStorage
  const csReloaded = await import({json.dumps(CLOUD_STATS_PATH.resolve().as_uri())} + "?reload=1");
  const id2 = csReloaded.getOrCreateClientIdentity();
  h.assertEqual(id2.userId, id1.userId);
  h.assertEqual(id2.username, id1.username);

  // Distinct IDs receive distinct funny usernames
  const names = new Set();
  for (let i = 0; i < 20; i++) {{
    names.add(cs.generateFunnyUsername(crypto.randomUUID()));
  }}
  h.assert(names.size >= 18, `expected diverse usernames, got ${{names.size}} unique out of 20`);

  // Private/restricted localStorage error fallback
  const csFault = await import({json.dumps(CLOUD_STATS_PATH.resolve().as_uri())} + "?fault=1");
  h.resetStorage();
  h.setStorageFaultMode({{
    getError: new Error("SecurityError: storage disabled"),
    setError: new Error("QuotaExceededError: storage blocked")
  }});
  const fallbackId = csFault.getOrCreateClientIdentity();
  h.assertMatch(fallbackId.userId, /^[0-9a-f]{{8}}-[0-9a-f]{{4}}-4[0-9a-f]{{3}}-[89ab][0-9a-f]{{3}}-[0-9a-f]{{12}}$/);
  h.assert(fallbackId.username.length >= 3);

  print(JSON.stringify({{ ok: true, id1, fallbackId, uniqueCount: names.size }}));
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])
        self.assertRegex(res["id1"]["userId"], UUID_V4_RE)

    def test_pure_js_sha256_pow_fallback_passes_worker(self):
        script = f"""
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};
{JS_WORKER_HELPERS}

export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);

  // Disable WebCrypto SubtleCrypto to force pure-JS SHA-256 fallback in js/cloud-stats.js
  h.setSubtleEnabled(false);
  h.assertEqual(typeof crypto.subtle, "undefined", "crypto.subtle must be absent");

  const identity = cs.getOrCreateClientIdentity();
  const payload = await cs.buildSessionPayload({{
    sessionId: crypto.randomUUID(),
    categoryId: "custom_mythology",
    mode: "endless",
    challengeId: null,
    score: 540,
    maxScore: 700,
    correctCount: 6,
    totalQuestions: 7,
    durationMs: 28000,
    avgTimeSec: 4.0,
    maxStreak: 4,
    playedDateUtc: new Date().toISOString().slice(0, 10)
  }}, identity);

  h.assertEqual(payload.categoryId, "custom", "custom_* categoryId normalized to 'custom'");
  h.assertMatch(payload.proofHash, /^00[0-9a-f]{{62}}$/, "fallback PoW hash must start with 00");

  // Re-enable subtle only on Worker side (Cloudflare runtime always has crypto.subtle)
  h.setSubtleEnabled(true);
  const res = await postSession(env, payload);
  h.assertEqual(res.status, 201, `Worker rejected fallback PoW: ${{res.text}}`);

  print(JSON.stringify({{ ok: true, status: res.status }}));
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])
        self.assertEqual(res["status"], 201)

    def test_submit_flight_keepalive_and_single_write_dedup(self):
        script = f"""
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};

export default async function(h) {{
  h.setFetchHandler(async (url, init) => {{
    return Response.json({{ ok: true, status: "created", duplicate: false }}, {{ status: 201 }});
  }});

  const summary = {{
    sessionId: crypto.randomUUID(),
    categoryId: "physics",
    mode: "daily",
    challengeId: null,
    score: 620,
    maxScore: 700,
    correctCount: 7,
    totalQuestions: 7,
    durationMs: 22000,
    avgTimeSec: 3.14,
    maxStreak: 7,
    playedDateUtc: new Date().toISOString().slice(0, 10)
  }};

  cs.setCloudStatsEnabled(false);
  await cs.submitFlightToCloud(summary);
  h.assertEqual(h.getFetchCalls().length, 0, "disabled mode must send 0 requests");

  cs.setCloudStatsEnabled(true);
  await cs.submitFlightToCloud(summary);
  await cs.submitFlightToCloud(summary); // duplicate call for same sessionId

  const calls = h.getFetchCalls();
  h.assertEqual(calls.length, 1, "must send at most 1 POST /api/session per flight");
  h.assertEqual(calls[0].method, "POST");
  h.assert(calls[0].url.endsWith("/api/session"));
  h.assertEqual(calls[0].keepalive, true, "keepalive must be true");

  print(JSON.stringify({{ ok: true, callCount: calls.length }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(res["callCount"], 1)

    def test_fetch_cloud_stats_caching_dedup_and_force_refresh(self):
        script = f"""
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};

export default async function(h) {{
  let serverCalls = 0;
  h.setFetchHandler(async (url) => {{
    serverCalls += 1;
    await new Promise(r => setTimeout(r, 15));
    const u = new URL(url);
    return Response.json({{
      ok: true,
      generatedAt: new Date().toISOString(),
      user: {{ userId: u.searchParams.get("userId"), username: "Astro Crow #17", totalFlights: serverCalls, location: {{ country: "US", region: "Texas", city: "Austin" }} }},
      userCategories: [],
      userHeatmap: [],
      global: {{ totalFlights: 100 + serverCalls, categories: [] }}
    }}, {{ status: 200 }});
  }});

  cs.setCloudStatsEnabled(true);
  cs.getOrCreateClientIdentity();
  // 0 reads before opening stats view
  h.assertEqual(h.getFetchCalls().length, 0, "0 reads before fetchCloudStats");

  // Concurrent calls on first open deduplicate into 1 GET /api/stats
  const [r1, r2] = await Promise.all([cs.fetchCloudStats(), cs.fetchCloudStats()]);
  h.assertEqual(h.getFetchCalls().length, 1, "concurrent first open must fire 1 GET");
  h.assertEqual(r1.user.totalFlights, 1);
  h.assertEqual(r2.user.totalFlights, 1);

  // Repeat open uses cache (0 network reads)
  const r3 = await cs.fetchCloudStats();
  h.assertEqual(h.getFetchCalls().length, 1, "repeat open must use cache");
  h.assertEqual(r3.fromCache, true);

  // Simulated reload with populated localStorage cache -> still 0 network reads
  const csReloaded = await import({json.dumps(CLOUD_STATS_PATH.resolve().as_uri())} + "?cached=1");
  csReloaded.setCloudStatsEnabled(true);
  const r4 = await csReloaded.fetchCloudStats();
  h.assertEqual(h.getFetchCalls().length, 1, "localStorage cache across reload must avoid network read");
  h.assertEqual(r4.fromCache, true);

  // Explicit forceRefresh triggers fresh GET
  const r5 = await csReloaded.fetchCloudStats({{ forceRefresh: true }});
  h.assertEqual(h.getFetchCalls().length, 2, "forceRefresh must hit network");
  h.assertEqual(r5.user.totalFlights, 2);

  print(JSON.stringify({{ ok: true, calls: h.getFetchCalls().length }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(res["calls"], 2)

    def test_fetch_cloud_stats_30s_cooldown_and_reload_persistence(self):
        script = f"""
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};

export default async function(h) {{
  let serverCalls = 0;
  h.setFetchHandler(async (url) => {{
    serverCalls += 1;
    const u = new URL(url);
    return Response.json({{
      ok: true,
      generatedAt: new Date().toISOString(),
      user: {{ userId: u.searchParams.get("userId"), username: "Astro Crow #17", totalFlights: serverCalls, location: {{ country: "US", region: "Texas", city: "Austin" }} }},
      userCategories: [],
      userHeatmap: [],
      global: {{ totalFlights: 100 + serverCalls, categories: [] }}
    }}, {{ status: 200 }});
  }});

  cs.setCloudStatsEnabled(true);
  const id = cs.getOrCreateClientIdentity();
  h.assertEqual(cs.STATS_REFRESH_COOLDOWN_MS, 30000);

  // First read hits the network
  const r1 = await cs.fetchCloudStats({{ forceRefresh: true, minIntervalMs: cs.STATS_REFRESH_COOLDOWN_MS }});
  h.assertEqual(h.getFetchCalls().length, 1, "first read must hit network");
  h.assertEqual(Boolean(r1.cooldownActive), false);

  // Immediate refresh within 30s is blocked and returns cached data
  const r2 = await cs.fetchCloudStats({{ forceRefresh: true, minIntervalMs: cs.STATS_REFRESH_COOLDOWN_MS }});
  h.assertEqual(h.getFetchCalls().length, 1, "refresh within 30s must not hit network");
  h.assertEqual(r2.fromCache, true);
  h.assertEqual(r2.cooldownActive, true);
  h.assertEqual(r2.retryAfterMs > 0 && r2.retryAfterMs <= 30000, true);
  h.assertEqual(r2.user.totalFlights, 1);

  // Simulated reload still honors persisted fetchedAt cooldown
  const csReloaded = await import({json.dumps(CLOUD_STATS_PATH.resolve().as_uri())} + "?cooldown=1");
  csReloaded.setCloudStatsEnabled(true);
  const r3 = await csReloaded.fetchCloudStats({{ forceRefresh: true, minIntervalMs: csReloaded.STATS_REFRESH_COOLDOWN_MS }});
  h.assertEqual(h.getFetchCalls().length, 1, "reload within 30s must stay blocked");
  h.assertEqual(r3.cooldownActive, true);

  // Future timestamp (clock skew) does not permanently lock refreshes
  const futureCache = JSON.parse(globalThis.localStorage.getItem("corvus_cloud_stats_cache_v1"));
  futureCache.fetchedAt = new Date(Date.now() + 600000).toISOString();
  globalThis.localStorage.setItem("corvus_cloud_stats_cache_v1", JSON.stringify(futureCache));
  h.assertEqual(csReloaded.getStatsRefreshCooldownRemainingMs(id.userId), 0, "future timestamp must not lock out");

  // Once 31s have elapsed, refresh hits the network again
  const staleCache = JSON.parse(globalThis.localStorage.getItem("corvus_cloud_stats_cache_v1"));
  staleCache.fetchedAt = new Date(Date.now() - 31000).toISOString();
  globalThis.localStorage.setItem("corvus_cloud_stats_cache_v1", JSON.stringify(staleCache));
  const r4 = await csReloaded.fetchCloudStats({{ forceRefresh: true, minIntervalMs: csReloaded.STATS_REFRESH_COOLDOWN_MS }});
  h.assertEqual(h.getFetchCalls().length, 2, "refresh after 30s must hit network");
  h.assertEqual(Boolean(r4.cooldownActive), false);
  h.assertEqual(r4.user.totalFlights, 2);

  print(JSON.stringify({{ ok: true, calls: h.getFetchCalls().length }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(res["calls"], 2)

    def test_end_to_end_client_worker_d1_roundtrip(self):
        script = f"""
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};
{JS_WORKER_HELPERS}

export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = makeEnv(db);

  h.setFetchHandler(async (url, init) => {{
    const reqInit = {{
      method: init.method || "GET",
      headers: {{ ...(init.headers || {{}}), Origin: "https://corvus.expert" }},
      body: init.body,
      cf: {{ country: "CA", region: "Ontario", city: "Toronto", continent: "NA", timezone: "America/Toronto" }}
    }};
    return await worker.fetch(new Request(url, reqInit), env, {{}});
  }});

  cs.setCloudStatsEnabled(true);
  const identity = cs.getOrCreateClientIdentity();
  await cs.submitFlightToCloud({{
    sessionId: crypto.randomUUID(),
    categoryId: "mixed",
    mode: "daily",
    challengeId: null,
    score: 640,
    maxScore: 700,
    correctCount: 7,
    totalQuestions: 7,
    durationMs: 19500,
    avgTimeSec: 2.79,
    maxStreak: 7,
    playedDateUtc: new Date().toISOString().slice(0, 10)
  }});

  const stats = await cs.fetchCloudStats({{ forceRefresh: true }});
  print(JSON.stringify({{ identity, stats }}));
}}
"""
        res = run_gjs_script(script)
        stats = res["stats"]
        self.assertTrue(stats["ok"])
        self.assertEqual(stats["user"]["userId"], res["identity"]["userId"])
        self.assertEqual(stats["user"]["username"], res["identity"]["username"])
        self.assertEqual(stats["user"]["totalFlights"], 1)
        self.assertEqual(stats["user"]["totalScore"], 640)
        self.assertEqual(
            stats["user"]["location"],
            {"country": "CA", "region": "Ontario", "city": "Toronto"},
        )
        self.assertEqual(stats["global"]["totalFlights"], 1)

    def test_static_html_css_js_privacy_and_repo_checks(self):
        html = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
        app_js = (REPO_ROOT / "js" / "app.js").read_text(encoding="utf-8")
        cloud_js = CLOUD_STATS_PATH.read_text(encoding="utf-8")
        worker_js = WORKER_PATH.read_text(encoding="utf-8")

        # Required UI elements in index.html
        for dom_id in ('id="btn-stats"', 'id="view-stats"', 'id="btn-stats-refresh"'):
            self.assertIn(dom_id, html, f"index.html missing {dom_id}")

        # Global stats section must appear after personal stats section inside #view-stats
        view_start = html.index('id="view-stats"')
        view_end = html.index("<!-- Rules Modal -->", view_start) if "<!-- Rules Modal -->" in html[view_start:] else len(html)
        view_slice = html[view_start:view_end]
        personal_pos = view_slice.find("PERSONAL STATISTICS")
        global_pos = view_slice.find("GLOBAL REFERENCE STATISTICS")
        self.assertGreater(personal_pos, -1, "Personal stats section missing in #view-stats")
        self.assertGreater(global_pos, personal_pos, "Global stats must appear at bottom of #view-stats")

        # bootCorvus must NOT call fetchCloudStats; finishFlight must call submitFlightToCloud
        boot_match = re.search(r"function\s+bootCorvus\s*\([^)]*\)\s*\{([\s\S]*?)^\s*\}", app_js, re.M)
        if boot_match:
            self.assertNotIn("fetchCloudStats", boot_match.group(1), "bootCorvus() must not fetch cloud stats on boot")
        self.assertIn("submitFlightToCloud", app_js)
        self.assertIn("fetchCloudStats", app_js)

        # XSS-safe DOM updates: no innerHTML interpolating cloud user/location fields
        unsafe_inner_html = re.findall(r"innerHTML\s*[+]?=\s*`[^`]*\$\{[^}]*(?:username|location|city|region|country|categoryId)[^}]*\}", app_js)
        self.assertEqual(unsafe_inner_html, [], f"Potential unsafe innerHTML interpolation: {unsafe_inner_html}")

        # Privacy & secret checks across frontend and worker
        forbidden_patterns = [
            "CF-Connecting-IP",
            "X-Forwarded-For",
            "True-Client-IP",
            "X-Real-IP",
            "postalCode",
            "CLOUDFLARE_API_TOKEN",
        ]
        for label, content in [
            ("cloudflare/worker.js", worker_js),
            ("js/cloud-stats.js", cloud_js),
            ("js/app.js", app_js),
            ("index.html", html),
        ]:
            for pat in forbidden_patterns:
                self.assertNotIn(pat.lower(), content.lower(), f"Forbidden reference '{pat}' found in {label}")

        # Existing repo checks must pass
        val_proc = subprocess.run(
            ["python3", "scripts/validate_bank.py"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(val_proc.returncode, 0, f"validate_bank.py failed:\n{val_proc.stdout}\n{val_proc.stderr}")

        app_proc = subprocess.run(
            ["python3", "scripts/bank_tool.py", "check-app"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(app_proc.returncode, 0, f"bank_tool.py check-app failed:\n{app_proc.stdout}\n{app_proc.stderr}")


if __name__ == "__main__":
    unittest.main()
