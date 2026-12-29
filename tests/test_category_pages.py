import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
import generate_category_pages as gcp  # noqa: E402
import stamp_version  # noqa: E402


class TestCategoryLandingPages(unittest.TestCase):
    def test_repo_pages_are_up_to_date(self):
        stale = gcp.generate(REPO_ROOT, check_only=True)
        self.assertEqual(stale, [], f"Stale generated files: {stale}")

    def test_generated_pages_have_seo_tags_json_ld_and_sample_round(self):
        manifest = json.loads((REPO_ROOT / "data" / "categories.json").read_text(encoding="utf-8"))
        enabled = [c for c in manifest["categories"] if c.get("enabled")]
        self.assertGreaterEqual(len(enabled), 10)

        index_html = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="categories/"', index_html)

        sitemap_root = ET.fromstring((REPO_ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        locs = {el.text for el in sitemap_root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
        self.assertIn("https://corvus.expert/", locs)
        self.assertIn("https://corvus.expert/categories/", locs)

        dir_html = (REPO_ROOT / "categories" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<link rel="canonical" href="https://corvus.expert/categories/" />', dir_html)

        for cat in enabled:
            cid = cat["id"]
            page_path = REPO_ROOT / "categories" / cid / "index.html"
            self.assertTrue(page_path.is_file(), f"Missing {page_path}")
            page_html = page_path.read_text(encoding="utf-8")

            canonical = f"https://corvus.expert/categories/{cid}/"
            self.assertIn(canonical, locs)
            self.assertIn(f'href="categories/{cid}/"', index_html)
            self.assertIn(f'href="{cid}/"', dir_html)
            self.assertIn(f'<link rel="canonical" href="{canonical}" />', page_html)
            # Static SEO-only pages: no play, endless practice, or explore controls
            self.assertNotIn("?category=", page_html)
            self.assertNotIn("ENDLESS PRACTICE", page_html)
            self.assertNotIn("EXPLORE MORE CATEGORIES", page_html)
            self.assertNotIn("PLAY NOW", page_html)
            self.assertNotIn("<details", page_html)
            # Static example question directly shows 2 TRUE, 1 LIE, and explanation
            self.assertEqual(page_html.count("cl-stmt-badge--truth"), 2)
            self.assertEqual(page_html.count("cl-stmt-badge--lie"), 1)
            self.assertIn("cl-sample-explanation", page_html)

            m_ld = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', page_html, re.S)
            self.assertIsNotNone(m_ld, f"Missing JSON-LD on {cid}")
            ld = json.loads(m_ld.group(1))
            types = {item["@type"] for item in ld}
            self.assertEqual(types, {"VideoGame", "BreadcrumbList"})

        # Directory index also has no play/explore buttons
        self.assertNotIn("?category=", dir_html)
        self.assertNotIn("EXPLORE →", dir_html)
        self.assertNotIn("▶ PLAY", dir_html)

    def test_add_modify_and_disable_category_updates_automatically(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "data" / "categories").mkdir(parents=True)
            shutil.copy(REPO_ROOT / "index.html", tmp / "index.html")
            shutil.copy(REPO_ROOT / "data" / "categories.json", tmp / "data" / "categories.json")
            for p in (REPO_ROOT / "data" / "categories").glob("*.json"):
                shutil.copy(p, tmp / "data" / "categories" / p.name)

            # First sync
            gcp.generate(tmp, check_only=False)
            self.assertEqual(gcp.generate(tmp, check_only=True), [])

            # Add a new enabled category & disable an existing one
            manifest = json.loads((tmp / "data" / "categories.json").read_text(encoding="utf-8"))
            for c in manifest["categories"]:
                if c["id"] == "animals":
                    c["enabled"] = False
            manifest["categories"].append({
                "id": "botany",
                "prefix": "bot",
                "name": "Botany",
                "icon": "🌿",
                "description": "Trees, fungi, and plant physiology.",
                "file": "data/categories/botany.json",
                "enabled": True,
                "counts": {"total": 1, "verified": 1, "draft": 0, "retired": 0},
            })
            (tmp / "data" / "categories.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            (tmp / "data" / "categories" / "botany.json").write_text(
                json.dumps({
                    "schemaVersion": 1,
                    "categoryId": "botany",
                    "puzzles": [{
                        "id": "bot-0001",
                        "truths": ["Bananas are botanically classified as berries.", "Bamboo is a grass."],
                        "lie": "Strawberries are true botanical berries.",
                        "explanation": "Strawberries are accessory fruits whose seeds sit outside the flesh.",
                        "tags": ["plants", "botany"],
                        "difficulty": "easy",
                        "status": "verified",
                        "createdAt": "2026-12-30",
                    }],
                }),
                encoding="utf-8",
            )

            # --check must catch drift
            stale = gcp.generate(tmp, check_only=True)
            self.assertIn("categories/botany/index.html", stale)
            self.assertIn("categories/animals/ (stale)", stale)

            # Regenerate must add botany, remove animals, update sitemap & footer
            gcp.generate(tmp, check_only=False)
            self.assertTrue((tmp / "categories" / "botany" / "index.html").is_file())
            self.assertFalse((tmp / "categories" / "animals").exists())
            self.assertIn("https://corvus.expert/categories/botany/", (tmp / "sitemap.xml").read_text(encoding="utf-8"))
            self.assertNotIn("https://corvus.expert/categories/animals/", (tmp / "sitemap.xml").read_text(encoding="utf-8"))
            self.assertIn('href="categories/botany/"', (tmp / "index.html").read_text(encoding="utf-8"))
            self.assertNotIn('href="categories/animals/"', (tmp / "index.html").read_text(encoding="utf-8"))
            self.assertEqual(gcp.generate(tmp, check_only=True), [])

    def test_stamp_version_updates_category_css_links(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            site = Path(tmpdir) / "_site"
            shutil.copytree(REPO_ROOT / "categories", site / "categories")
            shutil.copy(REPO_ROOT / "index.html", site / "index.html")
            stamp_version.stamp_site(site, sha="1234567890abcdef")

            ww2_html = (site / "categories" / "ww2" / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="../../css/styles.css?v=1234567"', ww2_html)
            self.assertIn('href="../../site.webmanifest?v=1234567"', ww2_html)
            self.assertIn('content="https://corvus.expert/assets/og-image.png"', ww2_html)

            dir_html = (site / "categories" / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="../css/styles.css?v=1234567"', dir_html)

    def test_workflows_run_generator_check_and_stage_categories(self):
        pages_yml = (REPO_ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        val_yml = (REPO_ROOT / ".github" / "workflows" / "validate-data.yml").read_text(encoding="utf-8")
        self.assertIn("generate_category_pages.py --check", pages_yml)
        self.assertIn("cp -r assets css js categories _site/", pages_yml)
        self.assertIn("generate_category_pages.py --check", val_yml)


if __name__ == "__main__":
    unittest.main()
