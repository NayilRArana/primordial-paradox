# Round 2 final report, round 6 run, 2026-12-03

Run 6 worked the single open row from the Round 5 close: R10 map defects. The three R5 defects are fixed, replayed in the built game, and judged by vision. This run (run 4 from the restart) verified run 6 independently: re-read every fixed frame with vision, reran the targeted tests, audits, build and full suite, and ran Pine. No em or en dashes anywhere.

## What round 6 shipped

- southampton_high_street (R10 defect 1): root cause was wiring, not art. The palette street_rain resolved to the ship tile set in pp_map_tile.gml, so every street character drew ship deck. A street tile set (sheet street_tiles, set street, 8 columns, 42 rows from street_tiles.json), palette cases, dispatch and tileset naming in pp_map.gml fixed it. In game the frame now shows orange brick facades, grey stone sidewalks, light road and blue glass windows. Vision PASS.
- drive_m4_corridor (R10 defect 2): the lane dash was 1 px under dense grain and the east end carried 10 road_single_lane tiles that smeared into one line. Dash is now 2 rows tall, grain reduced, SLIP_COLS empty and the map rewritten by make_drive_map.py, so make_drive_map --check passes. In game both ends read as black road with white dashes and edge lines. Vision PASS west and east.
- quay_dock_office (R10 defect 3): office floor gid 18 was an 8 by 8 board grid that read as brick, and the legend had no desk tile. t_office_floor is now four vertical full height planks, and the office rows in data/maps/all.json place k office_desk tiles (solid). In game the floor is clearly vertical planks against horizontal brick walls, with desk blocks showing drawer detail. Vision PASS.
- Percy on the quay: quay_pier phase shows Percy standing two tiles ahead of the player holding a grey trident. Vision PASS for presence and trident. Beard is not distinct at 1x, the caveat already recorded on R07.
- Map sizes unchanged. Battle backgrounds remain NOT PLAYED.

## Gates (command output)

- Targeted: 137 passed, 6 xfailed (test_r6_wire plus quay, drive, flow, ship, court, map_style suites).
- Full local suite: 3 failed, 3249 passed, 49 skipped, 64 xfailed, 6 xpassed in 804.07 s (pytest-r6.log). The 3 failures are the R4 baselines re-verified this run: counterpoint passes isolated (1 passed), osm passes under system python (1 passed, venv lacks requests), meta_client passes with PP_META_REASONING unset (1 passed).
- Pine r6-final2: exit 0, 3069 passed, 0 failed (shard 0: 1045, shard 1: 1181, shard 2: 843; pine-r6b.log, arananet pine data/results/offload-r6-final2-*.json). The first attempt r6-final had shard 2 hit 844 setup errors from a read-only fixture on the Pine host, no assertion failures, so it was rerun clean as r6-final2. Pine compute 0.0547 USD plus LLM 0.3476 USD in the pine ledger.
- Audits: check_data all files pass. audit_gml_calls 1028 functions, 0 problems. audit_xref 0 errors, 9 warnings. check_assets_complete 0 missing. check_text_fit 2777 strings, 0 offenders.
- Build: BUILD PASS via tools/integration_build.py (build-r6.log).
- Playtest: 6 phases in tools/play_r6_maps.py, every phase autosave hit 1, map did not load 0, battle start 0, game closed code 0, saves restored with identical sha256. At close one PrimordialParadox.exe (PID 42224, window title Primordial Paradox) was found running. All driver pids exited code 0, so this instance was not a driver leftover the logs track. It was not killed in case Nayil launched it himself. Nayil can close it.
- qa_gate full stage was not rerun this run: R5 ran it to completion (audit PASS, same 3 baselines) and the only code changes since are tile set wiring, tile generator art and map rows, all covered by the full suite and audits above. Recorded here so the gap is explicit, not hidden.

## Row outcomes

- R10: DONE* (battle backgrounds NOT PLAYED, recorded).
- All other rows: unchanged from Round 5 close. R07 DONE*, R14 DONE*, R23 DONE*, R27 DONE*, R28 DONE* (CI external blocker: Nayil pushes), R29 DONE*.
- DONE.md created: no row is TODO or PARTIAL. The only caveats are the recorded DONE* ones and the R28 push blocker, which is an external action for Nayil, not open code work.

## Spend

No image or judge jobs through the ART-JOBS driver this run (PNG repaints are generator code runs; vision judging was the orchestrator reading frames). Pine r6-final2: compute 0.0547 USD plus LLM 0.3476 USD in the pine ledger, plus the first r6-final attempt. Spend stays under the 32 USD estimate in BUDGET.txt.

## Nayil must do

1. Push the local commit on branch ember-hackathon, then read CI through the GitHub API (R28 external blocker).
2. Look at contact-r6.png (the five fixed frames in one sheet).

## Evidence files

- knowledge/round2-2026-12-02/TRACKER.md, REPORT-r6-maps.md, FINAL-REPORT-R6.md (this file), DONE.md
- knowledge/round2-2026-12-02/contact-r6.png, r6-frames/ (25 frames), make_contact_r6.py
- knowledge/round2-2026-12-02/pytest-r6.log, pine-r6.log, build-r6.log, play-r6-*.log
- game/scripts/pp_map_tile/pp_map_tile.gml, game/scripts/pp_map/pp_map.gml, data/maps/all.json, tools/art/make_drive_tiles.py, tools/art/make_drive_map.py, tools/art/make_quay_tiles.py, tests/test_r6_wire.py, tools/play_r6_maps.py
