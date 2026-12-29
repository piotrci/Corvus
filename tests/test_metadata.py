import html
import json
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STAMP_SCRIPT = REPO_ROOT / "scripts" / "stamp_version.py"


def read_png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise AssertionError(f"{path} is not a valid PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


class TestDirectoryMetadata(unittest.TestCase):
    def setUp(self):
        self.index_html = (REPO_ROOT / "index.html").read_text(encoding="utf-8")

    def _meta_content(self, attr: str, key: str) -> str | None:
        pat = re.compile(rf'<meta\s+{attr}="{re.escape(key)}"\s+content="([^"]+)"', re.I)
        m = pat.search(self.index_html)
        return html.unescape(m.group(1)) if m else None

    def test_core_seo_and_social_meta_tags(self):
        m_title = re.search(r"<title>([^<]+)</title>", self.index_html)
        self.assertIsNotNone(m_title)
        title = html.unescape(m_title.group(1))
        self.assertGreaterEqual(len(title), 20)
        self.assertLessEqual(len(title), 60)

        desc = self._meta_content("name", "description")
        self.assertIsNotNone(desc)
        self.assertGreaterEqual(len(desc), 80)
        self.assertLessEqual(len(desc), 160)

        self.assertEqual(self._meta_content("name", "theme-color"), "#0b0e1a")
        self.assertIn("index, follow", self._meta_content("name", "robots") or "")
        self.assertIn('<link rel="canonical" href="https://corvus.expert/" />', self.index_html)

        self.assertEqual(self._meta_content("property", "og:type"), "website")
        self.assertEqual(self._meta_content("property", "og:site_name"), "CORVUS")
        self.assertEqual(self._meta_content("property", "og:url"), "https://corvus.expert/")
        self.assertEqual(self._meta_content("property", "og:image"), "https://corvus.expert/assets/og-image.png")
        self.assertEqual(self._meta_content("property", "og:image:width"), "1200")
        self.assertEqual(self._meta_content("property", "og:image:height"), "630")
        self.assertTrue(self._meta_content("property", "og:image:alt"))

        self.assertEqual(self._meta_content("name", "twitter:card"), "summary_large_image")
        self.assertEqual(self._meta_content("name", "twitter:image"), "https://corvus.expert/assets/og-image.png")
        self.assertTrue(self._meta_content("name", "twitter:title"))
        self.assertTrue(self._meta_content("name", "twitter:description"))

    def test_videogame_json_ld(self):
        m = re.search(
            r'<script type="application/ld\+json">\s*(.*?)\s*</script>',
            self.index_html,
            re.S,
        )
        self.assertIsNotNone(m, "Missing JSON-LD structured data script")
        data = json.loads(m.group(1))
        self.assertEqual(data["@context"], "https://schema.org")
        self.assertEqual(data["@type"], "VideoGame")
        self.assertEqual(data["url"], "https://corvus.expert/")
        self.assertEqual(data["image"], "https://corvus.expert/assets/og-image.png")
        self.assertEqual(data["playMode"], "SinglePlayer")
        self.assertTrue(data["isAccessibleForFree"])
        self.assertEqual(data["offers"]["price"], "0")

    def test_icon_and_og_asset_dimensions(self):
        og_path = REPO_ROOT / "assets" / "og-image.png"
        self.assertTrue(og_path.is_file())
        self.assertEqual(read_png_size(og_path), (1200, 630))
        self.assertLess(og_path.stat().st_size, 600_000)

        for rel, expected_size in [
            ("assets/favicon-32x32.png", (32, 32)),
            ("assets/apple-touch-icon.png", (180, 180)),
            ("assets/icon-192.png", (192, 192)),
            ("assets/icon-512.png", (512, 512)),
            ("assets/icon-maskable-512.png", (512, 512)),
        ]:
            fp = REPO_ROOT / rel
            self.assertTrue(fp.is_file(), f"Missing {rel}")
            self.assertEqual(read_png_size(fp), expected_size, f"Unexpected size for {rel}")

        ico_path = REPO_ROOT / "favicon.ico"
        self.assertTrue(ico_path.is_file())
        self.assertGreater(ico_path.stat().st_size, 100)

    def test_manifest_robots_sitemap_and_pages_staging(self):
        manifest = json.loads((REPO_ROOT / "site.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["short_name"], "CORVUS")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["background_color"], "#0b0e1a")
        self.assertEqual(manifest["theme_color"], "#0b0e1a")
        self.assertIn("games", manifest["categories"])
        for icon in manifest["icons"]:
            self.assertTrue((REPO_ROOT / icon["src"]).is_file(), f"Missing manifest icon {icon['src']}")

        robots = (REPO_ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Allow: /", robots)
        self.assertIn("Sitemap: https://corvus.expert/sitemap.xml", robots)

        root = ET.fromstring((REPO_ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        locs = [el.text for el in root.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertIn("https://corvus.expert/", locs)

        pages_yml = (REPO_ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        for fname in ("favicon.ico", "site.webmanifest", "robots.txt", "sitemap.xml", "google826d6123bf79a20f.html"):
            self.assertIn(fname, pages_yml, f"pages.yml must stage {fname}")

    def test_stamp_version_preserves_absolute_og_url_and_stamps_local_icons(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            site = Path(tmpdir) / "_site"
            (site / "js").mkdir(parents=True)
            (site / "css").mkdir(parents=True)
            (site / "assets").mkdir(parents=True)
            shutil.copy(REPO_ROOT / "index.html", site / "index.html")

            proc = subprocess.run(
                ["python3", str(STAMP_SCRIPT), str(site), "--sha", "deadbeef1234567890"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            stamped = (site / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="favicon.ico?v=deadbee"', stamped)
            self.assertIn('href="assets/favicon-32x32.png?v=deadbee"', stamped)
            self.assertIn('href="assets/apple-touch-icon.png?v=deadbee"', stamped)
            self.assertIn('href="site.webmanifest?v=deadbee"', stamped)
            self.assertIn('content="https://corvus.expert/assets/og-image.png"', stamped)
            self.assertNotIn("og-image.png?v=", stamped)


if __name__ == "__main__":
    unittest.main()
