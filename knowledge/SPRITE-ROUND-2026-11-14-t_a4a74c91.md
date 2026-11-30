# No row was open and no shipped sheet fails its own check: the lane measured the whole set, card t_a4a74c91, 2026-11-14

AUTO-SPRITE-NEXT takes the highest priority row in `data\sprite_redraw_queue.json` that is not done.
Measured at 19:06 Pacific on 2026-11-14, no row is open and no shipped sprite sheet fails the check its
own row names. This page is the sweep that proves it, the three refutations it produced, and the two
questions it raises for gamedev. No pixel, palette, generator, threshold or gate setting was changed.

## 1. Why no row was open

    grep -c '"status": "done"'    data/sprite_redraw_queue.json -> 49
    grep -c '"status": "retired"' data/sprite_redraw_queue.json -> 13
    grep -n '"status": "queued' / '"redrawn' / '"queued_by_eye' -> the only hit is the field legend

So 0 rows are queued, 0 redrawn, 0 queued_by_eye, and the 49 done rows were each re-measured below
rather than trusted. The file's own `count` field says 59 entries; the 62 status fields read above
include the nested status blocks of the retired candidate rows.

## 2. nes_check over every PNG in the authored tree, by its own kind

`python tools/nes_check.py <png> --type sprite` was run on all 155 PNGs under `game\sprites_src`. Every
one of the 37 sprite rows named by a queue row passes. The 19 files that print FAIL are not sprite
defects, and each falls in one of three groups:

1. 16 tilesets, judged as sprites by mistake: the 7 `bg\bg_battle_*`, `env\halls\halls_tiles`,
   `env\quay\quay_tiles`, `env\quay\quay_v2_tiles`, `env\quay_storm\quay_storm_tiles`,
   `env\ship_interior_tiles`, `env\ts_exterior`, `env\ts_ship`. A background tile may carry 3 colours
   plus the shared backdrop, which the sprite rule refuses. `ts_exterior` is already recorded as
   documented in the queue, and its own tool passes: `python tools/check_ts_exterior.py` -> 58 checks,
   0 failed, re-run today.
2. 1 title layer, `title\title_L6_road.png`, 512x48, 128 tiles carrying 4 colours: the road is a
   background layer with the backdrop, and the same reasoning as group 1 applies.
3. 2 masks, `title\spr_pp_dither.png` and `title\spr_pp_dither25.png`, each FAIL 1 problem (#ffffff off
   palette at 128 and 64 pixels) as a sprite and PASS as what they are:

       python tools/nes_check.py game/sprites_src/title/spr_pp_dither.png --type mask   -> PASS
       python tools/nes_check.py game/sprites_src/title/spr_pp_dither25.png --type mask -> PASS

   Their sidecars say `"kind": "mask"`, their generator header says white is the tint identity rather
   than a colour the frame shows, and `tools\nes_check.py` has had a mask rule since card t_06ef8607
   (`check_mask`, line 243). Nothing is wrong with either sheet; a sweep that types every PNG as a
   sprite charges them two false problems. This card's own first sweep did exactly that, which is why
   the correction is written down here.

## 3. palette_synergy on every recorded command, re-run today

There are 29 unique `palette_synergy` commands recorded inside the queue. Re-run in one loop at 19:07:

    23 PASS, 1 sprite file(s), 0 failing pair(s)
    6 FAIL

The six failures, all re-read line by line:

- `game/sprites_src/weapons/spr_pp_knife.png` on `--scene icons --background output/knife_icon_menu_ground.png
  --at 32,32`: 8 `set_member` pairs, `#3cbcfc ($21)` and `#a4e4fc ($31)` not in the icons scene's four
  sprite palettes. This is the `cand_r18_knife_icon` row's own BEFORE comparison: the shipped weapon
  knife is drawn in the sea palette and the icons ground is a menu panel, so the reading is correct and
  the row's own after file, `output/redraws/knife_icon_16.png`, PASSES on the same ground.
- `spr_pp_portrait_guard`, `spr_pp_portrait_percy`, `spr_pp_portrait_prometheus` on
  `--scene ui --background output/spr_pp_portrait_ground_map.png --at 0,0`: 2 pairs each, both
  background side (`palette_count` background area 0,0 needs $00 $20, and `set_member`), which is the
  ruled non-defect of `knowledge\PALETTE-RULINGS-2026-11-12.md` section 9.
- `chars/ouranos_ow24.png` and `chars/percy_ow24.png` on `--scene southampton --background
  output/ouranos_street_ground.png --at 0,0`: 1 `white_blob` pair each. Both rows' own check is
  `output/southampton_sample_frame.png` at `--at 128,104`, where both PASS with 0 pairs today; the
  ouranos street strip is the alternate ground a later card measured them against.

So every sprite row whose ground check is recorded passes it today, and the six failures are a
before-comparison, a ruled background non-defect, and an alternate ground.

## 4. Orphans and outlines, two measures the queue does not carry

`output/_orphan_sweep.py` (written by this card) counts opaque pixels with no orthogonal opaque
neighbour on all 125 PNGs in title, chars, weapons and enemies. The largest counts are the cone and its
four fade strips (85 each on 1352 drawn pixels, 6.3 percent) and the cone flash (206): the cone's edge
falloff is a dither by design, and a 25 percent dither is isolated pixels by construction, so the
count is the drawing, not dirt. The two sheets whose orphans are real dust are the logo (2 of 10310,
the two gold specks EYE round 10 measured at 144,53 and 368,53, still present) and the cursor (5 of 88,
its own dither).

`output/_outline_sweep.py` (written by this card) reads each sheet's darkest entry as ink and counts
the silhouette boundary: which boundary pixels are ink.

    ink   0.0%  boundary  313  ink    0  game/sprites_src/enemies/gull.png
    ink   0.0%  boundary  458  ink    0  game/sprites_src/enemies/rogue_wave.png
    ink   0.0%  boundary  812  ink    0  game/sprites_src/title/spr_title_sign.png
    ink  38.4%  boundary  438  ink  168  game/sprites_src/title/spr_title_car.png
    ink  59.9%  boundary  307  ink  184  game/sprites_src/title/spr_title_cone_fade1.png

The sign is the known row whose ink-edged redraw sits in `output/redraws` and waits on gamedev's call
about which generator owns the plate, so its zero is recorded, not new. The gull and the rogue wave are
the two sea enemies whose darkest entry is navy $02, which is also their body family: a navy outline on
a navy and cyan bird would not separate anything, which is Q3 below.

## 5. The seven enemy rows' own defect, re-measured

The queue's seven enemy rows record one defect shape, `frame_three_drops_a_colour`, measured in eye
round 8 and fixed by card t_f24ada8a through `tools/art/make_enemies.py`. `output/_enemy_frame_colours.py`
(this card) reads the colour set of each frame:

    bilge_slime.png   96x32  frames 3  UNIFORM #000000,#00a800,#58d854
    deck_rat.png      96x32  frames 3  UNIFORM #000000,#881400,#f8b800
    gull.png          96x32  frames 3  UNIFORM #0000bc,#3cbcfc,#fcfcfc
    navy_sailor.png   96x32  frames 3  UNIFORM #000000,#0000bc,#fcfcfc
    petty_officer.png 96x32  frames 3  UNIFORM #000000,#0000bc,#fcfcfc
    rogue_wave.png    96x32  frames 3  UNIFORM #0000bc,#3cbcfc,#fcfcfc
    rope_knot.png     96x32  frames 3  UNIFORM #000000,#881400,#f8b800

7 of 7 uniform, so the round 8 defect is measured gone on every one of them.

## 6. Two model findings from EYE round 12, refuted by the pixels

Ranked fix 6 names four one pixel edits on the title screen. Two of them are not there:

- `asymmetric dither on the largest exhaust cell`. `spr_title_exhaust.png` holds no dither at all. Its
  four 16x16 cells are a solid $20 body inside a 1 px $0C outline, sized 5x4, 8x6, 10x8 and 12x10,
  which is the growth its generator's header declares (SP-046), and the largest cell is frame 3, rows 2
  to 11 of the cell:

        .....####.......
        ....#aaaa#......
        ...#aaaaaa#.....
        ..#aaaaaaaa#....
        .#aaaaaaaaaa#...
        .#aaaaaaaaaa#...
        ..#aaaaaaaa#....
        ...#aaaaaa#.....
        ....#aaaa#......
        .....####.......

- `gap in the menu box outline at the top left corner`. The corner is rounded, and it is rounded the
  same way on all four corner tiles: each corner drops exactly its outermost pixel, frame 0 at (0,0),
  frame 2 at (7,0), frame 6 at (0,7), frame 8 at (7,7). A symmetric rounded corner is the 9 slice's
  drawing, not a gap.

## 7. The sheet

`python tools/art/make_title_rows_v2.py` re-run at 19:11: `output\sprites_v2_sheet.png` 1040x8640,
102547 bytes, sha256 `677ad56c9bc6cd38da24f98db8abddd4f76f6cfe416892abbca15d73b1beeb06`, byte identical
to the sheet card t_2186fd41 wrote at 15:01. Nothing moved because nothing shipped changed: the sheet
already carries today's art, and this run is the proof that it does.

## 8. Questions for gamedev

- Q7, the enemies have no judgeable ground. `tools/palette_synergy.py` validates a sprite against a
  SCENE's four sprite palettes, and the seven enemies carry their own four in
  `game/datafiles/enemies/roster.json` (sp0 15/2/48, sp1 15/7/40, sp2 15/26/42, sp3 2/33/48). No
  `data/palettes/scene_*.json` carries those rows, so no enemy row can ever be judged by the project's
  own ground check, and none of the seven has ever been. Should a battle scene file carry the roster
  palettes, or is the enemy ground check a different instrument?
- Q8, the mask sheets are charged a sprite failure by every sweep. `spr_pp_dither` and
  `spr_pp_dither25` FAIL `--type sprite` with #ffffff off palette and PASS `--type mask`. May the
  sweep tools read `"kind": "mask"` from the sidecar instead of typing every PNG as a sprite, so the
  tree stops reporting two false problems?
- Q9, the ink boundary on the two sea enemies. SP-021 asks for a 1 px ink boundary, and `gull.png`
  (0 of 313 boundary pixels) and `rogue_wave.png` (0 of 458) carry none, because their darkest entry is
  the navy $02 their own body is built on. Is an outline wanted there, which would mean a fourth entry
  the sea palette does not carry, or do the two sea enemies stand as they are?

## 9. What this card did not do

- No row was opened: opening a row is gamedev's and Nayil's call under the queue's own rule.
- No generator, palette, scene, threshold or exemption was edited, and no pixel of any shipped sheet
  changed. The only files written are three measurement scripts under `output\`, this page and the
  queue block.
- The 2 orphan gold pixels on the wordmark that EYE round 10 measured are left in place: EYE round 12
  recorded that the reviewer of that 18 pixel redraw judged it noise that buys no legibility, and a
  two pixel edit to a ruled sheet is gamedev's call under the same rule as the sign.

## 10. Cost and offload

No model call and no key read. The card asks for the Python checks on Pine; this box still cannot reach
the offload (the entry point raises PineConfigError and the sandbox SDK is not importable here), so
every check above ran locally and no far side result is quoted. The heaviest step was the contact sheet
rebuild at about 40 seconds.
