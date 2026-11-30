# ART-B-PERCY-MAN-1 2026-11-02: the first of Percy's men, hand written so the white is the body

Card `t_7ca361fb` (AUTO-SPRITE-NEXT). Queue row `cand_r18_percy_man_1` in `data/sprite_redraw_queue.json`,
"Percy's first man, over world stander, 16 x 24 cell", scene `southampton`, marked done by this card with its before
and after numbers pasted back into the row.

## 1. Why this row, and not the ones above it

The highest priority rows that are not done are still `spr_title_konrad` and `spr_title_zander` (P1), and this card
re-read rather than re-measured them: both carry a `ground_measurement` block from card `t_b15e9c7a` showing the car's
glass pane at x 11 to 25, rows 8 to 15 holds `$0C` on 103 px and `$20` on 14 px, so no entry of the title's four
sprite palettes separates from both ends of that pane. That is `knowledge/PALETTE-RULINGS-2026-10-25.md` section 2 and
it is gamedev's question, already posted in both rows. `hadrian_ow_v2`, `cand_r18_kronos_ow` and `cand_r18_zeus_ow_walk`
are the same shape of wall on the ship deck plate (their own `q_for_gamedev` entries). The next row a drawing can
settle is this one, and its blocker is a drawing defect and not an arithmetic one.

## 2. What was wrong, measured

The sheet in the tree was `game/sprites_src/chars/percy_man_1_ow24.png` from card `t_3dfd69d1`, 16 x 24, three
entries of the white uniform triple `$02 $12 $30`, and 209 drawn pixels: navy 103, blue 62, white 44. The tool reads
the body as the largest fill that is not the darkest entry, so the body was the BLUE `$12`, and on the ground the
project judges a southampton figure on (`output/southampton_sample_frame.png` at 128,104) that pair fails:

    FAIL body_ground  body $12 (row 1) and ground $00 (row 0) are 1 luminance row(s) apart at 1.34:1,
                      and RULE 0 point 2 wants 2 rows or 3.0:1

So the defect is not the drawing's silhouette, its outline or its colour count. It is which of the three entries the
figure is mostly made of.

The shipped 16 x 16 sheet of the same man settles the reading: `game/sprites_src/chars/percy_ow_v2.png` is 128 x 16
and its pixels are navy 908, white 486, blue 138, so the game the player sees already draws this crew with the white
as the body and the blue as the mark. The redraw therefore changes the drawing, not the palette: no entry was added,
none was moved, and no scene palette was touched.

## 3. The drawing

`PERCY_MAN_1_DOWN` in `tools/art/make_characters_v2.py`, 16 by 24 hand written rows with the codes `k` navy ink, `l`
white jumper, `m` blue shade, `.` clear, then one `Grid.outline()` pass in the ink so no drawn pixel reaches the cell
border without a line. He is the narrow man of the three: a cap with an ink band, two pixel eyes, a white jumper with
the shade on the outer edge of each mass, a belt, thin trousers, boots, and a cutlass held in his right hand, which is
the weapon the card asks to see.

One correction the checks forced, and it is worth recording: the first draft had a BLUE cap band above a white brow,
and `_light_direction` counted 8 wrong because direction B lights from the top left, so a mid tone ABOVE a light one
is a backwards shade. The band moved to ink and the count went to 6 ok and 0 wrong.

## 4. The numbers

| reading | before | after |
|---|---|---|
| file | `game/sprites_src/chars/percy_man_1_ow24.png`, geometric body | same path, hand authored grid |
| entries | navy 103, blue 62, white 44 of 209 drawn | navy 120, white 98, blue 44 of 262 drawn |
| body the tool reads | `$12` blue, row 1 | `$30` white, row 3 |
| worst 8x8 tile | 3 of 3 | 3 of 3 |
| ink share | 46.8 percent (parametric) | 45.8 percent |
| light direction | not measured on that sheet | 6 ok, 0 wrong |
| orphans, leaks, dither | 0, 0, 0 | 0, 0, 0 |
| `nes_check.py --type sprite` | PASS | PASS, 16x24, 6 tiles, 3 colours, 0 off palette |
| `palette_synergy.py` | FAIL, 1 failing pair (`body_ground`) | PASS, 0 failing pairs, body `$30` row 3, palettes that fit [3] |
| contact sheet | not on it | `output/sprites_v2_sheet.png` 640 x 1952, band at (32, 1800); `output/style_b_figures_sheet.png` 640 x 1376, band at (32, 648) |

The `[3]` is `southampton sp3` = `$02 $12 $30`, which is the row's own uniform triple and a real sprite row of the
scene, so `set_member` and `palette_count` are silent and the only rule left to decide the row was the body pair.

## 5. What is not done, and whose it is

Two rows of the same crew stay `queued_by_eye`: `cand_r18_percy_man_2` and `cand_r18_percy_man_3` carry the same
parametric body and therefore the same `$12` body failure, and this card drew one row. Their fix is the same redraw,
not a new question.

The row's own question for gamedev stands and this card does not answer it for the whole crew: **Q: do three men of
one watch read as three people?** One man is drawn here and the other two are not, so the question cannot be settled
from this card's evidence.

`cand_r18_percy_ow` is untouched. Its `measured_2026_10_30` block already asked gamedev which of three readings the
crew's body entry should take, and this card's result is one measured answer to that question rather than a ruling on
it: with the white as the largest fill on the row's own triple, a 16 x 24 sailor passes `palette_synergy` on the
judged ground with 0 failing pairs.

## 6. Checks run

- `python tools/art/make_characters_v2.py --only-style-b`: the eight style B figures, this one at worst tile 3 of 3,
  ink 45.8 percent, light 6 ok and 0 wrong, orphans 0, leaks 0, dither 0.
- `python tools/art/make_characters_v2.py`: the full build, which rewrites `output/sprites_v2_sheet.png` with the
  PERCY MAN 1 band and the report `output/_sprite_v2_report.json`.
- `python tools/nes_check.py game/sprites_src/chars/percy_man_1_ow24.png --type sprite`: PASS.
- `python tools/palette_synergy.py --scene southampton --background output/southampton_sample_frame.png --sprite
  game/sprites_src/chars/percy_man_1_ow24.png --frame-w 16 --frame-h 24 --at 128,104`: PASS, 0 failing pairs. The same
  command on the file from git HEAD gives FAIL, 1 failing pair, which is the before column of section 4.
- `python -m pytest tests/test_make_characters_v2.py -q`: 12 passed, so the committed sheets are the generator's own
  output.
- A pixel search for the exact 4x upscale of the strip found it on both contact sheets, at the coordinates in
  section 4.

No game window was opened, no other game's art was read, and no key or login file was opened for this card.
