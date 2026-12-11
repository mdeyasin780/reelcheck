# Reelcheck

Reelcheck is a tiny, dependency-free CLI for the handoff between developers and video editors. It validates a JSON shot list for overlaps and accidental gaps, reports a deterministic duration, and emits an [FFmpeg](https://ffmpeg.org/) `ffconcat` manifest.

## Why this exists

Modern developer workflows increasingly delegate multi-file tasks to agents, while browser and command-line media pipelines make lightweight, reproducible video processing practical. Reelcheck keeps the media edit decision in a reviewable text file and makes a common failure mode—bad timeline boundaries—easy to catch in CI before an export job runs.

## Usage

```bash
python3 reelcheck.py sample-shots.json
python3 reelcheck.py sample-shots.json --json -o edit.ffconcat
ffmpeg -f concat -safe 0 -i edit.ffconcat -c copy output.mp4
```

Input may be an array or an object containing `shots`:

```json
{"shots": [
  {"path": "intro.mp4", "start": 0, "end": 3},
  {"path": "demo.mp4", "start": 3, "end": 12, "label": "demo"}
]}
```

By default shots must be contiguous and non-overlapping. Use `--allow-gaps` when gaps are intentional. `--json` is intended for scripts and CI; exit code `0` means valid, `1` means timeline errors, and `2` means malformed input or usage errors.

## Development

The test suite uses only Python's standard library:

```bash
python3 -m unittest discover -s tests -v
python3 reelcheck.py sample-shots.json --json -o /tmp/reelcheck-smoke.ffconcat
```

## Attribution

Reelcheck is original code by ET Tech BD. It invokes no third-party Python packages. The generated manifest targets FFmpeg, an independent open-source project; consult the [FFmpeg license page](https://ffmpeg.org/legal.html) for FFmpeg's own licensing terms. This repository does not bundle FFmpeg or any media assets.

## License

MIT. See [LICENSE](LICENSE).
