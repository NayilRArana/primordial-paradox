# Task 4 report: the art engine, tier 0 rebuild

## What was built

A runnable tier 0 art engine under `D:/AI Agent Automations/Shared/projects/arananet/alignerr/vm-rebuild/engines/art/`.
It reads a line drawing and runs five stages in order: lines, concept, sprites, animation, video.
Python 3 with numpy and Pillow only. No model, no network, no ffmpeg, no font files.
Every stage is deterministic for the same input, seed and size.

Files under `engines/`:

| File | Lines | What it does |
| --- | ---: | --- |
| `engines/__init__.py` | 19 | package marker (already present, not changed) |
| `engines/art/__init__.py` | 3 | package docstring |
| `engines/art/__main__.py` | 5 | `python -m engines.art` entry |
| `engines/art/cli.py` | 265 | argparse CLI, `all`, five single stages, `verify`, `examples`, manifest, refusal rules |
| `engines/art/common.py` | 370 | palette numbers, Otsu, connected labels, grow/shrink, Zhang-Suen thin, sheet board, text, size parser |
| `engines/art/lines.py` | 460 | stage 1: clean drawing, bridge breaks, `lines.png` and `lines.json` |
| `engines/art/concept.py` | 452 | stage 2: closed areas, blobs, pairs, highlights, eight schemes, `colored.png`, `parts.png`, `concept.png`, `concept.json` |
| `engines/art/sprites.py` | 359 | stage 3: sprite, three line weights, tile rule, eyes, swinging part, `sprite.png`, `sprite_parts.png`, `sprite_sheet.png`, `sprite.json` |
| `engines/art/animation.py` | 324 | stage 4: 13 frames, five moves with timing and loop flags, `sheet.png`, `sheet.json` |
| `engines/art/video.py` | 234 | stage 5: 512 by 486 animated GIF with sky, snow, ground, labels, `video.gif`, `video.json` |
| `engines/art/examples/draw_examples.py` | 225 | draws `ghost.png`, `knight.png`, `ghost_rough.png` |
| `engines/art/tests/test_art_engine.py` | 545 | 25 pytest tests |
| `engines/art/RUNBOOK.md` | 215 | per stage rules for the user |
| `engines/art/REPORT.md` | 176 | this file: results and gaps |

Example pictures (drawn by code, committed as PNGs):
`engines/art/examples/ghost.png` 10,628 bytes, `knight.png` 8,890 bytes, `ghost_rough.png` 19,786 bytes, all 512 by 512.

## Commands run and real results

Environment: Python 3.14.7, Pillow 13.0.0, numpy 2.5.3, pytest 9.1.1, Windows 11, git bash.
All commands from `D:/AI Agent Automations/Shared/projects/arananet/alignerr/vm-rebuild`.

### Tests

```
python3 -m pytest -q engines/art/tests/test_art_engine.py
.........................                                                [100%]
25 passed in 108.47s (0:01:48)
exit 0
```

Zero failed, zero skipped. The 25 tests cover the three example drawings, the
modes Pillow opens (RGB, RGBA, JPEG, 16 bit grey, EXIF turn), blank-page refusal,
closed areas before and after bridging on the rough ghost, the eight schemes and
seed tie turn, region pairs, highlights and faces, the sprite tile rule (every
8 by 8 tile uses black plus one of two sets), the outline rule, eye boxes, the
swinging part, size 16, 32 and 128, the 13 frames and their timings, the GIF
size 512 by 486, frame count 151, loop 0, sky pick, snow movement, manifest
hashes, verify pass and tamper catch, byte-identical repeat run, single-stage
chain, refusal to write over the input, tier and answers refusal, and that no
model or network package is imported.

### Demo run, canonical runbook command

```
python3 -m engines.art all engines/art/examples/ghost.png --out out/ghost --seed 8
```

Took 5,803 ms; exit 0; five stage lines printed, `manifest out\ghost\manifest.json`.

```
python3 -m engines.art verify out/ghost
every output matches its hash
```

Output files in `out/ghost` with byte sizes from `ls -la`:

| File | Bytes |
| --- | ---: |
| lines.png | 3,201 |
| lines.json | 958 |
| colored.png | 4,458 |
| parts.png | 3,131 |
| concept.png | 72,782 |
| concept.json | 4,782 |
| sprite.png | 405 |
| sprite_parts.png | 302 |
| sprite_sheet.png | 3,830 |
| sprite.json | 1,274 |
| sheet.png | 2,096 |
| sheet.json | 1,793 |
| video.gif | 414,249 |
| video.json | 1,069 |
| manifest.json | 9,446 |
| answers.json | 4 |

SHA-256, first 16 characters, from `sha256sum out/ghost/*`:

```
lines.png        a2016be8c2334512
lines.json       97f3393b39263e04
colored.png      d7df433e7f048f94
parts.png        e9e27da197fd7bc4
concept.png      47a481c7aa041745
concept.json     57d9ffe13aee5a41
sprite.png       d855ce8212d8b828
sprite_parts.png 1880a400ef6eb725
sprite_sheet.png 8c9b9ab0c21918d7
sprite.json      189cff3d6eec71ca
sheet.png        b4172c8cc390154e
sheet.json       238fad2249aa9da4
video.gif        3b60eec529ec7324
video.json       4f2c7ccb4b351400
manifest.json    dc3aaa615083804f
answers.json     e3566b3a06430868
```

A second run of the same command into a fresh folder gave the same bytes for
all 14 outputs and the same manifest outputs. The test
`test_same_seed_gives_the_same_bytes` checks this on every run.

### Other examples

| Run | Time | gap | closed areas | scheme | areas | eyes | line weight | lost | swing | frames | palette |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| ghost, seed 8 | 5,803 ms | 0 | 3 | holly | 5 | 1 pair | bold | 0 | part 4, side -1 | 151 | 6 |
| ghost_rough, seed 8 | 6,502 ms | 8 | 3 | holly | 5 | 1 pair | bold | 0 | part 4, side -1 | 151 | 6 |
| knight, seed 8 | 6,094 ms | 0 | 9 | frost | 11 | 1 pair | bold | 0 | part 2, side 1 | 151 | 7 |

All three pass `verify` with `every output matches its hash`.
`out/ghost_rough/video.gif` is 397,146 bytes; `out/knight/video.gif` is 466,320 bytes.
The rough ghost removed 232 specks, bridged a gap of 8 pixels, and still found
both eyes as one mirrored blob pair; its sprite lost 0 areas.

Numbers inside `out/ghost`:

- lines: line width 11.04 px, 2 loose ends left (the smile), no specks removed; candidates 0, 8, 16, 24, 32, 48 all close 3 areas, smallest chosen (0).
- concept: 5 areas (body, two eye glints, two arm rings), body flagged face, glints flagged highlight and paired, arms paired.
- sprites: size 48, frame side 64, sets [[1, 2], [1, 3]], tile offset [0, 0], black share 0.2261, score 15.0, cut row 26.
- animation: 13 frames, blink wait 1560 ms, bounce 3 rows.
- video: 512 by 486, 151 pictures at 86 ms each (12,986 ms total), navy 084058 sky, 70 snow dots, 6 palette colours, GIF loop 0.

## Gaps against the book

- Tiers 1 to 3 are not built. The CLI refuses `--tier 1`, 2, 3 with exit 2 and
  `--answers` at tier 0 with exit 1. No model package is imported anywhere;
  `anthropic` is not installed or called.
- The engine is a rebuild from the OCR runbook and the engine spec, not a copy
  of the original code. Thresholds and constants were chosen from the wording:
  Otsu bounds 88 and 215, areas at least 24 pixels (a glint can be about 40),
  candidate gaps 0 to 48, line weights 0.45, 0.30, 0.18, blink wait 1200 to
  2400 steps 120, hop 1 to 3. The original numbers may differ, so the output
  hashes do not match the book's recorded prefixes (for example ghost.png
  ff5698f37ba15182, lines.png 17772f2d5f65c423, colored.png 37b9e55eb58f76ab).
- The eight colour schemes and their four colours each, the four sky colours
  and the ground and snow colours are typed in from the runbook; the full
  55-colour game palette file was not present.
- A GIF stores whole centiseconds, so the 86 ms picture time becomes 80 ms in
  the file; `video.json` records both. The sheet timings are rounded to
  pictures by round(ms / 86) with a minimum of 1.
- Snow: 70 dots, speeds 1 and 2, one column of sway every 6 pictures is the
  rebuild's reading of "about 55 colours" and the runbook text; the exact
  original snow motion is not specified in enough detail to copy.
- Eyes are found only as a mirrored pair of solid blobs in a clean drawing.
  A single eye, eyes at different heights or eyes drawn as lines are not
  found; this matches the book's stated tier 0 limits.
- `sheet.json` carries `"swinging_part": "none"` when no part qualifies (seen at
  size 16); the motion then runs without a raised part.
- The package writes only under `engines/art/` and `out/` demo folders, plus
  `vm-rebuild/STATUS-task4.md`. It did not touch other workers' files.

## How to run everything again

```
cd D:/AI Agent Automations/Shared/projects/arananet/alignerr/vm-rebuild
python3 -m engines.art examples --out engines/art/examples
python3 -m engines.art all engines/art/examples/ghost.png --out out/ghost --seed 8
python3 -m engines.art all engines/art/examples/ghost_rough.png --out out/ghost_rough --seed 8
python3 -m engines.art all engines/art/examples/knight.png --out out/knight --seed 8
python3 -m engines.art verify out/ghost
python3 -m pytest -q engines/art/tests/test_art_engine.py
```
