import json
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS_PATH = REPO_ROOT / "tests" / "run_js_harness.mjs"
SCORING_PATH = REPO_ROOT / "js" / "scoring.js"
MASCOT_PATH = REPO_ROOT / "js" / "mascot.js"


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


class TestHubPokeInteraction(unittest.TestCase):
    def test_40_unique_phrases_and_non_repeating_picker(self):
        script = f"""
import {{ HUB_POKE_PHRASES, pickHubPokePhrase }} from {json.dumps(SCORING_PATH.resolve().as_uri())};
import {{ renderCorvusSVG }} from {json.dumps(MASCOT_PATH.resolve().as_uri())};

export default async function(h) {{
  const unique = new Set(HUB_POKE_PHRASES);
  const maxLen = Math.max(...HUB_POKE_PHRASES.map(p => p.length));
  const picks = [];
  for (let i = 0; i < 8; i++) {{
    picks.push(pickHubPokePhrase(() => 0.1));
  }}
  const svg = renderCorvusSVG("poked", 102);
  const idleSvg = renderCorvusSVG("idle", 102);
  print(JSON.stringify({{
    count: HUB_POKE_PHRASES.length,
    uniqueCount: unique.size,
    allNonEmpty: HUB_POKE_PHRASES.every(p => typeof p === "string" && p.trim().length > 0),
    maxLen,
    phrases: HUB_POKE_PHRASES,
    picksUnique: new Set(picks).size,
    hasPokedClass: svg.includes("raven-state-poked"),
    hasEyeGroup: svg.includes("raven-eye-group"),
    hasPupils: svg.includes("raven-pupils"),
    hasRuffleMarks: svg.includes("raven-ruffle-marks"),
    hasIdlePupils: idleSvg.includes("raven-idle-pupils")
  }}));
}}
"""
        res = run_gjs_script(script)
        self.assertEqual(res["count"], 40)
        self.assertEqual(res["uniqueCount"], 40)
        self.assertTrue(res["allNonEmpty"])
        self.assertLessEqual(res["maxLen"], 100)
        self.assertEqual(res["picksUnique"], 8, "consecutive picks must avoid recent repeats")
        self.assertTrue(res["hasPokedClass"])
        self.assertTrue(res["hasEyeGroup"])
        self.assertTrue(res["hasPupils"])
        self.assertTrue(res["hasRuffleMarks"])
        self.assertTrue(res["hasIdlePupils"])

        joined = " ".join(res["phrases"]).lower()
        for keyword in [
            "physics",
            "animals",
            "tech",
            "pop culture",
            "history",
            "space",
            "aviation",
            "flat earth science",
            "globe model challenge",
            "world war 2",
            "perfect answer",
            "clean sheet",
            "ultimate flight",
            "daily streak",
            "starlight apex",
            "endless practice",
        ]:
            self.assertIn(keyword, joined, f"Missing expected phrase topic: {keyword}")


if __name__ == "__main__":
    unittest.main()
