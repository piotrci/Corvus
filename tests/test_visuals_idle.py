import json
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HARNESS_PATH = REPO_ROOT / "tests" / "run_js_harness.mjs"
VISUALS_PATH = REPO_ROOT / "js" / "visuals.js"
CSS_PATH = REPO_ROOT / "css" / "styles.css"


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


class TestIdleVisualsOptimization(unittest.TestCase):
    def test_css_pauses_animations_and_removes_topbar_backdrop_filter(self):
        css = CSS_PATH.read_text(encoding="utf-8")
        self.assertIn("body.corvus-paused *", css)
        self.assertIn("animation-play-state: paused !important;", css)
        # Ensure .topbar block itself does not run a continuous GPU blur shader
        topbar_idx = css.index(".topbar {")
        topbar_block = css[topbar_idx:css.index("}", topbar_idx) + 1]
        self.assertNotIn("backdrop-filter", topbar_block)

    def test_visuals_idle_throttle_pause_and_particle_lifecycle(self):
        script = f"""
let starClears = 0;
let partClears = 0;
let nextId = 1;
const rafQueue = new Map();
const timeoutQueue = new Map();
let nowMs = 1000;

function makeCtx(onClear) {{
  return {{
    fillStyle: "",
    globalAlpha: 1,
    clearRect: () => onClear(),
    fillRect: () => {{}},
    save: () => {{}},
    restore: () => {{}},
    translate: () => {{}},
    rotate: () => {{}}
  }};
}}

const starCanvas = {{ width: 0, height: 0, getContext: () => makeCtx(() => starClears++) }};
const partCanvas = {{ width: 0, height: 0, getContext: () => makeCtx(() => partClears++) }};

globalThis.document = {{
  getElementById: (id) => (id === "starfield" ? starCanvas : id === "particles-canvas" ? partCanvas : null)
}};
globalThis.innerWidth = 1280;
globalThis.innerHeight = 800;
globalThis.matchMedia = () => ({{ matches: false }});
globalThis.performance = {{ now: () => nowMs }};
globalThis.requestAnimationFrame = (cb) => {{
  const id = nextId++;
  rafQueue.set(id, cb);
  return id;
}};
globalThis.cancelAnimationFrame = (id) => {{
  rafQueue.delete(id);
}};
globalThis.setTimeout = (cb, ms) => {{
  const id = nextId++;
  timeoutQueue.set(id, {{ cb, ms }});
  return id;
}};
globalThis.clearTimeout = (id) => {{
  timeoutQueue.delete(id);
}};

export default async function(h) {{
  const visuals = await import({json.dumps(VISUALS_PATH.resolve().as_uri())});

  visuals.resizeCanvases();
  h.assertEqual(starClears, 1, "Initial resize draws starfield once");
  h.assertEqual(partClears, 0, "Empty particle canvas not cleared on resize");

  visuals.animateVisuals();
  h.assertEqual(rafQueue.size, 0, "Idle starfield should NOT spin rAF directly");
  h.assertEqual(timeoutQueue.size, 1, "Idle starfield should schedule throttled setTimeout");
  h.assertEqual(partClears, 0, "Empty particle canvas should NOT be cleared during idle");

  // Run 3 idle starfield ticks (~66ms each)
  for (let i = 0; i < 3; i++) {{
    const [[tid, entry]] = Array.from(timeoutQueue.entries());
    timeoutQueue.delete(tid);
    nowMs += entry.ms;
    entry.cb();
    const [[rid, rcb]] = Array.from(rafQueue.entries());
    rafQueue.delete(rid);
    rcb(nowMs);
  }}
  h.assertEqual(starClears, 5, "Initial + boot + 3 idle starfield draws");
  h.assertEqual(partClears, 0, "Empty particle canvas still untouched after 3 idle ticks");

  // Pausing cancels all pending work immediately
  visuals.setVisualsPaused(true);
  h.assertEqual(rafQueue.size, 0, "Pause must cancel rAF");
  h.assertEqual(timeoutQueue.size, 0, "Pause must cancel idle timer");

  // Resuming schedules fresh render cleanly
  visuals.setVisualsPaused(false);
  h.assertEqual(rafQueue.size, 1, "Resume kicks off one render frame");

  // Particle burst drives rAF smoothly until particles expire, then clears once and returns to idle timer
  visuals.spawnParticles("#34d399");
  let frames = 0;
  while (rafQueue.size > 0 && frames < 200) {{
    const [[rid, rcb]] = Array.from(rafQueue.entries());
    rafQueue.delete(rid);
    nowMs += 16.67;
    rcb(nowMs);
    frames++;
  }}
  h.assert(frames > 5, "Particle burst must animate across multiple rAF frames");
  h.assertEqual(rafQueue.size, 0, "After burst ends, rAF loop stops");
  h.assertEqual(timeoutQueue.size, 1, "After burst ends, returns to throttled idle timer");
  const clearsAfterBurst = partClears;
  h.assert(clearsAfterBurst > 0, "Particle canvas cleared while animating");

  // One more idle tick must NOT clear particle canvas again
  const [[tid2, entry2]] = Array.from(timeoutQueue.entries());
  timeoutQueue.delete(tid2);
  nowMs += entry2.ms;
  entry2.cb();
  const [[rid2, rcb2]] = Array.from(rafQueue.entries());
  rafQueue.delete(rid2);
  rcb2(nowMs);
  h.assertEqual(partClears, clearsAfterBurst, "Particle canvas stays untouched after final clear");

  print(JSON.stringify({{ ok: true, frames, starClears, partClears }}));
}}
"""
        res = run_gjs_script(script)
        self.assertTrue(res["ok"])


if __name__ == "__main__":
    unittest.main()
