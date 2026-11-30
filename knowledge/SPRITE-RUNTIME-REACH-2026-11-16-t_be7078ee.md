# Sprite runtime reach, 2026-11-16 (card t_be7078ee AUTO-SPRITE-NEXT)

Written by the assistant profile on 2026-11-16 Pacific for AUTO-SPRITE-NEXT.

## Why this card measured instead of redrew

The queue rule is one row per sprite the game asks for by name, highest priority first, and a row is
done when its check passes and its numbers are pasted back. Opened today,
`data/sprite_redraw_queue.json` holds 60 entries: 49 done, 11 retired, 0 queued, 0 redrawn and 0
queued_by_eye. There is no row that is not done. This is the tenth card of this name to open in that
position, and `queue_closed_2026_11_12`, `queue_reopened_2026_11_12` and `open_rows_2026_11_12`
already record why a row's priority, palette roles and existence are gamedev's to set. So no row was
invented and no art file was touched.

What no earlier card had measured is the first clause of that rule: **by name**. A name is what
`tools/sync_art.py` turns into an animation the runtime can load, and nothing in the queue recorded
whether a name resolves to a file the game can draw. That is what this card measured, plus the one
EYE round 12 fix the round assigns to this lane that had not been closed (rank 5, the car's wheels).

## 1. Does every named sprite reach the runtime

Tool: `output/_frame_audit_t_be7078ee.py` (read only, PIL). Result JSON:
`output/_frame_audit_t_be7078ee.json`. Log: `output/_frame_audit_t_be7078ee.log`.

For every sidecar under `game/sprites_src` it checked: the PNG beside it, the strip arithmetic
(`sheet width / frame_w == frames`, `sheet height == frame_h`), the entry in
`game/datafiles/art/title_manifest.json`, and a byte comparison of the authored PNG against the
runtime copy.

| quantity | number |
| --- | --- |
| folders under `game/sprites_src` | 8 |
| sidecars | 149 |
| PNGs | 147 |
| animations in `title_manifest.json` | 142 |
| sheets that carry a name | 147 |
| PNGs with no sidecar | 0 |
| defect records | 30 |

`python tools/sync_art.py --check --no-project` prints `art mirror is current: 142 animations` and
exits 0.

**The shipped 142 are clean.** Every animation the runtime carries is mirrored byte identical, sits
in the manifest with the same `frame_w`, `frame_h` and `frames`, and passes the strip arithmetic.
There is no missing frame count, no short sheet and no stale copy among them.

### 1.1 Eleven named sheets have no path to the runtime

`game/sprites_src/icons` holds 6 icon sheets and `game/sprites_src/ui` holds 5 UI sheets. Neither
folder is in `sync_art.py` `SOURCES` (title, env, env/quay, env/halls, env/street, env/quay_storm,
chars, assets/tiles/drive, bg, enemies, weapons), so neither is mirrored. None of the 11 names is in
`title_manifest.json`, and no `.gml` under `game/scripts` names any of them; the only references are
inside the two generators that draw them.

```
spr_pp_icon_cursor_16   spr_pp_icon_cursor_8   spr_pp_icon_items_16
spr_pp_icon_items_8     spr_pp_icon_status_16  spr_pp_icon_status_8
spr_pp_ui_cursor        spr_pp_ui_enemy        spr_pp_ui_party
spr_pp_ui_tab           spr_pp_ui_window
```

Nothing draws a hole today, because no code asks for these names. It is a pairing question (art
exists, art is not shipped) and it is gamedev's, so it is recorded and put to gamedev as Q1 rather
than settled here.

### 1.2 Five of the eleven would draw wrongly the day they ship

This is the part worth keeping. The runtime reads a strip as `x = frame_index * frame_w`, so a
`frame_w` that equals the whole sheet width yields exactly one frame, and a grid read as a strip
yields one row of icons and drops the rest.

| name | sheet px | frame_w declared | frames declared | width / frame_w | what the sheet really is |
| --- | --- | --- | --- | --- | --- |
| spr_pp_icon_items_16 | 96 x 48 | 16 | 18 | 6 | 6 x 3 grid of 16x16 cells, needs `columns` 6 |
| spr_pp_icon_items_8 | 72 x 16 | 8 | 18 | 9 | 9 x 2 grid of 8x8 cells, needs `columns` 9 |
| spr_pp_ui_cursor | 16 x 8 | 16 | 2 | 1 | two 8x8 cells side by side, `frame_w` should be 8 |
| spr_pp_ui_tab | 72 x 8 | 72 | 9 | 1 | nine 8x8 nine slice tiles in one row, `frame_w` should be 8 |
| spr_pp_ui_window | 72 x 8 | 72 | 9 | 1 | nine 8x8 nine slice tiles in one row, `frame_w` should be 8 |

The frame counts are right and the geometry record is wrong, which is why nothing fails until the
folder is mirrored. `tools/art/make_ui_nes.py` writes `frame_w = image.width` and
`frames = image.width // image.height` (line 640), which is exactly how the nine slice sheets got a
`frame_w` of 72, and `tools/art/make_icons_nes.py` writes a grid sheet's `frames` without `kind` or
`columns` (line 626). Correcting the sidecars without correcting the generators would let a re-run
put the old values back, and both changes sit inside the two folders Q1 asks about, so neither was
made here.

### 1.3 One recording gap, no failure

`game/sprites_src/env/ship_interior_tiles.json` declares `columns` 16, `rows` 3 and `tilecount` 45 on
a 256x48 sheet, which holds 48 cells: three cells are unused and unnamed. The runtime reads
`columns` and `rows`, not `tilecount`, so nothing draws wrongly.

## 2. EYE round 12 rank 5, the car's wheels, verified and the record closed

`output/EYE_AUTO_2026-10-25_R12.md` section 6 rank 5 assigns this lane "one pass" on the car because
two reviewers on two sheets named the wheels. **That pass had already happened.** Card t_92c61390 on
2026-11-14 took it: `tools/art/title_car_v2.py` declared `WHEEL_W = WHEEL_H = 8` and a tyre bottom on
row 31 while `build_wheel` drew a 10x10 disc at y=24, so rows 32 and 33 fell off a 32 row file. The
disc became one hand authored 8x8 grid per phase: a closed `$0C` ring, one connected 2x2 hub, two
tread marks. Drawn px per frame went from 1054 to 1014 and the sheet sha256 from `6525913013b3b97d`
to `b64f3e0cca804583`.

Measured today on `game/sprites_src/title/spr_title_car.png`, all three frames agree:

| frame | opaque px | colours | 4 neighbour orphan px | 8 connected components | bbox |
| --- | --- | --- | --- | --- | --- |
| 0 | 1014 | $0C 360, $0B 267, $20 387 | 0 | 1 | 8,1 to 55,31 |
| 1 | 1014 | $0C 360, $0B 267, $20 387 | 0 | 1 | 8,1 to 55,31 |
| 2 | 1014 | $0C 360, $0B 267, $20 387 | 0 | 1 | 8,1 to 55,31 |

The last opaque row is row 31, the file's own edge, with 8 opaque px on it (4 per wheel, 8 px wide),
so the tyre that used to have no bottom edge now ends on the edge of the file on every frame. Nothing
floats under the chassis, because each frame is a single eight connected figure. `python
tools/nes_check.py game/sprites_src/title/spr_title_car.png --type sprite` prints PASS, 192x32, 96
tiles, 3 colours.

What was still open was the record, not the art: round 12 fix 5 read "worth one pass by the lane that
owns the car" with nothing to say the pass had happened two days later, so a later lane would have
repeated it. Fix 5 now carries a `closed_2026_11_16` record with today's numbers. The reviewers were
reading real defects, on the 2026-10-24 tyre and, on sheet A, on the 10-23 seven colour draft that
round 12 itself flags as mistake 2.

## 3. Checks run

| check | result |
| --- | --- |
| `python tools/sync_art.py --check --no-project` | art mirror is current: 142 animations, exit 0 |
| `python output/_frame_audit_t_be7078ee.py` | exit 0, 30 defect records, all inside the two unmirrored folders or the one tilecount gap |
| `python tools/nes_check.py game/sprites_src/title/spr_title_car.png --type sprite` | PASS |
| `python tools/palette_synergy.py --gate` | 10 entry(ies), 0 gated failure(s), 3 advisory failure(s), exit 0 |
| `python -m pytest tests/test_project.py -q -k "dash or queue"` | 1 passed, 22 deselected |

Pine offload: attempted once through
`D:\AI Agent Automations\Shared\projects\arananet\pine\pine_offload.py --cmd`. It spent 90 seconds
building a 45282066 byte, 3 shard upload and never reached the far side, so every check above ran on
this PC.

## 4. Queue state

Block `auto_sprite_next_2026_11_16_e` added to `data/sprite_redraw_queue.json`. The `entries` array is
untouched: its sha256 is `d5122078e5b6371a168ddee3c9ee6c329f09ede2992b2e94c49903b278ccf00a` before and
after the write, 60 entries, 49 done and 11 retired. Round 12 fix 5 gained a `closed_2026_11_16`
record. The queue is written in place with no backup copy, because round 11's backup was mirrored
into the build by `tools/sync_art.py` and turned a build input test red.

## 5. What this card did not do, and why

- No row invented: row existence, priority and palette roles are gamedev's (queue block
  `queue_reopened_2026_11_12`, ruling in `knowledge/PALETTE-RULINGS-2026-11-12.md` section 9).
- No art changed, no generator changed, no `game/datafiles/art` write: the only two changes the
  measurements point at are inside the folders Q1 asks about.
- `tools/check_build_inputs.py` was not run: it failed on two pre-existing untracked audio files in
  card t_76987991 and nothing here touches the build inputs.

## 6. Q1

Q: for gamedev, should `game/sprites_src/icons` and `game/sprites_src/ui` reach the runtime at all?
If yes, the five sidecars in section 1.2 need their frame geometry corrected in the same commit as
the two folders join `sync_art.py` `SOURCES`, or the game will draw one tile of a nine slice and one
row of eighteen icons. If no, the eleven sheets should be marked as authoring sources so a later lane
does not measure them as missing art.
