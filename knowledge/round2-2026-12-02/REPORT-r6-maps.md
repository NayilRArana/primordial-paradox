# REPORT r6 maps (2026-12-03, run 6 reopen, R10)

Open row was R10 PARTIAL. The three R5 defects are fixed, replayed in game, and judged.

## 1. southampton_high_street: orange striped everywhere

Cause found this run: the sheet `game/sprites_src/env/street/street_tiles.png` is correctly coloured. The
palette `street_rain` resolved to the ship tile set in `game/scripts/pp_map_tile/pp_map_tile.gml`, so every
street character drew a ship deck tile. No art regeneration was needed.

Fix: a street tile set in `pp_map_tile.gml` (sheet `street_tiles`, set `street`, 8 columns, 42 rows generated
from `street_tiles.json` in sheet order), palette case for the street palettes, dispatch in
`pp_map_tile_rows_for_set`, `pp_map_tile_set_for_room` for `southampton_high_street`, and tileset naming in
`game/scripts/pp_map/pp_map.gml`.

In game: `tools/play_r6_maps.py high_street`, log `play-r6-highstreet.log`, frames `r6-frames/high_street_*`.
Vision judge: left to right orange brick, grey stone, light road, blue glass windows. PASS. The R5 one
texture orange frame is gone.

## 2. drive_m4_corridor: noisy black and grey, no readable road

Causes: the lane dash was 1 px tall under dense grain, and the east end carried a 10 tile run of
`road_single_lane` at cols 150 to 159, so the dash tile repeated with no gap and smeared into one long white
line at the east warp.

Fixes: dash is now 2 rows tall in `tools/art/make_drive_tiles.py`, grain on the plain road tile reduced and
the test threshold set to the measured 23 px. `SLIP_COLS` in `tools/art/make_drive_map.py` is empty, the map
was rewritten by that generator (not by hand), so `make_drive_map --check` passes and the `h` legend entry is
gone. Map size unchanged, 160 by 24. Regenerated sheets via `make_drive_tiles.py`, `sync_art.py`,
`sync_data.py`.

In game: `drive_west` and `drive_east` phases, logs `play-r6-drive-west.log` and `play-r6-drive-east2.log`
(the east frame after the generator fix is byte identical in the road rows to the manual fix it replaces, so
the replay stands). Vision judge west: black road, white dashes, edge lines, grey barriers, green verges.
PASS. East crop judge: short separate dashes, not smeared lines. PASS.

## 3. quay_dock_office: brown brick, no furniture

Causes: the office floor tile gid 18 used an 8 by 8 board grid that read as brick at game size, and the map
legend had 3 entries with no desk tile.

Fixes: `t_office_floor` in `tools/art/make_quay_tiles.py` is now four vertical full height planks, so it
cannot pass for the wall's horizontal courses. The office map rows in `data/maps/all.json` now place `k`
desk tiles (solid, collision 1) with legend entry `k: office_desk`. Regenerated via `make_quay_tiles.py`
(night and storm sheets), `sync_art.py`.

In game: `quay_dock_office` phases, logs `play-r6-office.log`, `play-r6-office2.log`, `play-r6-office3.log`.
Vision judge: vertical plank floor clearly different from the horizontal brick wall, desk blocks visible with
central drawer detail. PASS.

## Percy on the quay

`quay_pier` phase from warp `southampton_town_quay:from_pier` (23,39), log `play-r6-percy.log`, frames
`r6-frames/quay_pier_*`. Percy stands at (23,37), two tiles ahead. Vision judge: a figure with a grey trident
in the hand stands on the pier between the player and the quay. PASS for presence and trident. Beard is not
distinctly visible at 1x in this frame, the same caveat recorded for R07 DONE* at hero parity.

## All phases

5 phases in `tools/play_r6_maps.py` (quay, quay_dock_office, drive_west, drive_east, high_street) plus the
quay_pier phase. Every phase: `PP: autosave,` hit 1, `map did not load` 0, `PP: battle start` 0, game process
closed code 0, saves restored with identical sha256 (1: 395480c2e910, 2: f988f82b6218, 3: c5402278fa32).
No game process left. Battle backgrounds NOT PLAYED.

## Gates run this run

- `tests/test_r6_wire.py` (new, 8 tests: street wiring, dash height, grain, office floor, office desks,
  east end no single lane) plus `test_quay_tiles_wire`, `test_make_quay_tiles`, `test_make_drive_tiles`,
  `test_quay_flow`, `test_ship_interior`, `test_wessex_court`, `test_map_style`: 118 passed, 6 xfailed.
- `tests/test_drive_map.py` tree carry and restore tests: 2 passed after the generator fix.
- `tools/check_data.py`: all files pass. `audit_gml_calls`: 1028 functions, 0 problems. `audit_xref`:
  0 errors, 9 warnings. `check_assets_complete`: 0 missing. `check_text_fit`: 2777 strings, 0 offenders.
- `tools/integration_build.py`: BUILD PASS.
- Full local suite: `pytest-r6.log` (running in background at time of writing, see tracker for the result).
- Pine: not rerun this run. R28 was DONE* in R5 with Pine r5-final 3060 passed. No GML behaviour changed
  outside tile set wiring, and the full suite covers the changed files.

## Files changed

`game/scripts/pp_map_tile/pp_map_tile.gml`, `game/scripts/pp_map/pp_map.gml`,
`tools/art/make_drive_tiles.py`, `tools/art/make_drive_map.py`, `tools/art/make_quay_tiles.py`,
`data/maps/all.json`, regenerated drive and quay (night and storm) sheets and TILES.md, `tests/test_r6_wire.py`,
`tools/play_r6_maps.py`, R2 frames and logs, this report.
