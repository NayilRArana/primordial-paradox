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
| `engines/art/cli.py` | 298 | argparse CLI, `all`, five single stages, `verify`, `stages check`, `check`, `examples`, manifest, refusal rules |
| `engines/art/common.py` | 372 | palette numbers, Otsu, connected labels, grow/shrink, Zhang-Suen thin, sheet board, text, size parser |
| `engines/art/lines.py` | 462 | stage 1: clean drawing, bridge breaks, `lines.png` and `lines.json` |
| `engines/art/concept.py` | 456 | stage 2: closed areas, blobs, pairs, highlights, eight schemes, `colored.png`, `parts.png`, `concept.png`, `concept.json` |
| `engines/art/sprites.py` | 360 | stage 3: sprite, three line weights, tile rule, eyes, swinging part, `sprite.png`, `sprite_parts.png`, `sprite_sheet.png`, `sprite.json` |
| `engines/art/animation.py` | 325 | stage 4: 13 frames, five moves with timing and loop flags, `sheet.png`, `sheet.json` |
| `engines/art/video.py` | 240 | stage 5: 512 by 486 animated GIF with sky, snow, ground, labels, `video.gif`, `video.json` |
| `engines/art/examples/draw_examples.py` | 225 | draws `ghost.png`, `knight.png`, `ghost_rough.png` |
| `engines/art/tests/test_art_engine.py` | 545 | 25 pytest tests |
| `engines/art/RUNBOOK.md` | 223 | per stage rules for the user |
| `engines/art/REPORT.md` | this file | results and gaps |

Example pictures (drawn by code, committed as PNGs), first 16 SHA-256 characters:
`engines/art/examples/ghost.png` 10,628 bytes `df04b467cdc44431`,
`knight.png` 8,890 bytes `6e8682bd8532eecf`,
`ghost_rough.png` 19,786 bytes `e70f7a4a9139e1dc`, all 512 by 512.

## Parity pass in this revision

All changes are inside `engines/art/`.

- lines: closed areas now count at 24 pixels or more, as RUNBOOK says (was 64).
  This makes `lines.json` agree with the concept stage: ghost 5 closed areas,
  ghost_rough 5, knight 11. The loose-end ray fan now reaches half the gap plus
  the line width with no 16 pixel cap. `lines.json` adds a `thresholds` object
  (`low` 88, `high` 215, `value`) beside `threshold`; source size, candidate
  rows, specks, ends_left and warnings are present as listed.
- concept: dark-body penalty is 16 (was 10). The concept sheet thumbnails are
  resized NEAREST so each of the eight schemes keeps its exact four colours
  (the previous LANCZOS sheet had 5,030 blended colours; now only the scheme
  colours and antialiased labels remain). `concept.json` now carries top-level
  `pairs` and `costs` (all eight scheme costs), beside scheme, colours,
  regions, blobs, eyes and tied_schemes. The board stays 766 by 480 with the
  chosen scheme boxed.
- sprites: vertical placement now satisfies "bottom row size - 2" with a one
  pixel border (was one row higher). Eyes come only from the first mirrored
  blob pair in the upper 75 percent, as RUNBOOK says. The sprite sheet uses
  the documented `common.sheet` layout: 7c7c7c paper, NEAREST 8x scaling,
  8 pixel inset, board height tallest plus 24 (792 by 408 at size 48), names
  `sprite x8` and `silhouette` in black at (x, picture height + 10).
- animation: blink wait now spans 1200 to 2400 ms inclusive in steps of 120
  (was exclusive of 2400); seed 8 still gives 1560 ms. Frame timings are
  idle [480, 480] loop, bob [140, 140, 140, 140] loop, blink [1560, 130]
  once, windup [160, 420, 220] once, hurt [90, 330] once; 13 frames, 64 by 64
  each, one row 832 by 64, foot [32, 56].
- video: `video.json` now reads `stored_ms` and `frames` back from the saved
  GIF instead of hard-coding them; the real values are 80 ms stored per
  picture (86 ms requested) and 151 frames, `total_ms` 12,986.
- CLI: added `python -m engines.art stages check DIR` (also
  `python -m engines.art check DIR`). It checks every stage entry's outputs as
  well as the merged output list against `manifest.json`, prints
  `every file matches the manifest` and `every output matches its hash`, and
  exits 1 on MISSING or MISMATCH. `verify DIR` is unchanged.

## Commands run and real results

Environment: Python 3.14.7, Pillow 13.0.0, numpy 2.5.3, pytest 9.1.1, Windows 11, git bash.
All commands from `D:/AI Agent Automations/Shared/projects/arananet/alignerr/vm-rebuild`.

### Tests

```
python3 -m pytest -q engines/art/tests/test_art_engine.py
.........................                                                [100%]
25 passed in 52.37s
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

### Full runs on the three examples, seed 8

| Run | Command | Time | Outputs | verify | stages check |
| --- | --- | ---: | ---: | --- | --- |
| ghost | `python3 -m engines.art all engines/art/examples/ghost.png --out out/ghost --seed 8` | 4,403 ms | 14 | `every output matches its hash` | `every file matches the manifest` / `every output matches its hash` |
| ghost_rough | `python3 -m engines.art all engines/art/examples/ghost_rough.png --out out/ghost_rough --seed 8` | 4,769 ms | 14 | same | same |
| knight | `python3 -m engines.art all engines/art/examples/knight.png --out out/knight --seed 8` | 4,682 ms | 14 | same | same |

All exit 0. Each folder holds 14 outputs plus `manifest.json` and `answers.json`
(`{}`, 4 bytes). A second run of ghost into a fresh folder matched all 14 output
hashes and the manifest outputs; a tampered copy makes `stages check` print
`MISMATCH sprite.png` and `1 of 14 outputs do not match`, exit 1.

### Output sizes and SHA-256, ghost

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `lines.png` | 3,201 | `a2016be8c2334512362232d9f22c209e76470896d1646a0b2d6526f223e9dec0` |
| `lines.json` | 1,035 | `880fcb256f7a4c98d0143585e447a609befce5a23af5c23592bd7f6327d8c343` |
| `colored.png` | 4,458 | `d7df433e7f048f9482a50c49f97dae10d2c99df6cc64dc4aa4f0c758e7cf0187` |
| `parts.png` | 3,131 | `e9e27da197fd7bc4f301f09d1739a6538db95837af07a81ab40fcfe30126648c` |
| `concept.png` | 12,425 | `e81de472864197061b806d754b92a0e6b4b9118542369e93b7b4d674b932453a` |
| `concept.json` | 5,036 | `0c2fe840d96abc6d125f266a6f9f6f08c3ff44717dacdee891f429c249a06a47` |
| `sprite.png` | 404 | `9fad9104e0bda0694268cc79024e6429e634abd5fb91a4dcef1d177eaa3117d9` |
| `sprite_parts.png` | 302 | `d3bb8273447d283ad524e6b4a5d9648e83c48f80e2655618d215a46bcf464c87` |
| `sprite_sheet.png` | 3,696 | `6764c8fd1a21857580142609c6848b03bb69ede786a6d864427bbaf83877c6b1` |
| `sprite.json` | 1,274 | `6c5f1e64358fc3a28624391fad48b4fb7d34e9ff01fcbed372c954a37bbd0c07` |
| `sheet.png` | 2,106 | `55fcb49ea8c896ef13fc90aadea465a58167a95483e4fb16c69652f7a9d39e38` |
| `sheet.json` | 1,793 | `b02843f79fba134a55d9801f22be3e334789f04dce1ce975a15b657821dd0f0d` |
| `video.gif` | 412,179 | `f23464082ab893196347706438b325674da33ebff8d174f31403c27be9d52622` |
| `video.json` | 1,069 | `4f2c7ccb4b351400c4299db63c2294864b2e5a19a567a73fbf78b7087a5be881` |
| `manifest.json` | 9,446 | `fc9d0a0f29d9d34f25339c1828489eb9c437a9bbfbea31821aa55a0c02970f26` |
| `answers.json` | 4 | `e3566b3a06430868d71e9287dfd6c6c520a3da027aabea01951d407ee131dc2f` |

### Output sizes and SHA-256, ghost_rough

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `lines.png` | 3,401 | `0882f32105730f6a738d80e917d4e1875926bcfbfb095051e5f69344eb868b7d` |
| `lines.json` | 1,031 | `912624b0775b1b69842967963985168a732ff0c7547a7eb2a9876b7c7f50a590` |
| `colored.png` | 4,598 | `8288545e29e63e977079aeca2b33361b998b1ca6420c0648e2044cd837c900bf` |
| `parts.png` | 3,359 | `78e45deb6cd571978b2fa6d79b1a460ac784373ae8f4292b3468ab73b0c746ca` |
| `concept.png` | 12,844 | `9d001bc309f67bbefda5b6941124df580db15bd7f1e7f8564926cce7399a7459` |
| `concept.json` | 5,036 | `7b0af86f0d50680406a34c2e171f6a06821aec1330addc3cb7db838f2e4f13e7` |
| `sprite.png` | 395 | `f88bc13b0b59f6d69ffa9e3be19f8cce205eb451bcd1208fda6d8e6b3b1f4995` |
| `sprite_parts.png` | 297 | `9b4a72742fdcc4f1f78e09892eaf0df6674a0915bc78ba5f3dfadcde2118799f` |
| `sprite_sheet.png` | 3,681 | `8c15650a2af265b6e96c9b48295b4cf52ae2a362a663fd3818d033d65559a06d` |
| `sprite.json` | 1,276 | `5a472bd631cb4f8dbc6336e2baafd40490bdce3eb12e207b7c7c38c757f0b3bf` |
| `sheet.png` | 2,041 | `ad9cbab9729b4f3288aa3d21e886368cac60199886f3640330b7b2bb3fe4226f` |
| `sheet.json` | 1,793 | `d178131d532912c0d6ca7d350a93ea8bab8fba47824f9dc22f52887880b3b41a` |
| `video.gif` | 394,974 | `e5399b1afe12a163d7ca431195ba1578d0f08172942a2872bf3b507ea34e1827` |
| `video.json` | 1,069 | `4f2c7ccb4b351400c4299db63c2294864b2e5a19a567a73fbf78b7087a5be881` |
| `manifest.json` | 9,622 | `c4da03ac02405e437db47f23e5704295e55ca7eeaade092989ce8838b61cc060` |
| `answers.json` | 4 | `e3566b3a06430868d71e9287dfd6c6c520a3da027aabea01951d407ee131dc2f` |

### Output sizes and SHA-256, knight

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `lines.png` | 2,717 | `a28caeda5acea4467d878871e3c58554b4722815c04f4c66ce033418cde2d27d` |
| `lines.json` | 1,035 | `665e4afc560bc02e1af361d8e836dccbbdad69f8a5e0d665e71a4593d83126bb` |
| `colored.png` | 3,896 | `922e41029fc3331c7c50f45dad715e2242f18404ac79222846ca50ce15fcdc8b` |
| `parts.png` | 2,777 | `a14baad88fb0e619c9d4bf039b2318c5bf214a3f90fbbb1ae4a194344dcc0a4e` |
| `concept.png` | 10,502 | `99bafece1ccd573c2cd04794e766c719b16f734a5f0117b58ae7fa6029ce19b1` |
| `concept.json` | 6,807 | `02561937f39cbf7ca65cf0b585560bdc3259b3320ef3d44675076ea6c3b8425f` |
| `sprite.png` | 404 | `003a775797977a9ee74f1c9a8aa5f4949e3c4d47d90bcbc96bcffbce3d0f37c0` |
| `sprite_parts.png` | 305 | `cfd43deb9b1f3c11e60c1d2b73b3d7f9905b9fb90b349d7d0ea9dc6081a1a918` |
| `sprite_sheet.png` | 3,666 | `240e33ab32b25e5976ba90210c9262ccca8581df31ffa903f4f1edea911a890a` |
| `sprite.json` | 1,366 | `aded8bd94126ec7d33b7d580e0c0b5bc165fc7e4687fa0db1e64d2ef61ad8448` |
| `sheet.png` | 2,090 | `0ce5b993d68e56a22e4a7b6568a6e8c5cbfa9bf2d55242ae4d5b24db4fda9d9e` |
| `sheet.json` | 1,792 | `5b8c017744d2eced37fdf292eb4e66de16547e5494120c57654fe9b3f5fa6ce0` |
| `video.gif` | 463,956 | `e6ebf13afb1fd288a68a8f126267ac3e5e7f8bec91a0e890a1f9725325629d37` |
| `video.json` | 1,069 | `1c843da9a0ea265f050b1b7da195a58c07c26064167b20a9c0c62ffd2d818b5c` |
| `manifest.json` | 9,371 | `fbedf9059bf46f3e11f455ef6ec9e1f50a0f969e1926195444df15f3b835ed8b` |
| `answers.json` | 4 | `e3566b3a06430868d71e9287dfd6c6c520a3da027aabea01951d407ee131dc2f` |

### Stage figures

| Run | line width | closed areas | gap bridged | specks removed | ends left | threshold | scheme | areas | eyes | region pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| ghost | 11.04 | 5 | 0 | 0 | 2 | 132 | holly | 5 | 1 pair | [2, 3], [4, 5] |
| ghost_rough | 9.58 | 5 | 8 | 232 | 2 | 129 | holly | 5 | 1 pair | [2, 3], [4, 5] |
| knight | 10.30 | 11 | 0 | 0 | 2 | 133 | frost | 11 | 1 pair | [3, 4], [10, 11] |

All three have warnings `["2 loose ends left"]`, line weight `bold` (0.18),
lost areas 0, 13 frames, wait 1560 ms, bounce 3, 13 frames before the video
script, GIF 512 by 486, GIF loop 0, 151 frames, 86 ms requested and 80 ms
stored, total_ms 12,986, sky `084058` navy with cost 0, 70 snow dots.

| Run | pieces | black share | score | eyes boxes | swinging part | cut row | sets | tile offset | GIF palette | GIF bytes |
| --- | ---: | ---: | ---: | --- | --- | ---: | --- | --- | ---: | ---: |
| ghost | 4 | 0.2550 | 15.0 | [18, 22, 20, 26], [27, 22, 29, 26] | 4 side -1 | 28 | [1, 2], [1, 3] | [0, 0] | 6 | 412,179 |
| ghost_rough | 7 | 0.2279 | 30.0 | [17, 23, 19, 27], [26, 23, 28, 27] | 4 side -1 | 29 | [1, 2], [1, 3] | [0, 0] | 6 | 394,974 |
| knight | 3 | 0.4573 | 12.4323 | [14, 12, 16, 14], [22, 12, 24, 14] | 2 side 1 | 16 | [1, 4], [2, 3] | [0, 6] | 7 | 463,956 |

Knight tied schemes are frost, ember and plum; ghost and ghost_rough tie all
eight schemes, seed 8 picks holly. Picture sizes: `lines.png` 448 by 448 L,
`colored.png` 448 by 448 RGBA, `parts.png` 448 by 448 L, `concept.png` 766 by
480 RGB, `sprite.png` 48 by 48 RGBA, `sprite_parts.png` 48 by 48 L,
`sprite_sheet.png` 792 by 408 RGB, `sheet.png` 832 by 64 RGBA, `video.gif`
512 by 486 with 151 frames.

## Gaps against the book

- Tiers 1 to 3 are not built. The CLI refuses `--tier 1`, 2, 3 with exit 2 and
  `--answers` at tier 0 with exit 1. No model package is imported anywhere;
  `anthropic` is not installed or called.
- The engine is a rebuild from the OCR runbook and the engine spec, not a copy
  of the original code. Thresholds and constants were chosen from the wording:
  Otsu bounds 88 and 215, areas at least 24 pixels, candidate gaps 0 to 48,
  line weights 0.45, 0.30, 0.18, blink wait 1200 to 2400 steps 120, hop 1 to 3.
  The original numbers may differ, so output hashes do not match the book's
  recorded prefixes (for example the book records ghost.png
  ff5698f37ba15182 and out/ghost lines.png 17772f2d5f65c423, colored.png
  37b9e55eb58f76ab; this rebuild gives df04b467cdc44431, a2016be8c2334512,
  d7df433e7f048f94).
- The eight colour schemes and their four colours each, the four sky colours
  and the ground and snow colours are typed in from the runbook; the full
  55-colour game palette file was not present.
- A GIF stores whole centiseconds, so the 86 ms picture time becomes 80 ms in
  the file; `video.json` records 86 as `milliseconds`, 80 as `stored_ms`, and
  151 as `frames` by reading the saved GIF back. The sheet timings are rounded
  to pictures by round(ms / 86) with a minimum of 1.
- Snow: 70 dots, speeds 1 and 2; each picture a dot falls speed rows and
  shifts one column every 6 pictures, wrapping modulo 256; speeds 1 are
  bcbcbc and speed 2 is fcfcfc. The exact original snow motion is not
  specified in enough detail to copy beyond the runbook sentence.
- Eyes are found only as a mirrored pair of solid blobs in a clean drawing.
  A single eye, eyes at different heights or eyes drawn as lines are not
  found; this matches the book's stated tier 0 limits.
- `sheet.json` carries `"swinging_part": "none"` when no part qualifies (seen at
  size 16); the motion then runs without a raised part.
- `stages check DIR` and `check DIR` are the stage-wise check spelling modelled
  on the spec's `stages check` command; the art spec's own check command
  `verify DIR` is kept and prints the art wording.
- The package writes only under `engines/art/` and `out/` demo folders. It did
  not touch other workers' files.

## How to run everything again

```
cd D:/AI Agent Automations/Shared/projects/arananet/alignerr/vm-rebuild
python3 -m engines.art examples --out engines/art/examples
python3 -m engines.art all engines/art/examples/ghost.png --out out/ghost --seed 8
python3 -m engines.art all engines/art/examples/ghost_rough.png --out out/ghost_rough --seed 8
python3 -m engines.art all engines/art/examples/knight.png --out out/knight --seed 8
python3 -m engines.art verify out/ghost
python3 -m engines.art stages check out/ghost
python3 -m pytest -q engines/art/tests/test_art_engine.py
```
