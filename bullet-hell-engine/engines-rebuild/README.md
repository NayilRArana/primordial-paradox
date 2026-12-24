# engines-rebuild

Tier 0 rebuild of the VM engines and the project gate, folded into this repo on
2026-12-23 from `arananet/alignerr/vm-rebuild` (the rebuild reviewed in its
AUDIT.md). Offline, deterministic: Python 3 with numpy and Pillow only. No
model, no network.

## Layout

- `engines/music.py`: tier 0 music engine, `python3 -m engines.music`.
- `engines/art/`: tier 0 art engine, `python3 -m engines.art`.
- `tools/gate.py`, `tools/book.py`, `tools/share.py`, `tools/hooks/pre-commit`:
  the rebuilt save gate and its helpers.
- `engines/test_music.py`, `engines/art/tests/test_art_engine.py`,
  `tests/test_gate.py`: pytest suites for the above.

## Run from this folder

```
python3 -m pytest -q engines/test_music.py
python3 -m pytest -q engines/art/tests/test_art_engine.py
python3 -m pytest -q tests/test_gate.py
```

Each engine also reads a whole run from its own report: `engines/REPORT.md` and
`engines/art/REPORT.md` (with `engines/art/RUNBOOK.md`).
