# engines (VM engine work, merge staging)

The artificial-intelligence engines built on the VM are being merged here:
`engines/music/` (chords, arrangement, medley, chip versions), `engines/art/` (a line
drawing becomes a concept, sprites, moves and video) and their shared `RUNBOOK.md`.

## What is already known from the OCR read (2026-12-23, alignerr/taiga-captures)

- Every part has tiers: `--tier 0` is free code, no Claude, no network; tiers 1 and 2
  may let Claude Haiku pick between its answers; tier 3 may use Claude Sonnet; worse
  picks are dropped. No real Claude has tried any of them (as of the report).
- Commands shown in the VM runbook:
  - `python -m engines.music song.wav --out result`
  - `python -m engines.art all engines/art/examples/ghost.png --out out/ghost`
- Rebuild from backup: `python PP-engine-backup.py --restore EMPTY_FOLDER`, then
  `cd EMPTY_FOLDER/bullet-hell-engine`, `python -m venv out/env`, activate it,
  `pip install pillow`.
- Measured limits (from MILESTONE-4-DETAILS.md): free music makes notes and chip
  versions but hears no words and wrote about twice the notes on the known medley;
  free art only colours and moves the drawing and can miss a gap without saying.
- `REBUILD.md` parts 1.49 to 1.51 rebuild the engines; each engine has its own RUNBOOK.md.

## How to land the real files

Copy the VM's `engines/` tree (and `RUNBOOK.md`, the 7.6 MB `REBUILD.md`,
`MILESTONE-4-DETAILS.md`) into this folder, then run:

    python tools/ingest_vm_docs.py --check

`OCR-EXTRACT-2026-12-23.md` beside this file is the raw OCR of what was on screen
during the first read; `ENGINE-NOTES.generated.md` is the distilled list of lines.
Re-run `tools/ingest_vm_docs.py` after any new read or after the real files land.
