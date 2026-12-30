from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from zipfile import ZipFile
from doctor import scan


class ProjectTests(unittest.TestCase):
    def check(self, entries):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.zip"
            with ZipFile(path, "w") as archive:
                for name, content in entries.items():
                    archive.writestr(name, content)
            return [x["code"] for x in scan(path)["issues"]]

    def test_folder(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "project.godot").touch()
            self.assertEqual(scan(p)["engines"], ["Godot"])

    def test_clean(self):
        self.assertEqual(self.check({"demo/Assets/a": "", "demo/Assets/a.meta": ""}), [])

    def test_unity(self):
        self.assertEqual(self.check({"Assets/x.png": ""}), ["missing_meta"])

    def test_case(self):
        self.assertEqual(self.check({"A": "", "a": ""}), ["case_collision"])

    def test_path(self):
        self.assertEqual(self.check({"../escape": ""}), ["unsafe_path"])

    def test_private(self):
        self.assertEqual(self.check({".env": "example"}), ["private_file_name"])

    def test_guid(self):
        self.assertEqual(self.check({"Assets/"+x+".meta": "guid: "+"a"*32 for x in "ab"}), ["duplicate_guid"])

    def test_lfs(self):
        self.assertEqual(self.check({"a": "version https://git-lfs.github.com/spec/v1\noid sha256:abc"}), ["lfs_pointer"])
