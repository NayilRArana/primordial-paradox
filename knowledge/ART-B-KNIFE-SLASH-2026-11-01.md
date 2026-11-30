# ART-B-KNIFE-SLASH 2026-11-01: the two knife slash cells, hand written in the corridor's own sprite row

Card `t_4006d645` (AUTO-SPRITE-NEXT). The queue rows are `cand_r18_slash_f1` and `cand_r18_slash_f2` in
`data/sprite_redraw_queue.json`, "the first slash frame, 24 x 24 cell" and "the second slash frame, 24 x 24 cell",
scene `battle_corridor`. Both are marked done by this card with their before and after numbers pasted back into
the row.

## 1. Why these rows, and not the ones above them

The queue's highest priority rows that are not done are still `spr_title_konrad` and `spr_title_zander` (P1), and
this card re-measured their blocker rather than trusting the note: the car's glass pane at frame 0, x 11 to 25,
rows 8 to 15 is `$0C` on 103 px, `$20` on 14 px and 3 transparent, unchanged from card `t_b15e9c7a`, so no entry of
the title's four sprite palettes separates from both ends of that pane and no redraw of the busts can clear it
(`knowledge/PALETTE-RULINGS-2026-10-25.md` section 2). The dialogue portraits (`spr_pp_portrait_percy`,
`spr_pp_portrait_prometheus`) were measured too and are also blocked: the bust's skin entry `$36` is in none of the
ui scene's four sprite rows, so `tools/palette_synergy.py --scene ui` fails `set_member` on the shipped sheet before
any drawing is judged. Both are Qs for gamedev, not drawing jobs.

The next rows a drawing can settle are these two, and they are the natural continuation of the knife's own icon
(card `t_f5253687`, `cand_r18_knife_icon`): the item cell and now the swing.

## 2. What was wrong, measured

Neither row had a file in the tree. Each carried a Kaggle cell from card `t_f96847c9` (frame 1: seed 141, score
69.59, coverage 0.295, 3 colours, outline clipped 0 of 80; frame 2: seed 141, score 70.75, coverage 0.309, outline
clipped 0 of 82) and a status of `queued_by_eye`, because the eye critic could not run in that worker. So the first
defect is that the art the queue asks for did not exist as drawn, hand authored art.

The second is a palette contradiction inside the rows. Their `palette_roles` name `$0F #000000`, `$00 #7c7c7c` and
`$2A #fca044`. Read from `data/scene_palettes.json`, which is the set every checker reads, the `battle_corridor`
sprite rows are `sp0 $0F $12 $28`, `sp1 $03 $0F $23`, `sp2 $0F $21 $31` and `sp3 $00 $0F $27`: `$2A` is in none of
the four, and no single row carries all three listed entries. One sheet is one sprite row, so the listed triple
cannot be drawn on this scene at all.

## 3. The drawing

Hand written rows in `tools/art/make_characters_v2.py`, codes `w` the trail, `b` the leading highlight, `.`
transparent, then one `Grid.outline()` pass in the ink so no drawn pixel reaches the cell border without a line:
`SLASH_F1_ROWS` is the early frame, a short crescent in the lower left; `SLASH_F2_ROWS` is the peak, a fat crescent
sweeping the whole 24 x 24 cell. They are two steps of one swing, not one drawing bobbed: 108 drawn pixels against
196, and the arc's spine moves from the lower left corner to the far corner.

The entries are corridor `sp2`, `$21 #3cbcfc` the trail, `$0F #000000` the outline, `$31 #a4e4fc` the highlight,
which is Zander's reserved hero triple and the same three entries the shipped knife sheet already spends on its own
slash frames. The body is the trail `$21`: a `$31` body would read as the white blob, and `sp0`'s grey `$00` and
`$10` are one luminance row apart, so a body in either of them can never clear 3.0:1 against both.

## 4. The ground

`output/spr_knife_slash_ground.png`, 24 x 24 at 28,68, written by `output/_slash_ground.py`: the corridor backdrop
plus `bg_battle_corridor.png`, cropped at the enemy slot centre (40,80) that `pp_battle_draw_slash`
(`game/scripts/pp_battle_director/pp_battle_director.gml` line 286) centres the swing on. No enemy sheet and no
party sheet are in it: those are sprites drawn on the strip, so they are not a background palette and cannot be the
ground a background palette is judged against. Measured entries: `$00` 285 px, `$02` 192 px, `$10` 55 px, `$0F`
32 px, `$12` 12 px.

The cells declare themselves tiled layers in their sidecars (`"layer": true`), which is the reading a swing needs:
it is an effect drawn over the enemy slot, it has no feet and no ground contact, exactly as the light cone and the
exhaust puff were judged. The rule it is then held to is R1b, ink or body clears 3.0:1 against every ground colour
under the cell.

## 5. The numbers

    knife_slash_f1  3 colours #3cbcfc #000000 #a4e4fc  worst tile 3/3  drawn 108  trail 48  highlight 17  ink 43 (39.8%)  orphans 0  leaks 0
    knife_slash_f2  3 colours #3cbcfc #000000 #a4e4fc  worst tile 3/3  drawn 196  trail 115  highlight 30  ink 51 (26.0%)  orphans 0  leaks 0

| reading | frame 1 | frame 2 |
|---|---|---|
| colours | 3 (`$21`, `$0F`, `$31`), which is corridor `sp2` | same |
| worst 8x8 tile | 3 opaque colours of 3 | same |
| `nes_check.py --type sprite` | `24x24 9 tiles 3 colours PASS` | same |
| `palette_synergy.py` sprite side | 0 failures, palettes that fit `[2]`, 6 inked tiles, 0 uncovered | 0 failures, palettes that fit `[2]`, 8 inked tiles, 0 uncovered |
| contact sheet | `output/sprites_v2_sheet.png`, 640 x 1568, bands `SLASH F1` and `SLASH F2` at 4x | same |

The two `FAIL` lines the run still prints are `background_area` and `palette_count` on the ground crop itself (the
corridor strip carries `$00 $02 $10 $12` in one 16 x 16 area at 44,68 of the field). A fully transparent 24 x 24
control sprite reproduces both, so neither belongs to these cells.

## 6. What is not done, and whose it is

Nothing is promoted. The cells are in `output/redraws/` and the shipped weapon sheet is untouched. Two Qs are
written into both rows:

1. the row's `palette_roles` name `$0F` `$00` `$2A`, and `$2A` is in none of the corridor's four sprite rows, so the
   cells are drawn in `sp2` instead. May the row's palette_roles be rewritten to `sp2`'s three, the way the sign
   row's were rewritten to `sp1` on card `t_d8fd83fd`?
2. `pp_battle_draw_slash` centres a 16 x 16 frame in the enemy slot, so a 24 x 24 cell needs that function changed
   or the cell redrawn at 16 x 16.

## 7. Checks run

- `python output/_slash_ground.py`: the 24 x 24 ground written, entries printed.
- `python tools/art/make_characters_v2.py --only-slash-frames`: the readings in section 5.
- `python tools/art/make_characters_v2.py`: the full build, which rewrites `output/sprites_v2_sheet.png` with the
  two slash bands and the report `output/_sprite_v2_report.json`.
- `python tools/nes_check.py output/redraws/knife_slash_f{1,2}.png --type sprite`: PASS on both.
- `python tools/palette_synergy.py --scene battle_corridor --background output/spr_knife_slash_ground.png
  --sprite output/redraws/knife_slash_fN.png --frame-w 24 --frame-h 24 --at 0,0`: 0 sprite side failures, against
  2 background side failures that the blank control reproduces.
- `python -m pytest tests/test_make_characters_v2.py -q`: 12 passed.
- `python -m pytest tests -q -k "queue or dash"`: 41 passed.

No game window was opened, no other game's art was read, and no key or login file was opened for this card.
