# SPRITE QUEUE AUDIT, 2026-11-13

Card `t_da987792` (AUTO-SPRITE-NEXT, assistant profile). Measure first: this card found no row to redraw,
so it re-measured every closed row and repaired the one row whose own record no longer described the files.

## 1. State of the queue

`data/sprite_redraw_queue.json`, read 2026-11-13 22:30 Pacific:

| field | value |
| --- | --- |
| entries | 59 |
| done | 48 |
| retired | 11 |
| queued, redrawn, queued_by_eye | 0 |

So the highest priority row that is "not done" does not exist. The 11 retired rows carry the ruling
`knowledge/PALETTE-RULINGS-2026-11-12.md` section 4 (candidate art stays in `output/art_candidates_r18/`,
the row is what retires), and each of them records `check.command = "python tools/nes_check.py <candidate file> --type sprite"`
with no file behind it, which is why they are not redraw targets.

## 2. Every closed row's own check, re-run today

The rows name 44 `tools/nes_check.py` commands. 37 of them name a real sheet (the other 7 name the
`<candidate file>` placeholder above). All 37 were run in one pass,
`python run_nes_all.py` in the card workspace, and all 37 printed PASS with exit code 0.

Measured: 37 checked, 0 fails. Sheets covered: the five 16 x 16 cast walkers, the two 48 x 48 dialogue busts,
the title rows (car, cloud, cone, exhaust, konrad, sign, zander, wheel, logo, window, bubble, font8, menu cursor),
the weapons (trident, bident, adamantine scythe, knife, master bolt), the overlays and `env/ts_exterior.png`.

## 3. Every recorded palette_synergy run, re-run today

7 closed rows carry a `palette_synergy.command`. Each was re-run against the ground its own row names:

| row | ground | today |
| --- | --- | --- |
| spr_pp_trident | output/bg_battle_deck_night_frame.png | PASS, 0 failing pairs |
| spr_pp_bident | output/bg_battle_deck_night_frame.png | PASS, 0 failing pairs |
| spr_pp_adamantine_scythe | output/bg_battle_deck_night_frame.png | PASS, 0 failing pairs |
| spr_title_star | output/cloud_sky_ground.png | PASS, 0 failing pairs |
| spr_pp_knife | output/bg_battle_deck_night_frame.png | PASS, 0 failing pairs |
| spr_pp_master_bolt | output/bg_battle_deck_night_frame.png | PASS, 0 failing pairs |
| spr_pp_portrait_guard | output/spr_pp_portrait_ground_map.png | FAIL, 2 failing pairs, both background side |

The one FAIL is the ruled non-defect, not a rot: `palette_count` on background area 0,0 needing `$00 $20`
and `set_member` on the background colour `$20` under the sprite, with the sprite's own line reading
`body $30 row 3 hue grey palettes that fit [3] pairs failing 0 of 12, tiled layer so R1b: ink $0F`.
That is `knowledge/PALETTE-RULINGS-2026-11-12.md` section 9 (gamedev card `t_14e0d062`): the two pairs
are the 48 x 48 capture's own 16 px of `$20`, not the portrait. The row already records that reading.

`python tools/palette_synergy.py --gate` over `data/scene_palettes.json`: 10 entries, 0 gated failures,
3 advisory failures, and all three are on whole-frame captures (`nes_title_frame.png` twice, once more
under the ship scene) where the complaint is that the composed frame needs a fifth background palette.
None of them is a sprite row.

## 4. The contact sheet

`output/sprites_v2_sheet.png` today: 1040 x 8192, 97332 bytes,
sha256 `5795990057861f66b4fa014040a6e4ef2c594a00418063f599541259161f282e`.

The sheet does carry the most recently redrawn row, measured from pixels and not from the writer's stdout:

    python output/_sheet_band_proof.py output/sprites_v2_sheet.png game/sprites_src/title/spr_title_star.png 8 8 8
    frame 0: offset 32,6664, 192 of 192 opaque pixels match (100.00 percent)
    frame 1: offset 96,6664, 448 of 448 opaque pixels match (100.00 percent)
    frame 2: offset 160,6664, 960 of 960 opaque pixels match (100.00 percent)
    carries 1600 of 1600 opaque pixels of game/sprites_src/title/spr_title_star.png at 8 x (100.00 percent)

## 5. The one repair this card made

`spr_title_star` is the only row whose file changed after the last sheet regeneration (the PNG is
130 bytes, sha256 `c2a69a7a127560964fdcff8c1dc92be6cab7915bc4fb340251696bdb201a74fc`), and its `after.sheet`
line still named the sheet as it stood on its own card:

| field | before (row record) | after (measured today) |
| --- | --- | --- |
| sheet px | 1040 x 7552 | 1040 x 8192 |
| sheet bytes | 88907 | 97332 |
| sheet sha256 | 89f5589e493888170630f954ee043981fbc66db1ce3d96d67770247bba86beb9 | 5795990057861f66b4fa014040a6e4ef2c594a00418063f599541259161f282e |
| band proof | 1600 of 1600 at 8x | 1600 of 1600 at 8x, same offsets 32/96/160 at y 6664 |

The band did not move and no pixel of the row changed; what was stale was the sheet line under it,
because later cards regenerated the sheet taller. The row now records today's numbers and the proof
command that re-derives them.

## 6. What this lane cannot do next

No row is open, and the queue's own rule (`rule`, top of the file) says a name is necessary but not
sufficient: a row needs a sheet that fails a rule on a ground the game draws it over, or that carries
an open art question. Opening new rows, deciding a palette set, and ranking art are gamedev's and
Nayil's. This lane can redraw, measure and report, and did that here.
