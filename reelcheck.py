#!/usr/bin/env python3
"""Validate a JSON shot list and emit an FFmpeg concat manifest."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Shot:
    path: str
    start: float
    end: float
    label: str = ""

    @property
    def duration(self) -> float:
        return self.end - self.start


def load_shots(path: Path) -> list[Shot]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    raw_shots = payload.get("shots") if isinstance(payload, dict) else payload
    if not isinstance(raw_shots, list):
        raise ValueError("input must be a JSON array or an object with a 'shots' array")
    shots: list[Shot] = []
    for index, raw in enumerate(raw_shots, 1):
        if not isinstance(raw, dict):
            raise ValueError(f"shot {index}: expected an object")
        try:
            shot = Shot(
                path=str(raw["path"]),
                start=float(raw.get("start", 0)),
                end=float(raw["end"]),
                label=str(raw.get("label", "")),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"shot {index}: requires path and numeric end") from exc
        if not shot.path:
            raise ValueError(f"shot {index}: path cannot be empty")
        if shot.start < 0 or shot.end <= shot.start:
            raise ValueError(f"shot {index}: end must be greater than start >= 0")
        shots.append(shot)
    return shots


def validate(shots: list[Shot], *, allow_gaps: bool = False) -> list[str]:
    errors: list[str] = []
    previous_end = 0.0
    for index, shot in enumerate(shots, 1):
        if index > 1 and shot.start < previous_end:
            errors.append(f"shot {index}: overlaps previous shot at {previous_end:g}s")
        if index > 1 and not allow_gaps and shot.start > previous_end:
            errors.append(f"shot {index}: gap from {previous_end:g}s to {shot.start:g}s")
        previous_end = max(previous_end, shot.end)
    return errors


def ffconcat(shots: list[Shot]) -> str:
    lines = ["ffconcat version 1.0"]
    for shot in shots:
        escaped = shot.path.replace("'", "'\\''")
        lines.extend([f"file '{escaped}'", f"inpoint {shot.start:g}", f"outpoint {shot.end:g}"])
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate shot lists and make FFmpeg concat manifests.")
    parser.add_argument("shotlist", type=Path, help="JSON shot list")
    parser.add_argument("-o", "--output", type=Path, help="write an ffconcat manifest")
    parser.add_argument("--allow-gaps", action="store_true", help="permit gaps between shots")
    parser.add_argument("--json", action="store_true", dest="as_json", help="emit machine-readable results")
    args = parser.parse_args(argv)
    try:
        shots = load_shots(args.shotlist)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    errors = validate(shots, allow_gaps=args.allow_gaps)
    result = {
        "shots": len(shots),
        "duration": round(sum(shot.duration for shot in shots), 3),
        "valid": not errors,
        "errors": errors,
    }
    if args.as_json:
        print(json.dumps(result, indent=2))
    elif errors:
        print("invalid shot list:")
        print("\n".join(f"- {error}" for error in errors))
    else:
        print(f"valid: {len(shots)} shots, {result['duration']:g}s total")
    if errors:
        return 1
    if args.output:
        args.output.write_text(ffconcat(shots), encoding="utf-8")
        print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
