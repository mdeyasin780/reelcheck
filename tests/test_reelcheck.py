import json
from pathlib import Path

import reelcheck


def test_valid_shots_and_manifest(tmp_path: Path):
    source = tmp_path / "shots.json"
    source.write_text(json.dumps({"shots": [
        {"path": "intro.mp4", "start": 0, "end": 2},
        {"path": "main.mp4", "start": 2, "end": 5, "label": "main"},
    ]}))
    shots = reelcheck.load_shots(source)
    assert reelcheck.validate(shots) == []
    assert "file 'intro.mp4'" in reelcheck.ffconcat(shots)
    assert "outpoint 5" in reelcheck.ffconcat(shots)


def test_overlap_and_gap_are_reported():
    shots = [reelcheck.Shot("a.mp4", 0, 3), reelcheck.Shot("b.mp4", 4, 5), reelcheck.Shot("c.mp4", 4.5, 6)]
    errors = reelcheck.validate(shots)
    assert any("gap" in error for error in errors)
    assert any("overlaps" in error for error in errors)


def test_cli_smoke(tmp_path: Path, capsys):
    source = tmp_path / "shots.json"
    manifest = tmp_path / "edit.ffconcat"
    source.write_text(json.dumps([{"path": "clip.mp4", "end": 1.5}]))
    assert reelcheck.main([str(source), "--json", "-o", str(manifest)]) == 0
    assert manifest.exists()
    assert json.loads(capsys.readouterr().out.split("wrote")[0])["valid"] is True
