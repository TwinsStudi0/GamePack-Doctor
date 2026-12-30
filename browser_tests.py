"""Optional Chromium integration tests. Run after installing Playwright."""
import json
from pathlib import Path
import os
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile, ZIP_DEFLATED

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


@unittest.skipUnless(sync_playwright, "Install Playwright for the offline UI suite")
class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.page = self.browser.new_page(viewport={"width": 390, "height": 844})
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(5000)
        self.page.goto(Path(__file__).with_name("GamePack.html").as_uri())

    def load(self, items):
        with ZipFile(self.tmp / "test.zip", "w", ZIP_DEFLATED) as z:
            for path, data in items.items():
                z.writestr(path, data)
        self.page.set_input_files("#zip", self.tmp / "test.zip")
        self.page.wait_for_function("!document.querySelector('#json').disabled")

    def download(self, button):
        with self.page.expect_download() as event:
            self.page.click(button)
        return event.value.path()

    def test_unity_export(self):
        self.load({"Game/ProjectSettings/ProjectVersion.txt": "m_EditorVersion: 6000.3",
                   "Game/Library/cache": "temp", "Game/.env": "private",
                   "Game/Assets/main.unity": "guid: " + "1"*32, "Game/سلام.txt": "hello"})
        self.assertIn("6000.3", self.page.inner_text("#engine"))
        self.assertIn("Unresolved GUID", self.page.inner_text("#list"))
        with ZipFile(self.download("#exportZip")) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 3)
            self.assertEqual(z.read("Game/سلام.txt"), b"hello")

    def test_godot(self):
        self.load({"g/project.godot": "", "g/img.png": "x",
                   "g/main.gd": 'load("res://Img.png")\nload("res://gone.png")'})
        self.assertIn("Path case mismatch", self.page.inner_text("#list"))
        self.assertIn("Missing resource", self.page.inner_text("#list"))
        self.page.fill("#q", "gone")
        self.assertNotIn("mismatch", self.page.inner_text("#list"))
        self.assertEqual(len(json.loads(self.download("#json").read_text())["issues"]), 2)

    def test_path(self):
        self.load({"../escape": "x", "A": "", "a": ""})
        self.assertTrue(self.page.is_disabled("#exportZip"))
        self.assertEqual(self.page.inner_text("#errors"), "2")

    def test_credential(self):
        self.load({"a.ini": "-----BEGIN PRIVATE KEY-----"})
        self.assertTrue(self.page.is_disabled("#exportZip"))

    def test_html(self):
        self.load({"<script>.txt": "x"})
        self.assertIn("&lt;script&gt;", self.download("#report").read_text())

    def test_folder(self):
        (self.tmp / "x.blend").touch()
        (self.tmp / "y.uproject").touch()
        self.page.set_input_files("#folder", self.tmp)
        self.page.wait_for_function("!document.querySelector('#json').disabled")
        self.assertIn("Blender", self.page.inner_text("#engine"))
        self.assertIn("Unreal", self.page.inner_text("#engine"))
        self.assertTrue(self.page.evaluate("document.body.scrollWidth<=innerWidth"))

    def test_invalid(self):
        bad = self.tmp / "bad.zip"
        bad.write_bytes(b"garbage")
        self.page.set_input_files("#zip", bad)
        self.page.wait_for_function("document.querySelector('#status').textContent.startsWith('Scan failed')")
        self.assertTrue(self.page.is_disabled("#exportZip"))

    def test_demo_export(self):
        self.page.click("#demo")
        self.assertEqual(self.page.inner_text("#count"), "6")
        self.page.click("#summary")
        self.page.fill("#filter", "backup")
        self.page.uncheck("#entries input")
        self.assertEqual(self.page.inner_text("#skip"), "2")
        with ZipFile(self.download("#exportZip")) as z:
            self.assertEqual(len(z.namelist()), 4)
            self.assertNotIn("Demo/Art/backup.png", z.namelist())
        self.assertIn("Demo/Art/backup.png", self.download("#report").read_text())
        self.assertEqual(json.loads(self.download("#json").read_text())["manualExclusions"],
                         ["Demo/Art/backup.png"])
