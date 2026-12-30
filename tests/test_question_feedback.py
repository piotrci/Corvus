import json
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS_PATH = REPO_ROOT / "tests" / "run_js_harness.mjs"
SCHEMA_PATH = REPO_ROOT / "cloudflare" / "schema.sql"
MIGRATION_PATH = REPO_ROOT / "cloudflare" / "migrations" / "0003_question_feedback.sql"
WORKER_PATH = REPO_ROOT / "cloudflare" / "worker.js"
CLOUD_STATS_PATH = REPO_ROOT / "js" / "cloud-stats.js"


def run_gjs_script(script_body: str, timeout: int = 30) -> dict:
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
        return json.loads(lines[-1]) if lines else {}


class TestQuestionFeedbackSchemaAndUI(unittest.TestCase):
    def test_schema_and_migration_are_idempotent(self):
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        mig_sql = MIGRATION_PATH.read_text(encoding="utf-8")

        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(schema_sql)
            conn.executescript(schema_sql)  # idempotent re-run
            conn.executescript(mig_sql)     # migration safe on fresh schema
            conn.executescript(mig_sql)     # migration idempotent re-run

            tables = {
                row[0]
                for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            }
            self.assertIn("question_feedback", tables)

            cols = {row[1] for row in conn.execute("PRAGMA table_info(question_feedback)").fetchall()}
            for col in (
                "feedback_id",
                "user_id",
                "username",
                "session_id",
                "challenge_id",
                "puzzle_id",
                "category_id",
                "mode",
                "played_date_utc",
                "question_index",
                "question_source",
                "difficulty",
                "statements_text",
                "lie_letter",
                "answered",
                "was_correct",
                "selected_letter",
                "country",
                "region",
                "city",
                "reported_at",
            ):
                self.assertIn(col, cols)

            indexes = {
                row[0]
                for row in conn.execute("SELECT name FROM sqlite_master WHERE type='index'").fetchall()
            }
            self.assertIn("idx_question_feedback_dedup", indexes)
        finally:
            conn.close()

    def test_index_html_has_id_left_of_report_button(self):
        html = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
        id_pos = html.find('id="play-puzzle-id"')
        btn_pos = html.find('id="btn-report-question"')
        self.assertGreater(id_pos, -1)
        self.assertGreater(btn_pos, -1)
        self.assertLess(id_pos, btn_pos, "Question ID must appear to the left of Report Low Quality Question button")
        self.assertIn(">Report Low Quality Question</button>", html)


class TestQuestionFeedbackWorkerAndClient(unittest.TestCase):
    def test_end_to_end_feedback_validation_dedup_and_daily_cap(self):
        script = f"""
import worker from {json.dumps(WORKER_PATH.resolve().as_uri())};
import * as cs from {json.dumps(CLOUD_STATS_PATH.resolve().as_uri())};

export default async function(h) {{
  const db = h.createD1Database(":memory:", {json.dumps(str(SCHEMA_PATH))});
  const env = {{
    DB: db,
    ALLOWED_ORIGINS: "https://corvus.expert,https://www.corvus.expert",
    ALLOW_LOCAL_DEV: "false"
  }};

  // 1. Format statements cleanly into a single string
  const formatted = cs.formatStatementsForFeedback([
    {{ text: "Water boils at 100\\n°C at sea level." }},
    {{ text: "Light bends when passing through glass." }},
    {{ text: "Sound travels faster in a vacuum." }}
  ]);
  h.assertEqual(
    formatted,
    "A: Water boils at 100 °C at sea level.\\nB: Light bends when passing through glass.\\nC: Sound travels faster in a vacuum."
  );

  // 2. Intercept fetch to route client -> Worker directly
  const origFetch = globalThis.fetch;
  let fetchCalls = 0;
  globalThis.fetch = async (url, init) => {{
    fetchCalls++;
    const req = new Request(url, {{
      ...init,
      cf: {{ country: "CA", region: "Ontario", city: "Toronto", continent: "NA", timezone: "America/Toronto" }}
    }});
    return worker.fetch(req, env, {{}});
  }};

  try {{
    const origOrigin = "https://corvus.expert";
    const sendWithOrigin = async (payload, overrides = {{}}) => {{
      const req = new Request("https://corvus-stats.corvus-expert.workers.dev/api/feedback", {{
        method: "POST",
        headers: {{
          "Content-Type": "application/json",
          "Origin": overrides.origin !== undefined ? overrides.origin : origOrigin
        }},
        body: JSON.stringify(payload),
        cf: {{ country: "US", region: "California", city: "San Jose", continent: "NA", timezone: "America/Los_Angeles" }}
      }});
      const res = await worker.fetch(req, env, {{}});
      const json = await res.json();
      return {{ status: res.status, json }};
    }};

    const identity = cs.getOrCreateClientIdentity();
    const sessionId = crypto.randomUUID();
    const todayUtc = new Date().toISOString().slice(0, 10);

    // 3. Valid submission -> 201 and stored with coarse geo + exact fields
    const p1 = await cs.buildFeedbackPayload({{
      sessionId,
      challengeId: `utc-${{todayUtc}}-physics`,
      puzzleId: "phy-0042",
      categoryId: "physics",
      mode: "daily",
      playedDateUtc: todayUtc,
      questionIndex: 3,
      questionSource: "Starter",
      difficulty: "medium",
      statementsText: formatted,
      lieLetter: "C",
      answered: true,
      wasCorrect: false,
      selectedLetter: "B"
    }}, identity);

    const r1 = await sendWithOrigin(p1);
    h.assertEqual(r1.status, 201);
    h.assertEqual(r1.json.ok, true);

    const row = await db.prepare("SELECT * FROM question_feedback WHERE feedback_id = ?").bind(p1.feedbackId).first();
    h.assert(row !== null && row !== undefined);
    h.assertEqual(row.user_id, identity.userId);
    h.assertEqual(row.session_id, sessionId);
    h.assertEqual(row.puzzle_id, "phy-0042");
    h.assertEqual(row.challenge_id, `utc-${{todayUtc}}-physics`);
    h.assertEqual(row.category_id, "physics");
    h.assertEqual(row.question_index, 3);
    h.assertEqual(row.statements_text, formatted);
    h.assertEqual(row.lie_letter, "C");
    h.assertEqual(row.answered, 1);
    h.assertEqual(row.was_correct, 0);
    h.assertEqual(row.selected_letter, "B");
    h.assertEqual(row.country, "US");
    h.assertEqual(row.region, "California");
    h.assertEqual(row.city, "San Jose");

    // 4. Same feedbackId -> 200 idempotent duplicate
    const rIdemp = await sendWithOrigin(p1);
    h.assertEqual(rIdemp.status, 200);
    h.assertEqual(rIdemp.json.duplicate, true);

    // 5. Same (user, session, puzzle) with new feedbackId -> 409 duplicate
    const pDup = await cs.buildFeedbackPayload({{
      sessionId,
      puzzleId: "phy-0042",
      categoryId: "physics",
      mode: "daily",
      playedDateUtc: todayUtc,
      statementsText: formatted
    }}, identity);
    const rDup = await sendWithOrigin(pDup);
    h.assertEqual(rDup.status, 409);
    h.assertEqual(rDup.json.duplicate, true);

    // 6. Rejections: forbidden origin, unknown key, invalid PoW, empty statements
    const rOrigin = await sendWithOrigin(pDup, {{ origin: "https://evil.example" }});
    h.assertEqual(rOrigin.status, 403);

    const rKey = await sendWithOrigin({{ ...pDup, extra: "nope" }});
    h.assertEqual(rKey.status, 400);

    const rPow = await sendWithOrigin({{ ...pDup, proofHash: "ff".repeat(32) }});
    h.assertEqual(rPow.status, 400);

    const pEmpty = await cs.buildFeedbackPayload({{
      puzzleId: "phy-0043",
      categoryId: "physics",
      mode: "endless",
      playedDateUtc: todayUtc,
      statementsText: ""
    }}, identity);
    const rEmpty = await sendWithOrigin(pEmpty);
    h.assertEqual(rEmpty.status, 400);

    // 7. Client-side submitQuestionFeedback marks key as reported (blocks second click)
    const origRequest = globalThis.Request;
    globalThis.Request = class extends origRequest {{
      constructor(input, init = {{}}) {{
        const headers = {{ ...(init.headers || {{}}), Origin: "https://corvus.expert" }};
        super(input, {{ ...init, headers }});
      }}
    }};
    try {{
      const clientRes1 = await cs.submitQuestionFeedback({{
        sessionId: crypto.randomUUID(),
        puzzleId: "his-0010",
        categoryId: "history",
        mode: "endless",
        playedDateUtc: todayUtc,
        statementsText: "A: Fact 1.\\nB: Fact 2.\\nC: Lie 3.",
        lieLetter: "C",
        answered: false
      }});
      h.assertEqual(clientRes1.ok, true);
      h.assertEqual(cs.hasReportedQuestionInSession("his-0010"), true);

      const callsBefore = fetchCalls;
      const clientRes2 = await cs.submitQuestionFeedback({{
        sessionId: crypto.randomUUID(),
        puzzleId: "his-0010",
        categoryId: "history",
        mode: "endless",
        playedDateUtc: todayUtc,
        statementsText: "A: Fact 1.\\nB: Fact 2.\\nC: Lie 3."
      }});
      h.assertEqual(clientRes2.duplicate, true);
      h.assertEqual(fetchCalls, callsBefore, "Second click in same session must not hit network");
    }} finally {{
      globalThis.Request = origRequest;
    }}

    // 8. Daily cap of 30 feedback reports per user -> 429 on 31st
    const spamUser = {{ userId: crypto.randomUUID(), username: "Busy Raven #99" }};
    for (let i = 1; i <= 30; i++) {{
      const pSpam = await cs.buildFeedbackPayload({{
        puzzleId: `spa-${{String(i).padStart(4, "0")}}`,
        categoryId: "space",
        mode: "endless",
        playedDateUtc: todayUtc,
        statementsText: `A: T1 #${{i}}\\nB: T2 #${{i}}\\nC: L #${{i}}`
      }}, spamUser);
      const rSpam = await sendWithOrigin(pSpam);
      h.assertEqual(rSpam.status, 201);
    }}
    const pOver = await cs.buildFeedbackPayload({{
      puzzleId: "spa-0099",
      categoryId: "space",
      mode: "endless",
      playedDateUtc: todayUtc,
      statementsText: "A: T1\\nB: T2\\nC: L"
    }}, spamUser);
    const rOver = await sendWithOrigin(pOver);
    h.assertEqual(rOver.status, 429);

    const countRow = await db.prepare("SELECT COUNT(*) AS n FROM question_feedback").first();
    print(JSON.stringify({{ ok: true, totalRows: Number(countRow.n) }}));
  }} finally {{
    globalThis.fetch = origFetch;
  }}
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])
        self.assertEqual(res["totalRows"], 32)  # 1 (p1) + 1 (his-0010) + 30 (spamUser)


if __name__ == "__main__":
    unittest.main()
