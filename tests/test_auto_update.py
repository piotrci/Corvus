import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS_PATH = REPO_ROOT / "tests" / "run_js_harness.mjs"
AUTO_UPDATE_PATH = REPO_ROOT / "js" / "auto-update.js"
STAMP_SCRIPT = REPO_ROOT / "scripts" / "stamp_version.py"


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


class TestStampVersion(unittest.TestCase):
    def test_stamp_site_rewrites_html_and_relative_js_imports_idempotently(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            site = Path(tmpdir) / "_site"
            (site / "js").mkdir(parents=True)
            (site / "css").mkdir(parents=True)
            (site / "assets").mkdir(parents=True)
            shutil.copy(REPO_ROOT / "index.html", site / "index.html")
            for jp in (REPO_ROOT / "js").glob("*.js"):
                shutil.copy(jp, site / "js" / jp.name)

            sha1 = "abcdef1234567890abcdef1234567890abcdef12"
            proc1 = subprocess.run(
                ["python3", str(STAMP_SCRIPT), str(site), "--sha", sha1, "--run-id", "42", "--run-number", "7"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc1.returncode, 0, proc1.stderr)

            html1 = (site / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="css/styles.css?v=abcdef1"', html1)
            self.assertIn('src="js/app.js?v=abcdef1"', html1)
            self.assertIn('href="assets/favicon.svg?v=abcdef1"', html1)
            # External CDN links remain untouched
            self.assertIn("https://cloud.umami.is/script.js", html1)

            app_js1 = (site / "js" / "app.js").read_text(encoding="utf-8")
            self.assertIn('from "./scoring.js?v=abcdef1"', app_js1)
            self.assertIn('from "./auto-update.js?v=abcdef1"', app_js1)
            self.assertIn("https://www.gstatic.com/firebasejs/11.6.1/firebase-app.js", app_js1)

            version1 = json.loads((site / "version.json").read_text(encoding="utf-8"))
            self.assertEqual(version1["sha"], sha1)
            self.assertEqual(version1["shortSha"], "abcdef1")
            self.assertEqual(version1["runId"], "42")
            self.assertEqual(version1["runNumber"], "7")

            # Re-running with a new SHA replaces ?v= cleanly (no double ?v=)
            sha2 = "1122334455667788990011223344556677889900"
            proc2 = subprocess.run(
                ["python3", str(STAMP_SCRIPT), str(site), "--sha", sha2],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc2.returncode, 0, proc2.stderr)
            html2 = (site / "index.html").read_text(encoding="utf-8")
            app_js2 = (site / "js" / "app.js").read_text(encoding="utf-8")
            self.assertIn('href="css/styles.css?v=1122334"', html2)
            self.assertIn('src="js/app.js?v=1122334"', html2)
            self.assertNotIn("?v=abcdef1", html2)
            self.assertNotIn("?v=abcdef1", app_js2)
            self.assertIn('from "./scoring.js?v=1122334"', app_js2)
            self.assertNotIn("?v=1122334?v=", app_js2)


class TestAutoUpdateJS(unittest.TestCase):
    def test_helpers_and_full_lifecycle(self):
        script = f"""
import * as au from {json.dumps(AUTO_UPDATE_PATH.resolve().as_uri())};

function makeMemoryStorage() {{
  const map = new Map();
  return {{
    getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem: (k, v) => map.set(k, String(v)),
    removeItem: (k) => map.delete(k)
  }};
}}

export default async function(h) {{
  // 1. Pure helper checks
  h.assertEqual(au.isNewVersionAvailable("abcdef1", "ABCDEF1"), false);
  h.assertEqual(au.isNewVersionAvailable("abcdef1", "1122334"), true);
  h.assertEqual(au.isNewVersionAvailable("local", "1122334"), false);
  h.assertEqual(
    au.buildCacheBustedUrl("https://corvus.expert/?challenge=daily-1#top", "1122334"),
    "https://corvus.expert/?challenge=daily-1&v=1122334#top"
  );
  h.assertEqual(au.shouldReloadImmediately({{ isInGameplay: true }}), false);
  h.assertEqual(au.shouldReloadImmediately({{ isSplashOpen: true }}), false);
  h.assertEqual(au.shouldReloadImmediately({{ isModalOpen: true }}), false);
  h.assertEqual(au.shouldReloadImmediately({{}}), true);

  // stripUpdateQueryParam removes only ?v=
  let replacedUrl = null;
  const mockHistWin = {{
    location: {{ href: "https://corvus.expert/?challenge=abc&v=1122334#end" }},
    history: {{ state: null, replaceState: (_s, _t, u) => {{ replacedUrl = u; }} }}
  }};
  h.assertEqual(au.stripUpdateQueryParam(mockHistWin), true);
  h.assertEqual(replacedUrl, "https://corvus.expert/?challenge=abc#end");

  // 2. Full updater lifecycle: safe auto-reload + loop guard + mid-flight deferral + manual override
  let clockMs = 100000;
  let safe = true;
  let remoteSha = "aaaaaaa111111111111111111111111111111111";
  let versionInfos = [];
  let banners = [];
  let replacedTo = [];
  const storage = makeMemoryStorage();
  const listeners = {{}};
  const doc = {{
    visibilityState: "visible",
    addEventListener: (ev, fn) => {{ listeners[ev] = fn; }},
    removeEventListener: (ev) => {{ delete listeners[ev]; }}
  }};
  const win = {{
    navigator: {{ onLine: true }},
    location: {{
      href: "https://corvus.expert/",
      replace: (u) => replacedTo.push(u)
    }},
    setInterval: () => 1,
    clearInterval: () => {{}}
  }};
  const fetchImpl = async (url, init) => {{
    h.assertEqual(init.cache, "no-store");
    h.assert(url.startsWith("version.json?t="));
    return {{
      ok: true,
      json: async () => ({{ sha: remoteSha, shortSha: remoteSha.slice(0, 7), builtAt: "2026-12-29T18:00:00Z" }})
    }};
  }};

  const updater = au.createAutoUpdater({{
    onVersionInfo: (info) => versionInfos.push(info),
    onUpdateAvailable: (info) => banners.push(info),
    isSafeToReload: () => safe,
    fetchImpl,
    storage,
    windowObj: win,
    documentObj: doc,
    nowFn: () => clockMs,
    minCheckGapMs: 30000
  }});

  // Boot initializes initial SHA
  const rBoot = await updater.checkVersion({{ force: true, trigger: "boot" }});
  h.assertEqual(rBoot.status, "initialized");
  h.assertEqual(versionInfos.length, 1);

  // Throttled right after boot
  const rThrottled = await updater.checkVersion({{ trigger: "visibility" }});
  h.assertEqual(rThrottled.status, "throttled");

  // New deploy appears while user is IN GAMEPLAY -> must NOT reload; shows banner
  clockMs += 60000;
  safe = false;
  remoteSha = "bbbbbbb222222222222222222222222222222222";
  const rInGame = await updater.checkVersion({{ trigger: "visibility" }});
  h.assertEqual(rInGame.status, "update-available");
  h.assertEqual(replacedTo.length, 0);
  h.assertEqual(banners.length, 1);
  h.assertEqual(updater.maybeApplyPendingOnSafeBoundary(), false);

  // User leaves gameplay -> safe boundary triggers ONE cache-busted reload
  safe = true;
  h.assertEqual(updater.maybeApplyPendingOnSafeBoundary(), true);
  h.assertEqual(replacedTo.length, 1);
  h.assertEqual(replacedTo[0], "https://corvus.expert/?v=bbbbbbb");

  // Simulate CDN lag: tab still has old JS & sessionStorage guard is set -> must NOT loop
  clockMs += 60000;
  const rLoop = await updater.checkVersion({{ trigger: "visibility" }});
  h.assertEqual(rLoop.status, "update-available");
  h.assertEqual(replacedTo.length, 1);

  // Manual click on REFRESH button still overrides guard
  h.assertEqual(updater.applyUpdate({{ manual: true }}), true);
  h.assertEqual(replacedTo.length, 2);

  // Fresh page actually loads the new SHA -> guard is cleared cleanly
  const freshUpdater = au.createAutoUpdater({{
    storage,
    windowObj: win,
    documentObj: doc,
    fetchImpl,
    nowFn: () => clockMs
  }});
  await freshUpdater.checkVersion({{ force: true, trigger: "boot" }});
  h.assertEqual(storage.getItem(au.RELOAD_GUARD_KEY), null);

  print(JSON.stringify({{ ok: true, replacedCount: replacedTo.length, banners: banners.length }}));
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])
        self.assertEqual(res["replacedCount"], 2)


if __name__ == "__main__":
    unittest.main()
