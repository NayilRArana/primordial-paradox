# ART-B-PERCY-MEN-2-3 2026-11-02: Percy's other two men, hand written so the white is the body

Card `t_f0cb84db` (AUTO-SPRITE-NEXT). Queue rows `cand_r18_percy_man_2` and `cand_r18_percy_man_3` in
`data/sprite_redraw_queue.json`, "Percy's second man" and "Percy's third man, over world stander, 16 x 24 cell",
scene `southampton`, both marked done by this card with their before and after numbers pasted back into the rows.

## 1. Why these rows, and not the ones above them

The highest priority rows that are not done are still `spr_title_konrad` and `spr_title_zander` (P1), and both carry a
`ground_measurement` block from card `t_b15e9c7a`: the car's glass pane at x 11 to 25, rows 8 to 15 holds `$0C` on
103 px and `$20` on 14 px, so no entry of the title's four sprite palettes separates from both ends of that pane. That
is `knowledge/PALETTE-RULINGS-2026-10-25.md` section 2 and it is gamedev's question, already posted in both rows.
`hadrian_ow_v2`, `cand_r18_kronos_ow` and `cand_r18_zeus_ow_walk` hit the same wall on the ship deck plate, and
`cand_r18_percy_ow` carries its own reading question. The next two rows a drawing can settle are these, because their
blocker is a drawing defect and not an arithmetic one, and card `t_7ca361fb` had already settled the first man of the
same crew the same way.

## 2. What was wrong, measured

Both sheets in the tree were the parametric style B body from card `t_3dfd69d1`, 16 x 24, three entries of the white
uniform triple `$02 $12 $30`, and in both the BLUE `$12` was the largest fill that is not the darkest entry, so the tool
read the body as the blue:

| row | sheet at git HEAD | drawn | navy | blue | white | body read |
|---|---|---|---|---|---|---|
| man 2 | `game/sprites_src/chars/percy_man_2_ow24.png`, sha256 `0a05c37f97bea954bb6d4b9ded83ded4070f4bdefe6dcd26aa01881ec475748d` | 263 | 123 px, 46.8 pct | 87 px, 33.1 pct | 53 px, 20.2 pct | `$12`, row 1 |
| man 3 | `game/sprites_src/chars/percy_man_3_ow24.png`, sha256 `4d67cf7928e753539915f19e3e45de7a749cedbe4d4da19ead54fccaa209bb8a` | 227 | 107 px, 47.1 pct | 64 px, 28.2 pct | 56 px, 24.7 pct | `$12`, row 1 |

On the ground the project judges a southampton figure on (`output/southampton_sample_frame.png`, placement 128,104,
the ground entries under the cell are `$00` paving and `$0F`), a `$12` body is 1 luminance row from the `$00` paving at
1.34:1, and RULE 0 point 2 wants 2 rows or 3.0:1. Both sheets therefore failed `palette_synergy` with one failing pair:

    FAIL body_ground  body $12 (row 1) and ground $00 (row 0) are 1 luminance row(s) apart at 1.34:1,
                      and RULE 0 point 2 wants 2 rows or 3.0:1

The shipped 16 x 16 sheet of this same crew reads the other way round: `game/sprites_src/chars/percy_ow_v2.png` is
navy 908, white 486, blue 138, so the game the player sees already draws these men with the white as the body and the
blue as the mark. The redraw changes the drawing, not the palette: no entry was added, none was moved, and no scene
palette was touched.

## 3. The drawings

Two new hand authored grids in `tools/art/make_characters_v2.py`, both 16 by 24, codes `k` navy ink (also the outline
pass), `l` white jumper, `m` blue shade, `.` clear, one `Grid.outline()` pass each:

- `PERCY_MAN_2_DOWN`, the broad one. A tarpaulin hat whose brim runs 12 pixels wide against the cap's 10, shoulders
  twelve pixels across, 121 white pixels against the first man's 98, and a cutlass held at his right side in columns 13
  and 14.
- `PERCY_MAN_3_DOWN`, the thin one, two pixel legs against the first man's three, and the only man in the crew carrying
  a polearm: a boarding pike whose shaft runs down column 14 with a two pixel head beside his head, the same place
  Percy's trident sits, so the crew carries one polearm and two cutlasses.

Both are dispatched by the spec's `grid` key on the down view, the same way `PERCY_MAN_1_DOWN` and `OLD_MAN_DOWN` are,
and both are drawn again as their own labelled bands on `output/sprites_v2_sheet.png` by the full build.

One number to read carefully: the measured "head" width of the third man is 15, because the measurement band (rows 1
to 8) also carries the pike's head in column 14. The figure's own head is 10 columns before the outline. That is
recorded in the row's `after.silhouette_width.note` so a later reader does not mistake the pike for a wide head.

## 4. The numbers

| reading | man 2 before | man 2 after | man 3 before | man 3 after |
|---|---|---|---|---|
| file | same path, parametric body | same path, `PERCY_MAN_2_DOWN` | same path, parametric body | same path, `PERCY_MAN_3_DOWN` |
| entries | navy 123, blue 87, white 53 of 263 drawn | white 121, navy 112, blue 35 of 268 drawn | navy 107, blue 64, white 56 of 227 drawn | navy 133, white 98, blue 46 of 277 drawn |
| body the tool reads | `$12` blue, row 1 | `$30` white, row 3 | `$12` blue, row 1 | `$30` white, row 3 |
| worst 8x8 tile | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| ink share | 46.8 pct | 41.8 pct | 47.1 pct | 48.0 pct |
| light direction | not measured on that sheet | 7 ok, 0 wrong | not measured on that sheet | 6 ok, 0 wrong |
| orphans, leaks, dither | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| `nes_check.py --type sprite` | PASS | PASS, 16x24, 6 tiles, 3 colours, 0 off palette | PASS | PASS, 16x24, 6 tiles, 3 colours, 0 off palette |
| `palette_synergy.py` | FAIL, 1 failing pair (`body_ground`) | PASS, 0 failing pairs, body `$30` row 3, palettes that fit [3] | FAIL, 1 failing pair (`body_ground`) | PASS, 0 failing pairs, body `$30` row 3, palettes that fit [3] |
| sha256 | `0a05c37f97bea954bb6d4b9ded83ded4070f4bdefe6dcd26aa01881ec475748d` | `d10210e6919a5b73d063f2cdaf95f10774aa4f565b97f23f80adfaee2019cb3b` | `4d67cf7928e753539915f19e3e45de7a749cedbe4d4da19ead54fccaa209bb8a` | `d66fab0427341df9cc2b475604253d976cb02ab877842df26aeb131a14a397f2` |

The `[3]` is `southampton sp3` = `$02 $12 $30`, the row's own uniform triple and a real sprite row of the scene, so
`set_member` and `palette_count` are silent and the only rule left to decide each row was the body pair.

On the contact sheets: `output/sprites_v2_sheet.png` is 640 x 2336, with PERCY MAN 1 at (32, 1800), PERCY MAN 2 at
(32, 1992) and PERCY MAN 3 at (32, 2184). `output/style_b_figures_sheet.png` is 640 x 1376, with PERCY MAN 2 at
(32, 840) and PERCY MAN 3 at (32, 1032). Each position was found by a pixel search for the exact 4x upscale of the
strip composited on the sheet's own black backdrop, not by eye.

## 5. What is not done, and whose it is

`cand_r18_percy_ow` (Lt. Percy himself) is untouched and still `queued_by_eye`: its body failure is the arithmetic of
the white blob rule on a paving above 0.25 luminance, recorded in its own note, and this card does not answer it.

The crew question on the first man's row, **Q: do three men of one watch read as three people?**, can now be answered
from three drawings rather than one, and it is still gamedev's to answer. This card records what the three drawings
are: a cutlass and a cap, a hat brim and a cutlass, a pike and thin legs. It does not rule on whether that is enough.

## 6. Checks run

- `python tools/art/make_characters_v2.py --only-style-b`: the eight style B figures, the two men at worst tile 3 of 3,
  ink 41.8 and 48.0 percent, light 7 ok and 0 wrong and 6 ok and 0 wrong, orphans 0, leaks 0, dither 0.
- `python tools/art/make_characters_v2.py`: the full build, which rewrites `output/sprites_v2_sheet.png` with the two
  new bands and the report `output/_sprite_v2_report.json`.
- `python tools/nes_check.py game/sprites_src/chars/percy_man_2_ow24.png --type sprite` and the same command on
  `percy_man_3_ow24.png`: PASS on both, 16x24, 6 tiles, 3 colours, 0 off palette pixels.
- `python tools/palette_synergy.py --scene southampton --background output/southampton_sample_frame.png --sprite
  game/sprites_src/chars/percy_man_2_ow24.png --frame-w 16 --frame-h 24 --at 128,104` (and the same for man 3): PASS,
  0 failing pairs. The same command on the two files from git HEAD gives FAIL, 1 failing pair each, which is the before
  column of section 4. The JSON of both passing runs is kept at `output/_synergy_percy_man_2.json` and
  `output/_synergy_percy_man_3.json`.
- On Pine, through `pine_offload.py --cmd`: both `nes_check` and both `palette_synergy` runs returned PASS with exit 0
  (`data/results/offload-man23-0.json` in the Pine lane), and `python -m pytest tests/test_make_characters_v2.py -q`
  returned 12 passed in 0.44 s (`offload-man2test-0.json`), so the committed sheets are the generator's own output.

No game window was opened, no other game's art was read, and no key or login file was opened for this card.
