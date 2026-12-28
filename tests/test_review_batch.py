import datetime
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
REVIEW_SCRIPT = SCRIPTS_DIR / "review_batch.py"
CURATE_SCRIPT = SCRIPTS_DIR / "curate_sets.py"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import review_batch  # noqa: E402

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
UTC_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def _make_puzzle(
    pid: str,
    truth0: str,
    truth1: str,
    lie: str,
    explanation: str = "Verified explanation for test puzzle.",
    status: str = "verified",
    difficulty: str = "medium",
    tags: list[str] | None = None,
    sources: list[str] | None = None,
) -> dict:
    return {
        "id": pid,
        "truths": [truth0, truth1],
        "lie": lie,
        "explanation": explanation,
        "tags": tags if tags is not None else ["general"],
        "difficulty": difficulty,
        "status": status,
        "sources": sources if sources is not None else ["https://en.wikipedia.org/wiki/Science"],
        "author": "test-fixture",
        "createdAt": "2026-12-26",
    }


def _make_audit_item(
    puzzle: dict,
    category_id: str,
    flagged_statements: list[dict],
    review_status: str = "pending",
    reviewed_at: str | None = None,
    notes: str = "",
) -> dict:
    return {
        "puzzleId": puzzle["id"],
        "categoryId": category_id,
        "puzzleStatus": puzzle["status"],
        "difficulty": puzzle["difficulty"],
        "tags": list(puzzle["tags"]),
        "author": puzzle["author"],
        "createdAt": puzzle["createdAt"],
        "truths": list(puzzle["truths"]),
        "lie": puzzle["lie"],
        "explanation": puzzle["explanation"],
        "sources": list(puzzle["sources"]),
        "flaggedStatements": flagged_statements,
        "review": {
            "status": review_status,
            "reviewedAt": reviewed_at,
            "notes": notes,
        },
    }


class TempCorvusFixture:
    """Isolated temporary repository layout for non-destructive CLI and module tests."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "data" / "categories").mkdir(parents=True)
        (self.root / "data" / "challenges" / "examples").mkdir(parents=True)
        (self.root / "data" / "review").mkdir(parents=True)

        self.phy_puzzles = [
            _make_puzzle(
                "phy-0001",
                "Light travels faster in a vacuum than in water.",
                "Absolute zero is zero kelvin on the thermodynamic scale.",
                "The device emits only visible photons when heated to room temperature.",
                status="verified",
                tags=["optics"],
            ),
            _make_puzzle(
                "phy-0002",
                "The building houses a large particle detector underground.",
                "Sound waves require a material medium to propagate.",
                "Electrons carry a positive electric charge.",
                status="draft",
                tags=["particles"],
            ),
        ]
        self.his_puzzles = [
            _make_puzzle(
                "his-0028",
                "The library was part of a major ancient scholarly center.",
                "Paper was first invented during the Han Dynasty in China.",
                "The building ceased to be used before the first century BCE.",
                status="verified",
                tags=["ancient"],
                sources=["https://en.wikipedia.org/wiki/Library_of_Alexandria"],
            ),
            _make_puzzle(
                "his-0029",
                "The Rosetta Stone bears three scripts of the same decree.",
                "Ancient Mesopotamia developed cuneiform writing on clay tablets.",
                "The Magna Carta was signed in Paris in 1515.",
                status="retired",
                tags=["medieval"],
            ),
            _make_puzzle(
                "his-0030",
                "The Treaty of Westphalia helped end the Thirty Years' War in 1648.",
                "Johannes Gutenberg introduced movable metal type printing in Europe.",
                "Cleopatra lived after the invention of the steam locomotive.",
                status="verified",
                tags=["early-modern"],
            ),
        ]
        self.ani_puzzles = [
            _make_puzzle(
                "ani-0001",
                "Octopuses have three hearts and blue copper-based blood.",
                "Peregrine falcons can exceed 300 kilometers per hour in a dive.",
                "Bats are completely blind and navigate solely by smell.",
                status="verified",
                tags=["wildlife"],
            ),
        ]

        self.write_json(
            "data/categories/physics.json",
            {"schemaVersion": 1, "categoryId": "physics", "puzzles": self.phy_puzzles},
        )
        self.write_json(
            "data/categories/history.json",
            {"schemaVersion": 1, "categoryId": "history", "puzzles": self.his_puzzles},
        )
        self.write_json(
            "data/categories/animals.json",
            {"schemaVersion": 1, "categoryId": "animals", "puzzles": self.ani_puzzles},
        )

        self.manifest = {
            "schemaVersion": 1,
            "categories": [
                {
                    "id": "physics",
                    "prefix": "phy",
                    "name": "Physics",
                    "icon": "⚛️",
                    "description": "Physics test bank.",
                    "file": "data/categories/physics.json",
                    "enabled": True,
                    "counts": {"total": 2, "verified": 1, "draft": 1, "retired": 0},
                },
                {
                    "id": "history",
                    "prefix": "his",
                    "name": "History",
                    "icon": "🏛️",
                    "description": "History test bank.",
                    "file": "data/categories/history.json",
                    "enabled": True,
                    "counts": {"total": 3, "verified": 2, "draft": 0, "retired": 1},
                },
                {
                    "id": "animals",
                    "prefix": "ani",
                    "name": "Animals",
                    "icon": "🦉",
                    "description": "Animals test bank.",
                    "file": "data/categories/animals.json",
                    "enabled": True,
                    "counts": {"total": 1, "verified": 1, "draft": 0, "retired": 0},
                },
            ],
        }
        self.write_json("data/categories.json", self.manifest)
        self.write_json("data/challenges/index.json", {"schemaVersion": 1, "challenges": []})

        self.audit_doc = {
            "schemaVersion": 1,
            "reviewType": "context-audit",
            "title": "Standalone Context & Readability Audit",
            "createdAt": "2026-12-20",
            "updatedAt": "2026-12-20",
            "auditSummary": {
                "totalActiveAudited": 5,
                "autoFixedCount": 0,
                "flaggedCount": 3,
            },
            "categories": {
                "physics": [
                    _make_audit_item(
                        self.phy_puzzles[0],
                        "physics",
                        [
                            {
                                "field": "lie",
                                "issueType": "unnamed_subject",
                                "reason": "Uses 'The device' without identifying what device.",
                            }
                        ],
                    ),
                    _make_audit_item(
                        self.phy_puzzles[1],
                        "physics",
                        [
                            {
                                "field": "truths[0]",
                                "issueType": "unnamed_subject",
                                "reason": "Uses 'The building' without naming the facility.",
                            }
                        ],
                    ),
                ],
                "history": [
                    _make_audit_item(
                        self.his_puzzles[0],
                        "history",
                        [
                            {
                                "field": "truths[0]",
                                "issueType": "unnamed_subject",
                                "reason": "Starts with 'The library' without identifying which library.",
                            },
                            {
                                "field": "lie",
                                "issueType": "dangling_reference",
                                "reason": "Uses 'The building' relying on implied context.",
                            },
                        ],
                    ),
                ],
                "animals": [],
            },
        }
        self.audit_path = self.write_json("data/review/context-audit-review.json", self.audit_doc)

    def write_json(self, rel_path: str, payload: dict) -> Path:
        target = self.root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return target

    def read_json(self, rel_path: str) -> dict:
        return json.loads((self.root / rel_path).read_text(encoding="utf-8"))

    def cleanup(self) -> None:
        self._tmp.cleanup()


def run_cli(script: Path, args: list[str], stdin_text: str = "") -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=str(REPO_ROOT),
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=30,
    )


class TestReviewBatchContextAudit(unittest.TestCase):
    def setUp(self):
        self.fx = TempCorvusFixture()
        self.addCleanup(self.fx.cleanup)

    def test_load_via_audit_flag_and_color_never_highlighting(self):
        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="q\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIsNone(ANSI_RE.search(proc.stdout), "Unexpected ANSI escapes with --color never")

        # First queued item is phy-0001 where only 'lie' is flagged
        normalized_out = " ".join(proc.stdout.split())
        self.assertIn("phy-0001", proc.stdout)
        self.assertIn("[FLAGGED]", proc.stdout)
        self.assertIn("unnamed_subject", proc.stdout)
        self.assertIn("Uses 'The device' without identifying what device.", normalized_out)
        # Ensure [FLAGGED] marks the LIE line and not TRUTH 1 / TRUTH 2 for phy-0001
        flagged_lines = [ln for ln in proc.stdout.splitlines() if "[FLAGGED]" in ln]
        self.assertTrue(any("LIE:" in ln for ln in flagged_lines), msg=proc.stdout)
        self.assertFalse(any("TRUTH 1:" in ln or "TRUTH 2:" in ln for ln in flagged_lines), msg=proc.stdout)

    def test_load_explicit_external_fixture_and_color_always_multi_flag(self):
        ext_path = self.fx.root / "external-audit.json"
        ext_doc = {
            "schemaVersion": 1,
            "reviewType": "context-audit",
            "title": "External Fixture",
            "createdAt": "2026-12-20",
            "updatedAt": "2026-12-20",
            "auditSummary": {"totalActiveAudited": 1, "autoFixedCount": 0, "flaggedCount": 1},
            "categories": {
                "physics": [],
                "history": [self.fx.audit_doc["categories"]["history"][0]],
                "animals": [],
            },
        }
        ext_path.write_text(json.dumps(ext_doc, indent=2) + "\n", encoding="utf-8")

        proc = run_cli(
            REVIEW_SCRIPT,
            [str(ext_path), "--root", str(self.fx.root), "--color", "always"],
            stdin_text="q\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIsNotNone(ANSI_RE.search(proc.stdout), "Expected ANSI color codes with --color always")
        self.assertIn("[FLAGGED]", proc.stdout)
        self.assertIn("his-0028", proc.stdout)
        self.assertIn("unnamed_subject", proc.stdout)
        self.assertIn("dangling_reference", proc.stdout)
        self.assertIn("Starts with 'The library'", proc.stdout)
        self.assertIn("Uses 'The building'", proc.stdout)

        clean_out = ANSI_RE.sub("", proc.stdout)
        flagged_lines = [ln for ln in clean_out.splitlines() if "[FLAGGED]" in ln]
        self.assertTrue(any("TRUTH 1:" in ln for ln in flagged_lines), msg=clean_out)
        self.assertTrue(any("LIE:" in ln for ln in flagged_lines), msg=clean_out)
        self.assertFalse(any("TRUTH 2:" in ln for ln in flagged_lines), msg=clean_out)

    def test_approve_action_keeps_puzzle_active_and_updates_review(self):
        before_phy = self.fx.read_json("data/categories/physics.json")
        before_manifest = self.fx.read_json("data/categories.json")
        today_utc = datetime.datetime.now(datetime.timezone.utc).date().isoformat()

        # Approve phy-0001 (verified) and phy-0002 (draft), then quit before his-0028
        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="a\napprove\nq\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)

        after_phy = self.fx.read_json("data/categories/physics.json")
        after_manifest = self.fx.read_json("data/categories.json")
        self.assertEqual(after_phy, before_phy)
        self.assertEqual(after_manifest, before_manifest)

        audit = self.fx.read_json("data/review/context-audit-review.json")
        self.assertEqual(audit["updatedAt"], today_utc)
        for idx, expected_pstatus in ((0, "verified"), (1, "draft")):
            item = audit["categories"]["physics"][idx]
            self.assertEqual(item["puzzleStatus"], expected_pstatus)
            self.assertEqual(item["review"]["status"], "approved")
            self.assertRegex(item["review"]["reviewedAt"] or "", UTC_ISO_RE)

        # Unreviewed history item remains pending
        his_item = audit["categories"]["history"][0]
        self.assertEqual(his_item["review"]["status"], "pending")
        self.assertIsNone(his_item["review"]["reviewedAt"])

    def test_retire_action_updates_category_syncs_counts_and_warns_only_active_challenges(self):
        # Add an active challenge referencing his-0028, plus an example referencing phy-0001
        self.fx.write_json(
            "data/challenges/daily-his-test.json",
            {
                "schemaVersion": 1,
                "id": "daily-his-test",
                "type": "daily",
                "date": "2026-12-28",
                "categoryId": "history",
                "title": "Test Daily History",
                "shuffleSeed": "daily-his-test",
                "puzzleIds": ["his-0028", "his-0030"],
                "createdBy": "test",
            },
        )
        self.fx.write_json(
            "data/challenges/index.json",
            {
                "schemaVersion": 1,
                "challenges": [
                    {
                        "id": "daily-his-test",
                        "type": "daily",
                        "date": "2026-12-28",
                        "categoryId": "history",
                        "file": "data/challenges/daily-his-test.json",
                    }
                ],
            },
        )
        self.fx.write_json(
            "data/challenges/examples/sample.json",
            {
                "schemaVersion": 1,
                "id": "example-phy",
                "type": "daily",
                "date": "2026-12-27",
                "categoryId": "physics",
                "title": "Example",
                "puzzleIds": ["phy-0001"],
            },
        )

        # Retire phy-0001 (only in examples/ -> no WARN), skip phy-0002, retire his-0028 (in active challenge -> WARN)
        before_phy0 = dict(self.fx.phy_puzzles[0])
        before_his0 = dict(self.fx.his_puzzles[0])
        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="r\ns\nretire\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)

        combined_output = proc.stdout + "\n" + proc.stderr
        warn_lines = [ln for ln in combined_output.splitlines() if "WARN:" in ln]
        self.assertTrue(
            any("his-0028" in ln or "daily-his-test" in ln for ln in warn_lines),
            msg=f"Expected WARN for active challenge referencing his-0028.\nOUT:\n{proc.stdout}\nERR:\n{proc.stderr}",
        )
        self.assertFalse(
            any("phy-0001" in ln or "examples" in ln or "index.json" in ln for ln in warn_lines),
            msg=f"Did not expect WARN for examples/ or index.json.\nOUT:\n{proc.stdout}\nERR:\n{proc.stderr}",
        )

        # Verify category JSONs updated with immutable IDs & other fields preserved
        phy_doc = self.fx.read_json("data/categories/physics.json")
        self.assertEqual(phy_doc["puzzles"][0]["id"], "phy-0001")
        self.assertEqual(phy_doc["puzzles"][0]["status"], "retired")
        for k, v in before_phy0.items():
            if k != "status":
                self.assertEqual(phy_doc["puzzles"][0][k], v)
        self.assertEqual(phy_doc["puzzles"][1]["status"], "draft")  # skipped item untouched

        his_doc = self.fx.read_json("data/categories/history.json")
        self.assertEqual(his_doc["puzzles"][0]["id"], "his-0028")
        self.assertEqual(his_doc["puzzles"][0]["status"], "retired")
        for k, v in before_his0.items():
            if k != "status":
                self.assertEqual(his_doc["puzzles"][0][k], v)
        self.assertEqual(his_doc["puzzles"][2]["status"], "verified")

        # Verify categories.json counts synced
        manifest = self.fx.read_json("data/categories.json")
        counts_by_cat = {c["id"]: c["counts"] for c in manifest["categories"]}
        self.assertEqual(counts_by_cat["physics"], {"total": 2, "verified": 0, "draft": 1, "retired": 1})
        self.assertEqual(counts_by_cat["history"], {"total": 3, "verified": 1, "draft": 0, "retired": 2})

        # Verify review JSON status and puzzleStatus updated
        today_utc = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        audit = self.fx.read_json("data/review/context-audit-review.json")
        self.assertEqual(audit["updatedAt"], today_utc)
        p0 = audit["categories"]["physics"][0]
        self.assertEqual(p0["puzzleStatus"], "retired")
        self.assertEqual(p0["review"]["status"], "retired")
        self.assertRegex(p0["review"]["reviewedAt"] or "", UTC_ISO_RE)
        h0 = audit["categories"]["history"][0]
        self.assertEqual(h0["puzzleStatus"], "retired")
        self.assertEqual(h0["review"]["status"], "retired")
        self.assertRegex(h0["review"]["reviewedAt"] or "", UTC_ISO_RE)

    def test_retire_missing_puzzle_fails_gracefully_without_corruption(self):
        audit = self.fx.read_json("data/review/context-audit-review.json")
        ghost_puzzle = _make_puzzle("his-9999", "Ghost truth one.", "Ghost truth two.", "Ghost lie here.")
        audit["categories"]["history"] = [
            _make_audit_item(
                ghost_puzzle,
                "history",
                [{"field": "lie", "issueType": "other", "reason": "Missing puzzle test."}],
            )
        ]
        audit["categories"]["physics"] = []
        self.fx.write_json("data/review/context-audit-review.json", audit)

        before_his = self.fx.read_json("data/categories/history.json")
        before_manifest = self.fx.read_json("data/categories.json")
        before_audit = self.fx.read_json("data/review/context-audit-review.json")

        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="r\ns\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        combined = (proc.stdout + "\n" + proc.stderr).lower()
        self.assertTrue("error" in combined or "not found" in combined or "missing" in combined, msg=combined)
        self.assertEqual(self.fx.read_json("data/categories/history.json"), before_his)
        self.assertEqual(self.fx.read_json("data/categories.json"), before_manifest)
        self.assertEqual(self.fx.read_json("data/review/context-audit-review.json"), before_audit)

    def test_retire_puzzle_idempotent_on_already_retired_puzzle(self):
        # his-0029 is already retired in history.json; retiring again is idempotent and preserves counts
        ok = review_batch.retire_puzzle(self.fx.root, "history", "his-0029")
        self.assertTrue(ok)
        his_doc = self.fx.read_json("data/categories/history.json")
        self.assertEqual(his_doc["puzzles"][1]["id"], "his-0029")
        self.assertEqual(his_doc["puzzles"][1]["status"], "retired")
        manifest = self.fx.read_json("data/categories.json")
        his_counts = next(c["counts"] for c in manifest["categories"] if c["id"] == "history")
        self.assertEqual(his_counts, {"total": 3, "verified": 2, "draft": 0, "retired": 1})

    def test_research_action_leaves_category_untouched_and_persists(self):
        before_phy = self.fx.read_json("data/categories/physics.json")
        before_manifest = self.fx.read_json("data/categories.json")
        today_utc = datetime.datetime.now(datetime.timezone.utc).date().isoformat()

        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="f\nresearch\nq\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(self.fx.read_json("data/categories/physics.json"), before_phy)
        self.assertEqual(self.fx.read_json("data/categories.json"), before_manifest)

        audit = self.fx.read_json("data/review/context-audit-review.json")
        self.assertEqual(audit["updatedAt"], today_utc)
        for idx in (0, 1):
            item = audit["categories"]["physics"][idx]
            self.assertEqual(item["review"]["status"], "research")
            self.assertRegex(item["review"]["reviewedAt"] or "", UTC_ISO_RE)

    def test_note_skip_quit_and_eof_behavior(self):
        # Test note + approve on item 1, skip on item 2, EOF on item 3
        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="n\nCheck Wikipedia wording\na\ns\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)

        audit = self.fx.read_json("data/review/context-audit-review.json")
        p0 = audit["categories"]["physics"][0]
        p1 = audit["categories"]["physics"][1]
        h0 = audit["categories"]["history"][0]
        self.assertEqual(p0["review"]["notes"], "Check Wikipedia wording")
        self.assertEqual(p0["review"]["status"], "approved")
        self.assertEqual(p1["review"]["status"], "pending")
        self.assertEqual(h0["review"]["status"], "pending")

        # Test clearing note with blank input while keeping item pending via quit
        proc2 = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--include-reviewed", "--color", "never"],
            stdin_text="n\n\nq\n",
        )
        self.assertEqual(proc2.returncode, 0, msg=proc2.stderr)
        audit2 = self.fx.read_json("data/review/context-audit-review.json")
        self.assertEqual(audit2["categories"]["physics"][0]["review"]["notes"], "")

    def test_category_filter_and_cli_error_exit_codes(self):
        # --category history reviews only his-0028
        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--category", "history", "--color", "never"],
            stdin_text="a\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("his-0028", proc.stdout)
        self.assertNotIn("phy-0001", proc.stdout)
        audit = self.fx.read_json("data/review/context-audit-review.json")
        self.assertEqual(audit["categories"]["history"][0]["review"]["status"], "approved")
        self.assertEqual(audit["categories"]["physics"][0]["review"]["status"], "pending")

        # Valid empty category exits 0
        proc_empty = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--category", "animals", "--color", "never"],
            stdin_text="",
        )
        self.assertEqual(proc_empty.returncode, 0, msg=proc_empty.stderr)

        # Invalid category exits 1
        proc_bad_cat = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--category", "unknown-cat"],
            stdin_text="",
        )
        self.assertEqual(proc_bad_cat.returncode, 1)
        self.assertTrue(proc_bad_cat.stderr.strip())

        # Mutual exclusion: --audit + positional batch exits 2
        proc_mutex = run_cli(
            REVIEW_SCRIPT,
            [str(self.fx.audit_path), "--audit", "--root", str(self.fx.root)],
            stdin_text="",
        )
        self.assertEqual(proc_mutex.returncode, 2)
        self.assertTrue(proc_mutex.stderr.strip())

    def test_include_reviewed_revisits_approved_and_research_but_always_skips_retired(self):
        # Prepare 5 items covering:
        # 1. pending (live verified)
        # 2. approved (live verified)
        # 3. research (live draft)
        # 4. review.status == retired (live retired)
        # 5. review.status == pending BUT live category status == retired (his-0029)
        audit = self.fx.read_json("data/review/context-audit-review.json")
        audit["categories"]["physics"] = [
            _make_audit_item(
                self.fx.phy_puzzles[0],
                "physics",
                [{"field": "lie", "issueType": "unnamed_subject", "reason": "Pending item"}],
                review_status="pending",
            ),
            _make_audit_item(
                self.fx.phy_puzzles[1],
                "physics",
                [{"field": "truths[0]", "issueType": "unnamed_subject", "reason": "Research item"}],
                review_status="research",
                reviewed_at="2026-12-20T00:00:00Z",
            ),
        ]
        audit["categories"]["history"] = [
            _make_audit_item(
                self.fx.his_puzzles[2],  # his-0030 verified
                "history",
                [{"field": "lie", "issueType": "missing_context", "reason": "Approved item"}],
                review_status="approved",
                reviewed_at="2026-12-20T00:00:00Z",
            ),
            _make_audit_item(
                self.fx.his_puzzles[0],  # his-0028 -> mark review retired & live retired below
                "history",
                [{"field": "truths[0]", "issueType": "unnamed_subject", "reason": "Already review-retired"}],
                review_status="retired",
                reviewed_at="2026-12-20T00:00:00Z",
            ),
            _make_audit_item(
                self.fx.his_puzzles[1],  # his-0029 -> already live retired in history.json!
                "history",
                [{"field": "lie", "issueType": "other", "reason": "Stale pending on live-retired puzzle"}],
                review_status="pending",
            ),
        ]
        self.fx.write_json("data/review/context-audit-review.json", audit)

        his_doc = self.fx.read_json("data/categories/history.json")
        his_doc["puzzles"][0]["status"] = "retired"  # his-0028 live retired
        self.fx.write_json("data/categories/history.json", his_doc)

        # Without --include-reviewed: only phy-0001 (pending & live active) should appear
        proc_default = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="q\n",
        )
        self.assertEqual(proc_default.returncode, 0, msg=proc_default.stderr)
        self.assertIn("phy-0001", proc_default.stdout)
        self.assertNotIn("phy-0002", proc_default.stdout)
        self.assertNotIn("his-0030", proc_default.stdout)
        self.assertNotIn("his-0028", proc_default.stdout)
        self.assertNotIn("his-0029", proc_default.stdout)

        # With --include-reviewed: phy-0001 (pending), phy-0002 (research), his-0030 (approved) appear;
        # his-0028 (review.status=retired) and his-0029 (live status=retired) MUST be skipped.
        proc_inc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--include-reviewed", "--color", "never"],
            stdin_text="s\ns\ns\n",
        )
        self.assertEqual(proc_inc.returncode, 0, msg=proc_inc.stderr)
        self.assertIn("phy-0001", proc_inc.stdout)
        self.assertIn("phy-0002", proc_inc.stdout)
        self.assertIn("his-0030", proc_inc.stdout)
        self.assertNotIn("his-0028", proc_inc.stdout)
        self.assertNotIn("his-0029", proc_inc.stdout)

    def _add_legacy_batch(self) -> Path:
        legacy_batch = {
            "schemaVersion": 1,
            "batchId": "physics-legacy-2026-12-26",
            "categoryId": "physics",
            "createdAt": "2026-12-26",
            "stagingFile": "data/staging/physics_candidates.json",
            "candidates": [
                {
                    "reviewId": "rev-0001",
                    "truths": [
                        "Laminar flow occurs in smooth parallel fluid layers.",
                        "Stationary electric charges generate electrostatic fields.",
                    ],
                    "lie": "Microwave ovens heat food using a single water resonance frequency.",
                    "explanation": "Microwave ovens use dielectric heating across polar molecules.",
                    "tags": ["physics"],
                    "difficulty": "medium",
                    "sources": ["https://en.wikipedia.org/wiki/Laminar_flow"],
                    "author": "bigbench-misconceptions",
                    "createdAt": "2026-12-26",
                    "review": {
                        "decision": "pending",
                        "notes": "",
                        "pairingScore": 98.0,
                        "needsPolish": False,
                        "checks": {
                            "antiSpoilerPassed": True,
                            "maxPairJaccard": 0.0,
                            "lengthGap": 4.0,
                            "hardIssues": [],
                            "warnings": [],
                        },
                    },
                },
                {
                    "reviewId": "rev-0002",
                    "truths": [
                        "Photons have zero rest mass in a vacuum.",
                        "Superconductors exhibit zero electrical resistance below critical temperature.",
                    ],
                    "lie": "Sound travels faster in air than in solid steel.",
                    "explanation": "Sound travels much faster in solids like steel than in air.",
                    "tags": ["physics"],
                    "difficulty": "easy",
                    "sources": ["https://en.wikipedia.org/wiki/Speed_of_sound"],
                    "author": "test",
                    "createdAt": "2026-12-26",
                    "review": {
                        "decision": "approved",
                        "notes": "",
                        "pairingScore": 95.0,
                        "needsPolish": False,
                        "checks": {
                            "antiSpoilerPassed": True,
                            "maxPairJaccard": 0.0,
                            "lengthGap": 2.0,
                            "hardIssues": [],
                            "warnings": [],
                        },
                        "mergedPuzzleId": "phy-0001",
                    },
                },
            ],
        }
        return self.fx.write_json("data/review/physics/physics-legacy-2026-12-26.json", legacy_batch)

    def test_discover_format_list_legacy_workflow_and_curate_status(self):
        legacy_path = self._add_legacy_batch()

        # 1. discover_review_files + format_entry_line on both context-audit and legacy batches
        entries = review_batch.discover_review_files(self.fx.root, include_reviewed=False)
        by_rel = {e["relPath"]: e for e in entries}
        self.assertIn("context-audit-review.json", by_rel)
        self.assertIn("physics/physics-legacy-2026-12-26.json", by_rel)

        audit_entry = by_rel["context-audit-review.json"]
        self.assertEqual(audit_entry.get("reviewType"), "context-audit")
        self.assertEqual(audit_entry["counts"]["pending"], 3)
        self.assertEqual(audit_entry["needsReview"], 3)

        legacy_entry = by_rel["physics/physics-legacy-2026-12-26.json"]
        self.assertEqual(legacy_entry["categoryId"], "physics")
        self.assertEqual(legacy_entry["counts"]["pending"], 1)
        self.assertEqual(legacy_entry["counts"]["merged"], 1)

        for idx, entry in enumerate(entries, 1):
            line = review_batch.format_entry_line(entry, idx, include_reviewed=False)
            self.assertIn(entry["relPath"], line)
            line_inc = review_batch.format_entry_line(entry, idx, include_reviewed=True)
            self.assertIn(entry["relPath"], line_inc)

        # 2. --list CLI selects context-audit file cleanly without KeyError
        audit_idx = next(i for i, e in enumerate(entries, 1) if e["relPath"] == "context-audit-review.json")
        proc_list = run_cli(
            REVIEW_SCRIPT,
            ["--list", "--root", str(self.fx.root), "--color", "never"],
            stdin_text=f"{audit_idx}\nq\nq\n",
        )
        self.assertEqual(proc_list.returncode, 0, msg=proc_list.stderr)
        self.assertIn("context-audit-review.json", proc_list.stdout)
        self.assertIn("physics-legacy-2026-12-26.json", proc_list.stdout)
        self.assertIn("phy-0001", proc_list.stdout)

        # 3. Legacy candidates batch workflow preserved (approve + note + .md output)
        proc_leg = run_cli(
            REVIEW_SCRIPT,
            [str(legacy_path)],
            stdin_text="n\nLooks crisp\na\n",
        )
        self.assertEqual(proc_leg.returncode, 0, msg=proc_leg.stderr)
        updated_leg = json.loads(legacy_path.read_text(encoding="utf-8"))
        self.assertEqual(updated_leg["candidates"][0]["review"]["decision"], "approved")
        self.assertEqual(updated_leg["candidates"][0]["review"]["notes"], "Looks crisp")
        self.assertTrue(legacy_path.with_suffix(".md").is_file())
        self.assertIn("APPROVED", legacy_path.with_suffix(".md").read_text(encoding="utf-8"))

        # 4. curate_sets.py status summarizes context-audit file cleanly (not CAT=? with zeros)
        proc_status = run_cli(
            CURATE_SCRIPT,
            ["--root", str(self.fx.root), "status"],
        )
        self.assertEqual(proc_status.returncode, 0, msg=proc_status.stderr)
        self.assertIn("context-audit-review.json", proc_status.stdout)
        self.assertIn("physics-legacy-2026-12-26.json", proc_status.stdout)
        audit_status_line = next(
            (ln for ln in proc_status.stdout.splitlines() if "context-audit-review.json" in ln),
            "",
        )
        self.assertNotIn("?", audit_status_line, msg=proc_status.stdout)

    def test_null_review_field_in_audit_item_does_not_crash(self):
        audit = self.fx.read_json("data/review/context-audit-review.json")
        audit["categories"]["physics"][0]["review"] = None
        audit["categories"]["physics"] = [audit["categories"]["physics"][0]]
        audit["categories"]["history"] = []
        self.fx.write_json("data/review/context-audit-review.json", audit)

        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--color", "never"],
            stdin_text="a\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        updated = self.fx.read_json("data/review/context-audit-review.json")
        self.assertEqual(updated["categories"]["physics"][0]["review"]["status"], "approved")

    def test_retire_ignores_malformed_non_list_challenge_puzzle_ids(self):
        self.fx.write_json(
            "data/challenges/malformed-challenge.json",
            {"schemaVersion": 1, "id": "malformed", "puzzleIds": 123},
        )
        proc = run_cli(
            REVIEW_SCRIPT,
            ["--audit", "--root", str(self.fx.root), "--category", "physics", "--color", "never"],
            stdin_text="r\nq\n",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        phy_doc = self.fx.read_json("data/categories/physics.json")
        self.assertEqual(phy_doc["puzzles"][0]["status"], "retired")


if __name__ == "__main__":
    unittest.main()
