# The contact sheet did not carry 13 of the 38 sheets its own queue calls done

Card `t_76987991` AUTO-SPRITE-NEXT, 2026-11-16 Pacific, written by the assistant profile. This page is
the measurement that card took, the seven bands it added, and the six sheets that are still not on the
sheet with the reason each one is not.

## 1. The queue at open

`data/sprite_redraw_queue.json` holds 60 entries: 49 `done`, 11 `retired`, 0 `queued`, 0 `redrawn`,
0 `queued_by_eye`. Nothing is open, so there was no row to redraw and no row to mark done. This is the
ninth card of this name in that position (the eighth, `t_1b461a8d`, recorded the same state this
morning). The card did not invent a row: a row's priority and its palette roles belong to gamedev, and
`queue_reopened_2026_11_12` already records that ruling.

What the card could measure instead is the one line of its own check list that had never been measured:
**the sheet shows it**. `output/sprites_v2_sheet.png` is the review surface seven EYE rounds and every
prior card of this name read, and no card had ever asked whether the rows it calls done are on it.

## 2. Method, so the number can be reproduced

`tools/art/make_title_rows_v2.py` stacks labelled bands by compositing each band image over an opaque
black canvas, so every opaque pixel of a band appears in the sheet unchanged. The measurement is an
exact pixel search: for each sheet a done row names, resize it by NEAREST at scale 1, 2, 3, 4, 6 and 8,
and look for the whole opaque mask in the sheet by exact RGB equality. The search is anchored on the
rarest colour in the template, so the candidate positions are the pixels that could be that anchor,
and every candidate is verified against the full mask. No tolerance anywhere, which means a hit is the
same pixels and not a lookalike.

Two traps, both hit and both fixed before any number was recorded:

- the first pass assumed a band's left edge sat at `8 * the band's own scale`. `contact()` draws every
  band at `8 * its scale argument`, which is 4 for the whole sheet, so the first pass missed every band
  magnified at 1, 2 or 3 (the font, the busts, the cloud, the five enemies, the sign, the star).
- the second pass assumed a sheet sits at a band's left edge. The dialogue busts are three sheets
  side by side in one band, so Percy and Prometheus sit at 128 and 224, not at 32.

The script is `output/_sheet_coverage_t_76987991.py`, its JSON is `output/_sheet_coverage_t_76987991.json`,
and its log is `output/_sheet_coverage_t_76987991.log`. Two companion scripts measure the parts that
search cannot settle: `output/_redraw_vs_shipped_t_76987991.py` (the four redraw bands against the
shipped sheets, section 7) and `output/_styleb_on_sheet_t_76987991.py` (the three style B sheets whose
rows name no path, section 5), each with a `.log` beside it.

## 3. Before: 25 of the 38 sheets were on the sheet

`output/sprites_v2_sheet.png` at 1040 x 8640, 102640 bytes, sha256 `c8640c31...6e246b68c`, written
2026-11-16 12:48 by card `t_3adaf20a`.

Of the 49 done rows, 38 name a path and 11 name none. Of the 38, **25 sat on the sheet at a known
scale** and 13 did not. The 13 split in three:

| why it is not on the sheet | sheets |
| --- | --- |
| no band carries it and it is a sprite | `spr_title_konrad`, `spr_title_zander`, `spr_pp_deck_rat`, `spr_pp_rope_knot`, `spr_pp_knife`, `spr_pp_master_bolt`, `cand_r18_knife_icon` (7) |
| the band carries the redraw, not the shipped sheet | `spr_pp_font8`, `spr_pp_title_logo`, `spr_title_sign`, `spr_pp_ui_enemy` (4) |
| a plate or a tileset, not a sprite | `ts_exterior` (256 x 64 tileset), `bg_battle_ship_office` (256 x 168 plate) (2) |

## 4. The seven bands this card added

`tools/art/make_title_rows_v2.py` grew one band per sprite row above, each read from the SHIPPED sheet
for the reason the cloud, the enemies, the car and the weapons are read that way: the generator that
owns the name writes it, so a band cannot disagree with the row it proves. The knife icon is the one
exception and its label says so: its row names `output/redraws/knife_icon_16.png` as its path, so the
band reads that file.

Every band is drawn at the scale where it reads: the two busts, the knife and the master bolt at 4x,
the deck rat and the rope knot at 3x, the 16 x 16 knife icon at 8x. The widest new band is 512 px at
4x, under the wordmark's 896, so the sheet's width is unchanged at 1040 and
`tests/test_make_font_row.py` (which asserts the width) still passes.

## 5. After: 32 of the 38 are on the sheet

`output/sprites_v2_sheet.png` at 1040 x 9952, 116196 bytes, sha256
`75b9f4473b7bb299a576944bc0e0d1ed6ce6c7bc2b20891901bfceeb031b6f42`, 1312 rows and 13556 bytes taller
than the sheet this card opened. The seven new bands are found at:

| sheet | scale | at |
| --- | --- | --- |
| `spr_title_konrad` | 4 | 32, 8072 |
| `spr_title_zander` | 4 | 32, 8232 |
| `spr_pp_deck_rat` | 3 | 32, 8392 |
| `spr_pp_rope_knot` | 3 | 32, 8584 |
| `spr_pp_knife` | 4 | 32, 8776 |
| `spr_pp_master_bolt` | 4 | 32, 8936 |
| `cand_r18_knife_icon` | 8 | 32, 9160 |

The three style B sheets, whose rows name no path, are on the sheet too and were measured on it:
`zeus_ow_walk8` at 3x, 32,4352, `kronos_ow24` at 3x, 824,4328 and `ouranos_ow24` at 3x, 896,4328. So
35 sheets the queue names are on the sheet as their shipped pixels, not 25.

## 6. The labels on the new bands are short on purpose

`cast.label_text` draws one character every 8 * scale px and `contact()` passes scale 4, so a label
costs 32 px per character from a 32 px left margin. The sheet is 1040 wide, so **31 characters fit**
and everything after that is drawn past the right edge and lost. The portrait band's label is 96
characters, the party band's is 110, so two thirds of every long label on this sheet has never been
readable.

The seven labels this card added are 14 to 23 characters, and measured on the finished sheet their ink
ends between x 539 and x 763, well inside the edge. Nothing else on the sheet was relabelled: shortening
every label changes a surface other lanes read, so it is Q3 below rather than this card's edit.

## 7. The six that are still not on the sheet, and why that is not a defect

**Four are on the sheet as their redraw.** Those bands are built from `output/redraws/`, which the code
says out loud for each one: the font because `tools/art/make_font_row_v2.py` writes it, the wordmark
because `logo_frames()` draws it through `tools/art/title_logo_v2.py`, the sign and the enemy frame
because `tools/art/make_title_world.py` and `tools/art/make_ui_nes.py` own the shipped names and moving
them is not this lane's call. Measured against the shipped sheet this card:

| name | shipped | redraw | pixels that differ |
| --- | --- | --- | --- |
| `spr_pp_font8` | 616 x 8, 2 colours | 616 x 8, 2 colours | 1719 of 4928 (34.88 percent) |
| `spr_pp_title_logo` | 448 x 64, 4 colours | 448 x 64, 4 colours | 18 of 28672 (0.06 percent) |
| `spr_title_sign` | 384 x 24, 2 colours | 384 x 24, 3 colours | 1856 of 9216 (20.14 percent) |
| `spr_pp_ui_enemy` | 32 x 32, 3 colours | 32 x 32, 3 colours | 59 of 1024 (5.76 percent) |

The font is the sharpest of the four: the band's label says one ink `$30` and the shipped sheet carries
`$20`, which is the open question Q2 already on the `spr_pp_font8` row. The sign is the second: the
sheet shows a three colour sign and the game draws a two colour one.

**Two are not sprites.** `ts_exterior` is a 256 x 64 tileset whose own check passes 58 of 58, and
`bg_battle_ship_office` is a 256 x 168 battle plate. Card `t_3adaf20a` already ruled the nine battle
plates onto the audit page rather than onto this sheet, because the sheet is a sprite surface with no
band for a plate, and this card follows that ruling rather than adding one.

**Eleven rows name no path at all**: `runtime_role_colours_not_2c02` (a runtime measurement, not a
sheet) and the ten `cand_r18_*` rows. Three of the ten have a file that is on the sheet (the style B
figures above); the other seven name nothing this or any earlier card could find on disk.

## 8. Checks run

- `python tools/nes_check.py <sheet> --type sprite` on all eleven sheets this card touched or banded:
  `spr_pp_font8` 616x8 77 tiles 1 colour PASS, `spr_pp_title_logo` 448x64 448 tiles 3 colours PASS,
  `spr_title_sign` 384x24 144 tiles 2 colours PASS, `spr_pp_ui_enemy` 32x32 16 tiles 3 colours PASS,
  `spr_title_konrad` and `spr_title_zander` 128x16 32 tiles 3 colours PASS, `spr_pp_deck_rat` and
  `spr_pp_rope_knot` 96x32 48 tiles 3 colours PASS, `spr_pp_knife` 64x16 16 tiles 3 colours PASS,
  `spr_pp_master_bolt` 128x32 64 tiles 3 colours PASS, `knife_icon_16` 16x16 4 tiles 3 colours PASS.
  Eleven of eleven PASS.
- `python tools/palette_synergy.py --gate`: 10 entry(ies), 0 gated failure(s), 3 advisory failure(s),
  0 not measured, exit 0. The three advisory are the composed captures `t_4d48f314` already recorded.
- `python -m pytest tests/test_make_font_row.py -q`: 9 passed, which includes the band width assertion
  the new bands sit under.
- `python -m pytest tests/test_project.py -q -k "dash or queue"`: 1 passed, 22 deselected.
- `python tools/check_build_inputs.py`: exit 1, and the three lines it prints are two audio files this
  card did not touch (`pp_15b_credits_spare_v5.ogg` missing from the commit, two uncommitted sources
  under `assets/audio/`), both already untracked in `git status` before this card wrote anything.
- The 23 PNGs in `output/redraws/` that the tool rewrites on every run were hashed before and after:
  all 23 unchanged, so the bands this card added cost no other lane a byte.
- Pine offload was attempted once and returned `done tests-0 error` before running anything, the same
  failure cards `t_3adaf20a` and `t_1b461a8d` recorded, so every check ran on this PC.

## 9. Q for gamedev

1. **Q:** the four redraw-sourced bands. For `spr_pp_font8`, `spr_title_sign`, `spr_pp_ui_enemy` and
   `spr_pp_title_logo` the sheet shows a drawing that is not the file the game draws (34.88, 20.14,
   5.76 and 0.06 percent of pixels differ). Does each band take its shipped sheet as a second band, the
   way the party frame already carries an "as shipped, for comparison" band, or does the sheet keep
   showing the redraw until the redraw lands?
2. **Q:** `spr_title_sign` ships with 2 colours and its redraw carries 3. Nothing was repainted this
   card, but if the three colour sign is the intended art then the shipped sheet is the thing that is
   wrong, and moving it is a gamedev call.
3. **Q:** every label longer than 31 characters on this sheet has always been drawn past the right
   edge and lost (the portrait band's is 96 characters). Does the sheet take one-character-per-pixel
   labels so all of them read, or do the long labels get shortened to what fits? Either answer changes
   a surface six EYE rounds and four lanes read, so this card relabelled nothing but its own bands.

## 10. What this card did not do

No pixel under `game/sprites_src` was written: the seven new bands are a review surface, and the art
they show was already there. No row's status, priority, path or measured number moved, and no entry was
added or retired, so the queue still counts 60 entries with 49 done and 11 retired. No scene palette, no
threshold and no gamedev spec was changed. No commit was made, and no key or login file was opened.
