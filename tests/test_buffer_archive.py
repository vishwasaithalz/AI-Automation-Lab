"""Test deterministic selection of existing 60 archival MP4s, offline."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

PATH = Path(__file__).resolve().parents[1] / "social" / "buffer" / "select_60.py"
SPEC = importlib.util.spec_from_file_location("buffer_select_60", PATH)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class Select60Tests(unittest.TestCase):
    def make_archive(self, root):
        root = Path(root)
        (root / "videos").mkdir()
        (root / "videos" / "01_white-shoe-sunday.mp4").write_bytes(b"X" * 110000)
        (root / "manifest.json").write_text(json.dumps([
            {"index": 1, "title": "white-shoe-sunday", "filename": "01_white-shoe-sunday.mp4",
             "source": "https://example.com/01-white-shoe-sunday.jpg", "seconds": 20.0}
        ]))
        return root

    def test_exact_archive_video_and_caption(self):
        with tempfile.TemporaryDirectory() as d:
            plan = MOD.plan_from_batch(1, self.make_archive(d))
            self.assertEqual(plan["index"], 1)
            self.assertIn("white school shoes", plan["caption"])
            self.assertEqual(plan["format"], "MP4 1080x1920 H264 AAC")
            self.assertEqual(len(plan["sha256"]), 64)
            self.assertIn("#NostalgiaEXE", plan["caption"])
            self.assertNotIn("\u2014", plan["caption"])

    def test_reject_wrong_index(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                MOD.plan_from_batch(2, self.make_archive(d))

    def test_no_duplicate_video_selection(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.make_archive(d)
            (root / "backup").mkdir()
            (root / "backup" / "01_white-shoe-sunday.mp4").write_bytes(b"X" * 110000)
            with self.assertRaises(ValueError):
                MOD.plan_from_batch(1, root)

    def test_reject_out_of_range(self):
        with tempfile.TemporaryDirectory() as d:
            for index in (0, -1, 61, 500):
                with self.subTest(index=index):
                    with self.assertRaises(ValueError):
                        MOD.plan_from_batch(index, Path(d))


if __name__ == "__main__":
    unittest.main()
