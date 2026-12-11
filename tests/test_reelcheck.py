import json
import tempfile
import unittest
from pathlib import Path

import reelcheck


class ReelcheckTests(unittest.TestCase):
    def test_valid_shots_and_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "shots.json"
            source.write_text(json.dumps({"shots": [
                {"path": "intro.mp4", "start": 0, "end": 2},
                {"path": "main.mp4", "start": 2, "end": 5, "label": "main"},
            ]}), encoding="utf-8")
            shots = reelcheck.load_shots(source)
        self.assertEqual(reelcheck.validate(shots), [])
        self.assertIn("file 'intro.mp4'", reelcheck.ffconcat(shots))
        self.assertIn("outpoint 5", reelcheck.ffconcat(shots))

    def test_overlap_and_gap_are_reported(self):
        shots = [
            reelcheck.Shot("a.mp4", 0, 3),
            reelcheck.Shot("b.mp4", 4, 5),
            reelcheck.Shot("c.mp4", 4.5, 6),
        ]
        errors = reelcheck.validate(shots)
        self.assertTrue(any("gap" in error for error in errors))
        self.assertTrue(any("overlaps" in error for error in errors))

    def test_cli_smoke(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "shots.json"
            manifest = Path(directory) / "edit.ffconcat"
            source.write_text(json.dumps([{"path": "clip.mp4", "end": 1.5}]), encoding="utf-8")
            self.assertEqual(reelcheck.main([str(source), "--json", "-o", str(manifest)]), 0)
            self.assertTrue(manifest.exists())


if __name__ == "__main__":
    unittest.main()
