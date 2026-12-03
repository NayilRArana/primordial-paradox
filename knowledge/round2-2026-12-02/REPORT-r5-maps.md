Status: done. In-game map pass for R10, run 5. All 9 maps PLAYED in the built game. No em or en dashes used.

Method: tools/play_r5_maps.py (new), one new-game PP_WARP phase per map on the phaseB/phaseH pattern from tools/play_r2_all.py, plus drive_m4_corridor twice (start and arrive spawns). Build first: tools/integration_build.py BUILD PASS (build-r5.log, Igor compiled, game not run by the build step). Saves restored from D:/Temp/pp-tmp/r3-saves-backup before every phase and in a finally block. sha256 of the three slots was identical before the first phase and after every phase: slot1 395480c2e910, slot2 f988f82b6218, slot3 c5402278fa32. No PrimordialParadox process was left running at the end (tasklist check: no tasks match). Frames: knowledge/round2-2026-12-02/r5-frames/ (40 frames, 4 per phase). Contact sheet: contact-r5-maps.png (10 labelled arrival frames, built by make_contact_r5_maps.py). Full log: play-r5-maps.log and play-r5-maps2.log.

First run note: the first attempt played only ship_small. The idle gate then refused the other nine launches because the driver's own key presses reset the idle clock and codex.exe is resident, so back to back launches never saw 120 s of quiet. The driver now uses the gate wait mode (Policy wait_s 600, no force), and the remaining nine phases ran as separate waited launches. That is the whole story of play-r5-maps.log; play-r5-maps2.log is the complete pass. No launch used force.

Warp plan used (spawns read from data/maps/all.json):
- ship_small: ship_small (spawn start 2,7)
- ship_cabin: ship_cabin:from_deck (2,7), the only spawn
- quay: southampton_town_quay:start (24,1)
- quay_dock_office: quay_dock_office:from_quay (6,13), the only spawn
- drive west and east: drive_m4_corridor:start (0,8) and drive_m4_corridor:arrive (159,8)
- montefiore: wessex_lane_montefiore:start (7,13)
- high_street: southampton_high_street:start (7,1)
- court: wessex_lane_montefiore_court:start (15,21)
- halls_car_park: halls_car_park:start (15,14)

Every phase logged PP: autosave on its map at its spawn tile, which proves the warp landed in game, not just on the title screen.

## Per map verdicts (vision on contact-r5-maps.png plus the walked frames)

1. ship_small: PLAYED, coherent with noise. One intact ship hull, wooden deck band across the middle, crates, life rings, ladders, two characters on deck, HEAT MERCY HUD visible. No broken or split ship pieces anywhere, so the REQUEST line about a ship broken across the map does not reproduce on this map in game. The grey hatched floor tiles read busy, noted as the noisy tile complaint, but the layout is readable. Frame: r5-frames/ship_small_002_arrival.png.
2. ship_cabin: PLAYED, coherent. Red diamond carpet, gold border, table, counters, blue patterned objects. Clean, no noise, no clipping. Frame: ship_cabin_002_arrival.png.
3. southampton_town_quay: PLAYED, coherent with camera edge clipping. Cobble plaza, trees, houses with blue and red roofs. Houses at the left and bottom are cut by the screenshot frame, which is the camera, not the map. Percy is on this map in the story flow but was not on screen in the arrival frame from spawn 24,1, so Percy in game on the quay is NOT PLAYED in this lane. Frame: quay_002_arrival.png.
4. quay_dock_office: PLAYED, FAIL as an office interior. The whole visible area is one brown brick tile pattern with three characters, a green dot and a door tile at the bottom edge. No desk, window, counter or any office furniture. The map data explains it: quay_dock_office has tileset None and a three entry tile legend (wall, floor, door), so there are no furniture tiles to draw. This is a content gap, not a rendering bug. Frame: quay_dock_office_002_arrival.png and quay_dock_office_003_walked_up.png.
5. drive_m4_corridor west and east: PLAYED twice, FAIL as a motorway. Grass strips top and bottom, fence rows, and a centre of black and grey noisy horizontal bands. No readable road surface, no lane dashes, no gantry, no cars. The map data shows why the centre reads as noise: the tile rows are long runs of hedge_night (k) and verge tiles, and the drive_tiles road art is a dark noisy texture. This matches the R4 data render verdict (black void, noisy floor) and is now confirmed in game at both ends. Frames: drive_west_002_arrival.png, drive_east_002_arrival.png, drive_west_003_walked_up.png.
6. wessex_lane_montefiore: PLAYED, coherent. Building facade with two blue windows and a door above a wooden deck with crates, bench and ladder. Clean. Frame: montefiore_002_arrival.png.
7. southampton_high_street: PLAYED, FAIL as a street. The whole frame is orange horizontal striped tiles edge to edge, with four small blue and black rectangles scattered on it. No street, pavement, house facade or door becomes visible after walking. Root cause found: game/sprites_src/env/street/street_tiles.png is almost entirely one burnt orange striped tile, with only a small central cluster of grey, white and pale blue tiles, so every street_brick and street_stone tile on this map draws as orange stripes. The map legend intends brick, stone, glass and road, but the tileset sheet does not contain them. Fixing this map needs a regenerated street_tiles sheet (image model, no key in this shell) or hand authored tiles. Frame: high_street_002_arrival.png, high_street_003_walked_up.png.
8. wessex_lane_montefiore_court: PLAYED, coherent. Grass, paths and bottom road with white dashes. Clean. Frame: court_002_arrival.png.
9. halls_car_park: PLAYED, coherent. Cars in bays, clear aisle, building and grass read correctly. Cleanest panel. Frame: halls_car_park_002_arrival.png.

Battle backgrounds bg_battle_deck_night_r3 and bg_battle_quay_dusk_r3: NOT PLAYED in this lane (no driver reached them cheaply, per brief step 3).

## R10 verdict

R10 stays PARTIAL. The in-game pass proves 6 of 9 maps coherent (ship_small, ship_cabin, quay, montefiore, court, halls_car_park) and finds 3 real defects with causes: high_street (orange striped tileset sheet, needs art), drive_m4_corridor (hedge rows plus noisy road art, needs map and art work), quay_dock_office (no furniture tiles exist in its legend, needs content). The ship broken complaint does not reproduce: ship_small in game is one intact hull. Percy on the quay in game is NOT PLAYED in this lane. Map sizes are unchanged by this lane (no map, data or art file was edited).

## What changed per file, exact check, result

Changed: tools/play_r5_maps.py (new driver), knowledge/round2-2026-12-02/REPORT-r5-maps.md (this report), knowledge/round2-2026-12-02/make_contact_r5_maps.py (new), knowledge/round2-2026-12-02/contact-r5-maps.png, knowledge/round2-2026-12-02/r5-frames/ (40 screenshots), knowledge/round2-2026-12-02/play-r5-maps.log, play-r5-maps2.log, build-r5.log. No game, data, test or tool file other than play_r5_maps.py was edited by this lane.
Checks: tools/integration_build.py BUILD PASS (build-r5.log). tools/play_r5_maps.py all phases: every phase logged PP: autosave on its map, results played True for all 10 phases, sha256 slots identical before and after, no game process left running. Vision judgement on contact-r5-maps.png and the walked frames for the three defect maps, as listed above.
