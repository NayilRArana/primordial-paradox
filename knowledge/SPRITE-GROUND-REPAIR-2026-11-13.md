# SPRITE GROUND REPAIR, 2026-11-13

Card t_e632adfd, AUTO-SPRITE-NEXT. Written by the assistant profile.

## 1. What the card found before it could take a row

Measured on 2026-11-13 from `data/sprite_redraw_queue.json`: 59 entries, 48 `done`, 11 `retired`,
0 `queued`, 0 `redrawn`, 0 `queued_by_eye`. No row is open, so "the highest priority row that is
not done" by status does not exist. The card took the highest priority rows that are closed but no
longer true: rows whose own `check.command` returns FAIL today.

## 2. The defect, measured

Two rows name `battle_deck_night` as their ground: `konrad_ow_v2` and `zander_ow_v2` (both P2, both
closed 2026-10-24 by cards t_980388cf and t_bd5cfad5). That scene's four sprite palettes were
re-solved on 2026-10-24 for the FIGHT cast (`sailor_battle.png`, `navy_sailor.png`), recorded in
each row's own `deck_palette_remeasure` block. Run today, each row's own command:

```
python tools/palette_synergy.py --scene battle_deck_night \
  --background output/bg_battle_deck_night_frame.png \
  --sprite game/sprites_src/chars/konrad_ow_v2.png --frame-w 16 --frame-h 16 --at 120,120
palette_synergy battle_deck_night on output/bg_battle_deck_night_frame.png: FAIL, 1 sprite file(s), 24 failing pair(s)
  FAIL set_member  sprite colour #881400 ($07) is not in any of the scene's 4 sprite palettes
  FAIL set_member  sprite colour #e45c10 ($17) is not in any of the scene's 4 sprite palettes
  FAIL palette_count  none of the scene's four sprite palettes carries this frame's colours
```

Zander is the same shape: `$01` and `$11` are not in any of the deck's four rows, 24 failing pairs.
So both rows were measuring a walk sheet against a set that was never solved for it.

## 3. The ground gamedev's ruling already names

`data/palettes/scene_ship.json`, its `judged` row, is the ruling and it names a plain ground a tool
can measure: `game/sprites_src/env/ts_ship.png` at `64,64`, "the ship tileset the room is built
from". Card t_1dc346b9 named it. Card t_a6a7a436, ruling section 17, recast that row as the walking
cast and measured the five walking sheets on it: "hadrian_ow_v2, konrad_ow_v2, zander_ow_v2,
percy_ow_v2 and sailor_ow_v2 each fit exactly one row and read 0 failing pairs and 0 uncovered 8x8
tiles (32 inked each), hadrian on sp0, percy on sp1, zander on sp2, konrad on sp3". `scene_ship`
also carries `"sprites_pinned": true`, so its sprite half is a cast decision kept by hand.

Nothing in that is changed here. No palette set, no set member, no generator, no pixel.

## 4. What was done

Both rows now measure on the ruling's ground and carry numbers taken today from the shipped file.

| | konrad_ow_v2 | zander_ow_v2 |
|---|---|---|
| sha256 now | c6f2589871d530d7faedc2ae7f648b558192d8ef5957e6c851f02a121c046f78 | b0167a311ef97cf27fd0d540e542a5ca75637a02dcf252f6433114822c5a9e69 |
| sheet | 128x16, 8 frames of 16x16 | 128x16, 8 frames of 16x16 |
| entries now | $07 806 px 67.3%, $28 296 px 24.7%, $17 96 px 8.0% (1198 drawn) | $01 674 px 58.6%, $31 308 px 26.8%, $11 168 px 14.6% (1150 drawn) |
| entries recorded | $07 806, $28 376, $17 16 (1198 drawn) | $01 674, $31 404, $11 72 (1150 drawn) |
| worst 8x8 tile | 3 opaque | 3 opaque |
| nes_check | PASS, 128x16, 32 tiles, 3 colours | PASS, 128x16, 32 tiles, 3 colours |
| palette_synergy on scene ship, ts_ship.png 64,64 | PASS, 0 failing pairs, 32 inked, 0 uncovered, body $28 fits [3] (sp3) | PASS, 0 failing pairs, 32 inked, 0 uncovered, body $31 fits [2] (sp2) |

The recorded px counts were stale as well. Card t_3dfd69d1 (commit 834ee2d8, 2026-10-30) applied
the 16 x 16 shade hook: konrad moved 80 px from `$28` to `$17`, zander 96 px from `$31` to `$11`,
with the drawn total identical on both (1198 and 1150). So the drawings changed under the rows and
nobody wrote it back.

The contact sheet now shows both. `tools/art/make_title_rows_v2.py` gained four bands, each read
from the shipped PNG: the strip at 4x, and the same strip drawn on `ts_ship.png` at `64,64`, the
ground palette_synergy reads the row against. `output/sprites_v2_sheet.png` went from 1040x7552 to
1040x8192, 97332 bytes, sha256
5795990057861f66b4fa014040a6e4ef2c594a00418063f599541259161f282e.

Proof the sheet carries them, not just that the tool printed a line:

```
python output/_sheet_band_proof.py output/sprites_v2_sheet.png game/sprites_src/chars/konrad_ow_v2.png 4 16 16
output/sprites_v2_sheet.png carries 19168 of 19168 opaque pixels of .../konrad_ow_v2.png at 4 x (100.00 percent)
python output/_sheet_band_proof.py output/sprites_v2_sheet.png game/sprites_src/chars/zander_ow_v2.png 4 16 16
output/sprites_v2_sheet.png carries 18400 of 18400 opaque pixels of .../zander_ow_v2.png at 4 x (100.00 percent)
```

## 5. Why nothing was redrawn

The card's redraw is for a row that is wrong. These two sheets are not wrong: the pixels are legal
on the ground their own ruling names, they carry three entries and an outline, every 8x8 tile is at
3 opaque colours or fewer, and gamedev measured the same result on 2026-10-25. Regenerating them
through `tools/art/make_characters_v2.py` would produce byte identical files (the shade hook is what
last moved them, and it is in the generator already), so a redraw here would be a no-op dressed as
work. What was wrong was the record, and the record is now measured.

## 6. The rest of the queue, so the next card does not repeat the sweep

`sha256` of every row's shipped PNG against the `sha256` the row records: 28 match, 4 rows record no
sha at all (`bilge_slime`, `rogue_wave`, `ui_enemy`, `ui_party`), and 5 had moved under their rows:

- `konrad_ow_v2` and `zander_ow_v2`: repaired here.
- `sailor_ow_v2`: passes on its ruled ground (scene ship, 0 failing pairs, re-run today) but its
  entries are stale from the same 2026-10-30 shade hook: $30 460 px to 428, $12 252 px to 284.
- `spr_title_car`: sha moved by card t_1738de73 (title car body on the near white $20); nes_check
  PASSES today, 192x32, 96 tiles, 3 colours, and the row's `status_note` already describes the
  repaint, so only its sha is stale.
- `ts_exterior`: sha moved by card t_b01c88ff; it fails `nes_check --type sprite` by design (a
  tileset is not a sprite) and its own tool passes: `python tools/check_ts_exterior.py` -> 58 checks
  passed, 0 failed, re-run today.

## 7. Q: for gamedev

Two rows measured the party's walk sheets against `battle_deck_night`, and that pairing is dead since
the 2026-10-24 fight-cast re-solve. I pointed them at the ground your t_1dc346b9 and t_a6a7a436
section 17 ruling names and changed no palette. The queue still carries the retired pairing in both
rows' history. If a walk sheet is ever drawn on a battle strip on purpose, or if the deck should
carry the walking cast again, that is your call: name the ground and the row measures on it.
