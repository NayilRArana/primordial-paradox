# The art engine: runbook for this rebuild

Tier 0 only. Python 3, numpy and Pillow. No model, no network, no fonts file,
no ffmpeg. Every run is deterministic for a given input, seed, size and the
same Pillow and numpy versions.

Run every command from the project folder (the folder that holds `engines/`).

## One command

    python -m engines.art all engines/art/examples/ghost.png --out out/ghost --seed 8

That runs five stages in order and prints one line per stage:

    lines ok, 2 outputs
    concept ok, 4 outputs
    sprites ok, 4 outputs
    animation ok, 2 outputs
    video ok, 2 outputs
    manifest out\ghost\manifest.json

The three example drawings are in `engines/art/examples/`: `ghost.png`,
`knight.png`, `ghost_rough.png` (the rough one has breaks, specks and uneven
light). Redraw them with:

    python -m engines.art examples --out engines/art/examples

## One stage at a time

Each stage reads what the stage before it wrote, so any stage can be run again
on its own. All stages take `--in FILE`, `--out DIR`, `--seed N`, `--size N`
(16 to 128 in steps of 8, default 48) and `--tier N`.

    python -m engines.art lines --in engines/art/examples/ghost.png --out out/ghost --seed 8
    python -m engines.art concept --in out/ghost/lines.png --out out/ghost --seed 8
    python -m engines.art sprites --in out/ghost/concept.json --out out/ghost --seed 8
    python -m engines.art animation --in out/ghost/sprite.json --out out/ghost --seed 8
    python -m engines.art video --in out/ghost/sheet.json --out out/ghost --seed 8

`lines` also accepts the drawing as a positional word after the stage name.
A single stage updates `manifest.json` and leaves the other stage entries alone.

## Check a run

    python -m engines.art verify out/ghost
    python -m engines.art stages check out/ghost

`verify` reads `manifest.json` and compares the SHA-256 of every listed output.
It prints `every output matches its hash` and exits 0, or prints `MISSING
name` or `MISMATCH name`, a count, and exits 1. It checks outputs, not inputs.
`stages check DIR` (also `check DIR`) checks every stage entry's outputs as
well as the merged list, prints `every file matches the manifest` and
`every output matches its hash`, and has the same exit codes.

## What the seed changes

The seed is handed to every stage and recorded in `manifest.json`. Lines
ignores it. Concept turns the order of schemes that measure equally well, so
some seeds give the same colours. Sprites turns the order of line weights
that measure the same. Animation picks the wait before a blink (1200 to 2400
in steps of 120) and the hop height. Video moves the snow.

## Stages

### 1. lines

Input: any drawing Pillow opens: dark lines on light paper, one creature seen
from the front. Modes 1, L, LA, P, RGB, RGBA and CMYK are read; 16 bit grey is
scaled to 8 bit; a phone photo is turned the way its EXIF tag says. Other
modes are refused.

- Flatten see-through pixels on white, make grey, divide out the paper tone
  taken from the picture border.
- Threshold between 88 and 215 with Otsu's method.
- Drop ink pieces under 8 pixels (specks). If the picture came out white on
  black it is flipped first.
- Measure the line width from ink area over skeleton length.
- Crop to the ink, scale to fit a 440 pixel box and centre it on a 448 by 448
  white square.
- Candidate gaps 0, 8, 16, 24, 32, 48 pixels. For each, broken line ends
  within the gap are joined: facing ends by a straight stroke, and a long
  loose end casts a fan of rays up to half the gap plus the line width.
- Keep candidate gaps whose closed area is within 3 percent of the best, then
  pick the smallest one with the most closed areas (24 pixels or more).
- Write `lines.png` (448 square, black on white) and `lines.json` (size,
  source_size, gap_bridged, line_width, closed_areas, specks_removed, ends_left,
  warnings, thresholds, and one row per candidate gap). Warnings say when
  loose ends remain, when no area closed, or when the closed area is under
  twice the ink.

### 2. concept

Input: `lines.png`; also reads `lines.json` beside it for the line width.

- Find closed areas of white inside ink, at least 24 pixels, in reading order.
  Over 255 areas stops with a message. 24 keeps the small eye glints.
- Find solid blobs: fill holes under 600 pixels, close and open by the line
  width, keep shapes under 160 pixels across filling over 55 percent of their
  box.
- Mirror pairs: two areas (or blobs) of similar area, same height, mirrored
  about the middle x of the largest area. Pairs share one colour.
- Highlights: areas under 66 pixels inside a blob box. Face: a non-highlight
  area with over 100 pixels inside the box of a paired blob, grown 8 pixels.
- Try the eight fixed schemes (holly, tin, frost, berry, cocoa, mint, ember,
  plum), each four colours plus black. Cost: neighbouring area pairs whose
  colours are within 30 brightness and under 200 RGB distance, plus 16 if the
  body colour is dark (brightness under 100). Highlights take the lightest
  colour, the largest area colour 1, faces a colour above 156 brightness when
  one fits, other areas the colour with fewest neighbours already in that
  colour. Ties go by usage count, colour number and the seed.
- Write `colored.png` (448 RGBA, black ink, four scheme colours, see-through
  background), `parts.png` (0 background, 255 ink, 1..N area numbers),
  `concept.png` (766 by 480 board of the eight schemes, the chosen one boxed)
  and `concept.json` (scheme, colours, regions, blobs, eyes, pairs, costs;
  the eight per-scheme costs are listed too). The concept thumbnails are
  resized NEAREST so each scheme keeps its four exact colours.

### 3. sprites

Input: `concept.json`; also reads `colored.png` and `parts.png` beside it.

- Scale the drawing to fit the sprite size (48 by default) with a one pixel
  border, centred, bottom row size - 2.
- Three line weights: thin 0.45, medium 0.30, bold 0.18 of ink coverage.
  Draw black where ink covers that share, blacken opaque pixels touching
  see-through, draw the two eyes as black ellipses from the blob pair, with a
  lightest-colour glint at the eye's top left.
- Limit colours to black plus four. Pick two allowed sets of two colours from
  the four, then a tile offset of 0 to 7 so every 8 by 8 tile keeps to one of
  the two sets (black always allowed). Choose the pair of sets and offset
  with the least colour distance summed over tiles.
- Measure: 2 for each lost area per stroke, 25 for each unit of black share
  above 0.36, 5 for each extra black piece beyond one. The seed turns a tie
  between line weights.
- Eyes: the first mirrored blob pair in the upper 75 percent. If none is
  found, `eyes` is empty and `eyes_found` is false.
- Swinging part: the largest area whose mean x is more than a fifth of the
  width from the middle, grown one pixel into black lines and kept only when
  the piece is over 8 pixels; otherwise `"none"`.
- Cut row: two pixels under the eyes, or 0.6 of the size, within size - 6.
- Write `sprite.png` (RGBA), `sprite_parts.png` (L), `sprite.json` and
  `sprite_sheet.png` (the sprite at 8 times beside its black silhouette, named
  `sprite x8` and `silhouette` on the 7c7c7c sheet board).

### 4. animation

Input: `sprite.json`; also reads `sprite.png` and `sprite_parts.png`.

Thirteen frames in one row, each frame size + 16 square (64 by 64 at size 48),
sprite at 8 pixels in from the left and top:

- idle 2 (second one squashed one row at the cut row), 480 ms each, loops
- bob 4 (idle, lifted by the hop, lifted one more, lifted by the hop), 140 ms
  each, loops
- blink 2 (idle, eyes shut as a line with the oval filled to the lightest
  colour), wait then 130 ms, once
- windup 3 (lean toward the body by 1, 2 and 3 pixels, the part raised on the
  last two, the last also lifted 1), 160, 420, 220 ms, once
- hurt 2 (lean away by 3 with the part raised, then by 4 with crossed eyes),
  90, 330 ms, once

The lean moves each row sideways by round(far * (foot_y - y) / (foot_y -
top_y)). The hop is 1, 2 or 3 pixels, all fit under the 8 empty rows; the seed
picks. Every frame is put back through the sprite's tile rule so the palette
does not grow. Write `sheet.png` (13 frames, RGBA) and `sheet.json` (frame_w,
frame_h, frames, foot, colours, sets, tile_offset, swinging_part, eyes_found,
moves with frames, ms and loop, wait_ms, bounce, seed).

### 5. video

Input: `sheet.json`; also reads `sheet.png`.

- Canvas 256 by 243 pixels (32 by 30.375 tiles), drawn at double size, so the
  GIF is 512 by 486.
- Sky: navy 084058, indigo 0808bc, violet 4428bc or black 000000. Cost 16 if
  the sky's brightness is within 90 of the body colour (colour 1), plus 1 for
  black; the seed turns a tie.
- Ground: a4e4fc from row 212, fcfcfc from row 232. The sprite's foot lands on
  row 224 at the foot x of each picture.
- 70 snow dots drawn from random.Random(seed): x in 0..255, y in 0..242,
  speed 1 or 2. Each picture a dot falls speed rows and shifts one column
  every 6 pictures. Speeds 1 are bcbcbc, speed 2 fcfcfc.
- Script (move, times, x from, x to): bob 5 from 64 to 112, idle 2, blink 1,
  windup 1, idle 1, hurt 1, idle 1, bob 5 from 112 to 192, all standing at
  x 112 except the two bob rows. Each frame shows for max(1, round(ms / 86))
  pictures; blink waits are cut to 480 ms at most.
- The move name is drawn in small 3 by 5 black pixel letters at (8, 228).
- One palette for every frame, sorted, at most 255 colours. Duration is 86 ms
  a picture; GIF stores whole centiseconds, so the file reads back 80 ms while
  `video.json` records 86 (`milliseconds`) and 80 (`stored_ms`), read back
  from the saved GIF along with its 151 frames.
- Write `video.gif` (loops forever) and `video.json` (width, height,
  milliseconds, stored_ms, frames, total_ms, sky, sky_name, snow_dots,
  palette_colours, moves, seed).

## Rules

- A run never writes over its own input. If the input sits in `--out` under a
  name the run would write (`lines.png`, `sheet.png`, `manifest.json` and so
  on), it stops and says so before writing.
- `manifest.json` in the output folder has one entry per stage: the seed, the
  tier, the exact command as a list of words, inputs and outputs with SHA-256,
  the choices with pick, command, why and options, warnings. Top level repeats
  seed, tier, size and merges every output.
- `answers.json` is `{}` at tier 0. `--answers FILE` at tier 0 stops the run;
  a missing or non-JSON file stops it too. Tiers 1 to 3 are not in this
  rebuild: `--tier 1`, 2 or 3 prints a message and exits 2 before running.
- `--size` must be 16 to 128 in steps of 8, else exit 2.

## Tests

    python -m pytest -q engines/art/tests/test_art_engine.py

## Known limits

- Free code only: no model is called, so choices are forced or tie-broken by
  the seed. A gap or eye pair can still be missed and the run will not say so
  beyond its warnings.
- No walk cycle, no legs, no turning, no side view. The engine colours and
  moves what was drawn; it cannot invent or redraw a design.
- Thresholds, weights, timing and the eight colour schemes were built from
  the OCR runbook and the engine spec, not from the original source. Hashes
  will not match the book's recorded prefixes.
