# Palette sweep 2026-11-14: the nine title rows that had a ground, and the two that fail on it

Card `t_6707f8d8` AUTO-SPRITE-NEXT. Written by the assistant profile on 2026-11-14, commands run
02:26 to 02:44 Pacific on this PC under python 3.11.16. Everything below is a number a command
printed this run. No page was read, so there is no `source:` line.

## 0. Why this sweep and not a redraw

`data/sprite_redraw_queue.json` holds 59 entries, **48 done and 11 retired, 0 queued, 0 redrawn**
(counted from the file this run, `count` field 59 and `len(entries)` 59). The last four
AUTO-SPRITE-NEXT cards closed the queue and then measured the closed rows: 37 sheets that name a
`tools/nes_check.py` command, all PASS. The card's check, however, has two halves, and only the
first half had ever been run across the title set: **`palette_synergy` had a recorded run on 7 of
the 48 done rows**, all of them the rows whose redraw card happened to run it.

Nine P0 and P1 title rows have a composed ground strip in `output/`: the composite of the shipped
title layers at the sprite's own placement with the sprite left out. Those nine are the rows that
can be measured on the ground the game draws them over, and none of them had that measurement on
record. This card ran it.

## 1. The method, and the one flag that matters

For each row:

    python tools/nes_check.py --type sprite <the shipped file>
    python tools/palette_synergy.py --scene title --background <the row's ground strip> \
        --sprite <the shipped file> --frame-w <sidecar frame_w> --frame-h <sidecar frame_h> --at 0,0

The `--at 0,0` is load bearing and the queue says so in its own car row: the ground strips are
exactly one frame, so the tool's default placement of 96,192 lands outside a 64x32 or 16x16 strip,
reads no ground pixels at all and prints PASS on an empty window. Frame sizes came from each
sprite's `.json` sidecar, not from the queue text.

## 2. The nine rows

| row | pri | shipped file | ground | frame | nes_check | palette_synergy | failing pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spr_title_car | P0 | `game/sprites_src/title/spr_title_car.png` | `output/car_road_ground.png` | 64x32 | 192x32 96 tiles 3 colours PASS | PASS | 0 |
| spr_title_cloud | P0 | `.../spr_title_cloud.png` | `output/cloud_sky_ground.png` | 24x16 | 72x16 18 tiles 2 colours PASS | PASS | 0 |
| **spr_title_cone** | P1 | `.../spr_title_cone.png` | `output/spr_title_cone_ground.png` | 96x40 | 96x40 60 tiles 1 colours PASS | **FAIL** | **1** |
| spr_title_exhaust | P1 | `.../spr_title_exhaust.png` | `output/exhaust_road_ground.png` | 16x16 | 64x16 16 tiles 2 colours PASS | PASS | 0 |
| spr_title_konrad | P1 | `.../spr_title_konrad.png` | `output/spr_title_konrad_ground.png` | 16x16 | 128x16 32 tiles 3 colours PASS | PASS | 0 |
| spr_title_sign | P1 | `.../spr_title_sign.png` | `output/spr_title_sign_ground.png` | 96x24 | 384x24 144 tiles 2 colours PASS | PASS | 0 |
| spr_title_zander | P1 | `.../spr_title_zander.png` | `output/spr_title_zander_ground.png` | 16x16 | 128x16 32 tiles 3 colours PASS | PASS | 0 |
| **spr_title_wheel** | P1 | `.../spr_title_wheel.png` | `output/spr_title_wheel_ground.png` | 16x16 | 64x16 16 tiles 3 colours PASS | **FAIL** | **8** |
| spr_pp_title_logo | P0 | `.../spr_pp_title_logo.png` | `output/logo_sky_ground.png` | 224x64 | 448x64 448 tiles 3 colours PASS | PASS | 0 |

Nine of nine pass `nes_check`, which is the half the last four cards measured. Seven of nine pass
`palette_synergy`. Two do not, and both are the rows the lane already knew were wrong in the hand
and only recorded as fixed in the scratch folder.

## 3. The two failures, verbatim

**Cone, 1 pair.** The shipped cone spends one entry, `$20`:

    FAIL overlay_contrast game/sprites_src/title/spr_title_cone.png @0,0 the frame's body vs ground at 0,0: tiled layer body $20 reads 1.00:1 and its ink $20 reads 1.00:1 on ground $20, and a layer has to clear 3.0:1 with one of them

167 of the 2560 px of `output/spr_title_cone_ground.png` are `$20`, the road's white markings. Over
that paint the white beam is 1.00:1, because body and ink are the same colour. This is a second
fact about the row, separate from the falloff question its `q_for_gamedev` Q3 asks: Q3 asks whether
the board judges the cone on the band under it (`bg3`, `$0C $0B $20`, no light mid entry) or on its
own sprite palettes. Inside `bg3` the only entries are `$0C` and `$0B` besides `$20`, so no drawing
inside that band can be both a light beam and separable from white paint. The failure is therefore
confirmed to be a palette question and not a grid this lane may redraw away.

**Wheel, 8 pairs.** The shipped wheel's tyre is `$0B`, the road's own green:

    FAIL body_ground      game/sprites_src/title/spr_title_wheel.png @0,0 the frame's body vs ground at 0,0: body $0B (row 0) and ground $0F (row 0) are 0 luminance row(s) apart at 2.40:1, and RULE 0 point 2 wants 2 rows or 3.0:1

8 pairs is 2 ground colours (`$0F` at 2.40:1 and `$0C` at 1.28:1, 0 rows apart) on each of the 4
frames. The tyre and the road it rolls on are the same entry family and the same brightness row, so
the wheel reads as a hole, which is the SP-049 reading the row's own defect text names.

## 4. Both redraws, measured against the shipped file on the same ground, today

Neither redraw had ever been measured beside the shipped file on the same ground in the same run.
Both were, this run:

| row | shipped | redraw | nes_check | palette_synergy on the same ground |
| --- | --- | --- | --- | --- |
| spr_title_wheel | 3 colours `$0B $0C $20`, sha256 `3b9765ad...` | `output/redraws/spr_title_wheel.png`, 2 colours, `$0C` tyre and outline, `$20` rim, spokes, hub, sha256 `aa7f3d82a307b7194bdd980fdc1ee7d999ede6bde76464c9059143e23b59e2ab` | 64x16 16 tiles 2 colours PASS | **PASS, 0 failing pairs** (was 8) |
| spr_title_cone | 1 colour `$20`, sha256 `1f1b9bd5...` | `output/redraws/spr_title_cone.png`, 3 colours, `$28` lamp, `$10` mid, `$00` far, sha256 `b74f3141a8da27304abff97618d75fa16f5ca35d514d0e8147bece5b0a033f9a` | 96x40 60 tiles 3 colours PASS | **PASS, 0 failing pairs** (was 1) |

So the before and after numbers the card asks for exist and were measured today: 8 pairs became 0
and 1 pair became 0, on the same ground strips, at the same `--at 0,0`, with the same tool.

## 5. What this card did not do, and why

- **No row was opened.** The queue's own rule says a row needs a sheet that fails a rule on its
  ground or an open art question, and opening one is gamedev's and Nayil's call.
- **No generator was edited and no scene palette was touched.** The cone's landing is Q3 on that
  row, unanswered. The wheel's landing is named a gamedev call in that row's own `status_note`,
  because `game/sprites_src/title` is written by `tools/art/make_title_car.py`. Landing either
  would override a spec this lane may not override. The chain of command line in the card body is
  not decoration.
- **`output/sprites_v2_sheet.png` was not regenerated.** No new art landed, so every pixel the
  sheet carries is the pixel it carried at 2026-11-13 18:30, 1040x8192, 97332 bytes. Regenerating
  it would have rewritten a file with nothing new in it.

## 6. What is in the queue now

`data/sprite_redraw_queue.json` is **700180 bytes, sha256
`eca7a9ceb8884e5f276ce601d14ff30c3ceebd0faf75454fb72a5d7948a2f2a6`**, written this run from a load
and a dump at `indent=2` plus a trailing newline, which reproduces the file's own format exactly (a
bare redump is one byte short of the old file and that byte is the newline). 59 entries and the
`count` field are unchanged. Against the backup taken first
(`sprite_redraw_queue.json.bak-20261114-t_6707f8d8`, 688771 bytes), the edit adds 168 lines and
removes 4, and the 4 are the two lines it replaces plus two lines that only gained a comma.

New in the file:

- a top level `sweep_2026_11_14` block: the nine row table, the exact command for each, the two
  failures with the tool's own sentence, both redraws measured the same day, and two `Q:` lines for
  gamedev;
- a `sweep_2026_11_14` block inside `spr_title_cone` and inside `spr_title_wheel`, each carrying
  `before`, `after` and `not_landed_because`, so the numbers sit on the rows they describe instead
  of only in this page.

## 7. Q: for gamedev

1. The cone's single entry `$20` reads 1.00:1 over the road's own `$20` white markings, which is a
   separate failure from the falloff question Q3 asks. Does Q3 take this fact, or does it want a
   second row?
2. The wheel's redraw does not move any scene palette: `$0C` and `$20` are both already in `bg3`,
   and it takes the ground from 8 failing pairs to 0. May this lane land it in
   `tools/art/make_title_car.py`, or does that generator belong to gamedev?
