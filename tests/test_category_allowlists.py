"""Tests for the Worker/client cloud-stats category allowlist consistency check."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import bank_tool  # noqa: E402


class RepoAllowlistTest(unittest.TestCase):
    def test_repository_allowlists_are_consistent(self):
        errors = bank_tool.check_category_allowlists(REPO_ROOT)
        self.assertEqual(errors, [], "\n".join(errors))


class AllowlistMismatchTest(unittest.TestCase):
    """Run the check against a temp copy of the relevant files with deliberate drift."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for rel in ("data/categories.json", "cloudflare/worker.js", "js/cloud-stats.js"):
            dst = self.root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO_ROOT / rel, dst)

    def tearDown(self):
        self._tmp.cleanup()

    def _edit(self, rel, old, new):
        fp = self.root / rel
        text = fp.read_text(encoding="utf-8")
        self.assertIn(old, text)
        fp.write_text(text.replace(old, new, 1), encoding="utf-8")

    def _manifest(self):
        return json.loads((self.root / "data/categories.json").read_text(encoding="utf-8"))

    def _write_manifest(self, doc):
        (self.root / "data/categories.json").write_text(json.dumps(doc), encoding="utf-8")

    def test_copy_starts_clean(self):
        self.assertEqual(bank_tool.check_category_allowlists(self.root), [])

    def test_enabled_category_missing_from_worker_fails(self):
        doc = self._manifest()
        doc["categories"].append({"id": "newcat", "enabled": True})
        self._write_manifest(doc)
        self._edit("js/cloud-stats.js", '"physics",', '"physics",\n  "newcat",')
        errors = bank_tool.check_category_allowlists(self.root)
        self.assertTrue(any("worker.js" in e and "newcat" in e for e in errors), errors)
        self.assertTrue(any("not in cloudflare/worker.js" in e for e in errors), errors)

    def test_enabled_category_missing_from_client_fails(self):
        doc = self._manifest()
        doc["categories"].append({"id": "newcat", "enabled": True})
        self._write_manifest(doc)
        self._edit("cloudflare/worker.js", "'physics',", "'physics',\n  'newcat',")
        errors = bank_tool.check_category_allowlists(self.root)
        self.assertTrue(any("cloud-stats.js" in e and "newcat" in e for e in errors), errors)

    def test_disabled_category_may_be_preregistered(self):
        doc = self._manifest()
        doc["categories"].append({"id": "upcoming", "enabled": False})
        self._write_manifest(doc)
        self._edit("cloudflare/worker.js", "'physics',", "'physics',\n  'upcoming',")
        self._edit("js/cloud-stats.js", '"physics",', '"physics",\n  "upcoming",')
        self.assertEqual(bank_tool.check_category_allowlists(self.root), [])

    def test_disabled_category_missing_is_allowed(self):
        doc = self._manifest()
        doc["categories"].append({"id": "upcoming", "enabled": False})
        self._write_manifest(doc)
        self.assertEqual(bank_tool.check_category_allowlists(self.root), [])

    def test_unknown_entry_fails(self):
        self._edit("cloudflare/worker.js", "'physics',", "'physics',\n  'ghost',")
        self._edit("js/cloud-stats.js", '"physics",', '"physics",\n  "ghost",')
        errors = bank_tool.check_category_allowlists(self.root)
        self.assertTrue(any("ghost" in e and "not defined" in e for e in errors), errors)

    def test_missing_pseudo_category_fails(self):
        self._edit("cloudflare/worker.js", "'custom'", "'zzz-removed'")
        errors = bank_tool.check_category_allowlists(self.root)
        self.assertTrue(any("pseudo-category 'custom'" in e for e in errors), errors)

    def test_unparseable_allowlist_fails(self):
        self._edit("js/cloud-stats.js", "KNOWN_CLOUD_CATEGORIES = new Set", "KNOWN_CLOUD_CATEGORIES = makeSet")
        errors = bank_tool.check_category_allowlists(self.root)
        self.assertTrue(any("could not find" in e for e in errors), errors)

    def test_check_app_fails_on_drift(self):
        # cmd_check_app needs more files; just confirm the allowlist errors surface through it.
        doc = self._manifest()
        doc["categories"].append({"id": "newcat", "enabled": True})
        self._write_manifest(doc)
        self.assertEqual(bank_tool.cmd_check_app(self.root), 1)


if __name__ == "__main__":
    unittest.main()
