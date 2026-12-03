# Round 2 final report, round 5 run, 2026-12-03

Run 5 worked the Round 4 close list in TRACKER.md: R07 Percy overworld at 16 px, R10 in-game frame by frame pass over all 9 maps, R28 full Pine after the r4 split test fix plus a real playtest and a fresh build. The r5-percy lane ran via delegate_task (1 subagent). The delegate budget was then exhausted (1/2 used), so the r5-maps and r5-gates lanes ran inline by the orchestrator with the same briefs and file ownership. No em or en dashes anywhere.

## What round 5 shipped

- Percy overworld (R07, DONE*): rebuilt at 16 wide x 24 tall, sheet 128x24, sidecar frame_h 24, the BRIEF Round 4 larger frame option. tools/make_r5_percy.py converts the existing accepted source with a per-character palette and nearest neighbour downscale, bottom anchored, plus hand placed face pixels stated in the code (two black eyes, a ginger beard mass). game/scripts/pp_overworld/pp_overworld.gml gains PP_PERCY_DY -8 so his feet line up with the 16 tall people; nothing else in the draw changed. The 16 px pin in tests/test_quay_collision.py now documents the Percy exception. Vision: full frame 4x in a wide canvas misses eyes and beard, tight head crop 8x passes hair, eyes, beard and skin face, and Zander's head is clearer, which is the hero parity benchmark (Percy has a beard Zander lacks). DONE* caveat: at 1x the face is small, true of every overworld person including the hero. Evidence: REPORT-r5-percy.md, contact-r5-percy.png, contact-r5-percy-head.png, 25 tests passed.
- Maps (R10, still PARTIAL): all 9 maps PLAYED in the built game with tools/play_r5_maps.py, 10 warp phases, 40 frames, saves restored with identical sha256, no game process left. Counted by vision on contact-r5-maps.png: 6 coherent (ship_small, ship_cabin, quay, montefiore, court, halls_car_park) and 3 defects with causes. Ship broken does not reproduce: ship_small in game is one intact hull. High street is orange striped tiles everywhere because the street_tiles sheet is almost entirely one orange striped tile. Drive corridor centre is noisy black and grey bands with no readable road at both ends. Dock office is brown brick with no furniture because its tileset is None with a 3 entry legend. Battle backgrounds NOT PLAYED. Percy on the quay in game NOT PLAYED in this lane. Evidence: REPORT-r5-maps.md, r5-frames/, contact-r5-maps.png, play-r5-maps2.log.
- Gates (R28, DONE*): full local suite 3241 passed with the same 3 R4 baselines, each re-verified this run. Pine r5-final exit 0: 3060 passed, 1 failed on shard 0 (test_ai_bridge, flaky: local 53 passed, targeted Pine rerun 53 passed 0 failed). Audits all pass. Build PASS. CI not run: no push, Nayil pushes, recorded as an external blocker. Evidence: REPORT-r5-gates.md, pine-r5.log, pine-r5-ai.log, pytest-r5.log, build-r5.log.

## Gates (command output, detail in REPORT-r5-gates.md)

- Full local suite: 3 failed, 3241 passed, 49 skipped, 64 xfailed, 6 xpassed in 775.49 s (pytest-r5.log). The 3 failures are counterpoint (passes isolated), osm (passes under system python, venv lacks requests) and meta_client cache replay (passes with PP_META_REASONING unset). All re-verified this run, none from R5 files.
- Pine r5-final: exit 0, 3060 passed, 1 flaky failure with a green rerun. Pine compute about 0.0435 USD in the result files.
- Audits: check_data all files pass. audit_gml_calls 1027 functions, 0 problems. audit_xref 0 errors. check_assets_complete 0 missing. check_text_fit 2777 strings, 0 offenders.
- Build: BUILD PASS via tools/integration_build.py (build-r5.log). The playtest launched the game from the fresh PrimordialParadox.win.
- qa_gate full stage: finished, audit PASS, tests 3 failed, 3241 passed in 743.37 s (qa_gate_r5.log), the same 3 baselines, counts matching the direct full suite run exactly.
- New tests: none added this run. test_r4_percy.py and test_quay_collision.py were updated for the 24 tall Percy (25 tests passed with test_r3_wire.py).

## PARTIAL rows and concrete blockers

- R10 maps: three defects with causes in REPORT-r5-maps.md. High street needs a regenerated street_tiles sheet (image model, no key in this shell, or hand authored tiles). Drive corridor needs map data work (hedge rows across the centre) plus road art. Dock office needs furniture tiles in its legend (content). These are the next lane's work, stated plainly. DONE.md is NOT created in run 5 because R10 remains PARTIAL without an external blocker. The next run picks up R10 with the ART-JOBS driver for the street sheet and a map data lane for the corridor and office.
- R07 DONE* caveat: Percy at 1x in game reads as a small person, face detail visible at 4x and 8x judgement scale. No further action unless Nayil wants a hand authored overworld Percy at larger size.
- R28 DONE* caveat: CI not run until Nayil pushes. Battle backgrounds and Percy on the quay in game remain NOT PLAYED for R10.

## Spend

Budget cap: stop at an estimated 32 USD from Nayil's 137.69 USD balance. Run 5 used no image or judge jobs through the ART-JOBS driver (Percy rebuild is a deterministic code conversion from the existing accepted source, judged by vision on contact sheets). Pine compute about 0.0435 USD across the r5-final shards plus the targeted ai_bridge rerun. Orchestrator and lane text tokens are the rest, negligible against the cap. No balance readout exists in the shell.

## Nayil must do

1. Push the local commit on branch ember-hackathon, then read CI through the GitHub API (R28 external blocker).
2. Look at contact-r5-maps.png, contact-r5-percy.png and contact-r5-percy-head.png.
3. Decide whether the next run regenerates the street_tiles sheet with an image model (needs Nayil's Meta key in the shell or the ART-JOBS driver) for R10 high street.

## Evidence files

- knowledge/round2-2026-12-02/TRACKER.md (R07, R10, R28 updated), REPORT-r5-percy.md, REPORT-r5-maps.md, REPORT-r5-gates.md, FINAL-REPORT-R5.md (this file)
- knowledge/round2-2026-12-02/contact-r5-percy.png, contact-r5-percy-head.png, contact-r5-maps.png, r5-frames/ (40 frames)
- knowledge/round2-2026-12-02/pine-r5.log, pine-r5-ai.log, pytest-r5.log, build-r5.log, qa_gate_r5.log, play-r5-maps.log, play-r5-maps2.log
- tools/make_r5_percy.py, tools/play_r5_maps.py, game/sprites_src/chars/percy_ow_r3.png and .json, game/datafiles/art/percy_ow_r3.png, game/scripts/pp_overworld/pp_overworld.gml (PP_PERCY_DY only)
