# Round 2 final report, round 4 run, 2026-12-03

Run 4 worked the coordinator Round 4 orders in BRIEF.md. Lanes ran inline by the orchestrator because the spawn driver was not alive and the delegate budget was 0/2, with the same briefs and file ownership as brief-r4-*.md. No em or en dashes anywhere.

## What round 4 shipped

- Pine fix (R28): tests/test_r3_world.py::test_look_to_encounter_mapping_matches_the_authored_frame_order read art/make_pedestrians.py, which the Pine zip does not ship (pine_offload.py INCLUDE has no art/). The test now parses the shipped GML table pp_overworld_ped_encounter_for_look at pp_overworld.gml:871, same assertions, nothing weakened. New tests/test_r4_pine.py pins the shipped set. Pine verify-r4: test_r3_world 8 passed, 0 failed on Pine. The original verify-r3 failure is green.
- Art conversion fix (R07, R14, R23): tools/make_r3_art.py now uses per-character palettes (pirate red #A80020 from the NES palette, navy, Zander light blue, Percy navy and brown), nearest neighbour pixel grid downscale instead of LANCZOS, boss stance split by figure with its own palette per figure, and 9 colours for battle sheets instead of 5. Morgan navy clipboard removed by regenerating the source through ART-JOBS (r4_morgan_navy.png, both hands empty). Wired pirate is now red coat and black hat, boss stance is Zander blond light blue and Percy beard navy, navy hands empty. Vision on wired frames and contact-r4.png: all three recognisable by hair, face, coat colour and hat.
- Percy overworld (R07): rebuilt at 16x16 with navy, ginger, white and trident grey, nes_check ok, at parity with the hero sheet. At 16 px the face, beard and trident prongs cannot survive for any character, hero included, and the 16 px height is pinned by tests/test_quay_collision.py, which is not in this lane's files. R07 Percy stays PARTIAL for that reason only. Evidence: contact-r4-percy.png.
- Maps (R10, R19): R19 verified true from code with file and line for the drops field, pp_battle_roll_drop, the call site and the FOUND banner. R10 judged frame by frame on data renders of 6 maps in contact-r10.png: halls_car_park PASS, montefiore_court PASS with warnings, quay WARNING, high_street WARNING, drive_m4_corridor FAIL as rendered, montefiore FAIL as a map frame. ship_small, ship_cabin and quay_dock_office are NOT PLAYED and NOT RENDERED (render_map_shot has no ship_interior_tiles). R10 stays PARTIAL.

## Gates (command output)

- qa_gate_r4: 3 failed, 3240 passed, 49 skipped, 64 xfailed, 6 xpassed in 971 s. Log: knowledge/round2-2026-12-02/qa_gate_r4.log. The 3 failures: test_counterpoint_z3 (passes isolated), test_osm_to_map (passes under system python, venv lacks requests), and test_meta_client cache replay (passes with PP_META_REASONING unset, proved env pollution in this shell). All three are not regressions from round 4 files.
- Pine r4-final2: exit 0. Shard 0: 1015 passed, 0 failed. Shard 1: 1033 passed, 0 failed. Shard 2: 1011 passed, 1 failed (test_r4_art split test read a 1.1 MB source the Pine zip drops over the slim cap; fixed to a synthetic image, local 6 passed, Pine verify-r4art 6 passed, 0 failed). Log: knowledge/round2-2026-12-02/pine-r4b.log.
- tools/check_data.py: all files pass. audit_gml_calls: 1027 functions, 0 problems. audit_xref: 0 errors. check_assets_complete: 0 missing. check_text_fit: 2777 strings, 0 offenders.
- Build: BUILD PASS via tools/integration_build.py (Igor compiled, game not run). tools/run.ps1 with Compile was blocked by shell policy in this run.
- New tests: test_r4_pine 3, test_r4_art 6, test_r4_percy 6. All pass locally and on Pine where run.
- Line endings: git diff --stat for game, tests and tools is sane (4 PNGs, 1 test file, make_r3_art.py, 2 new tools, 3 new tests). Knowledge swarm_audit and ember_usage noise from other lanes was left uncommitted.

## PARTIAL rows and concrete blockers

- R07 Percy overworld: face, beard and trident prongs cannot survive 16 px. Blocker: needs Nayil to lift the 16 px pin in tests/test_quay_collision.py so Percy can be 24 tall, or accept hero parity.
- R10 maps: houses weird confirmed on quay and high street (flat repeated facades). Ship broken cannot be judged: no ship is visible in any render and the three ship and office maps cannot be rendered by the tool. Drive corridor preview is black void and noise, which may be a preview slice. Blocker: needs an in-game playtest pass over all nine maps, especially drive_m4_corridor, ship_small, ship_cabin and quay_dock_office.
- R28: no playtest in round 4, every map NOT PLAYED in game. CI not run: no push, Nayil pushes.

## Spend

Budget cap: stop at an estimated 32 USD from Nayil's 137.69 USD balance. Round 4 used 1 image edit job and 2 failed judge jobs through the ART-JOBS driver, plus Pine compute (about 0.05 USD across the r4 runs in the Pine result files) and orchestrator text. Image and judge spend is negligible against the cap. No balance readout exists in the shell.

## Nayil must do

1. Push the local commit on branch ember-hackathon, then read CI through the GitHub API.
2. Decide on Percy overworld sprite size (R07 blocker above).
3. Look at contact-r4.png, contact-r4-percy.png and contact-r10.png, and do an in-game pass over the nine maps (R10 blocker above).

## Evidence files

- knowledge/round2-2026-12-02/TRACKER.md (R07, R10, R14, R19, R23, R28 updated), REPORT-r4-pine.md, REPORT-r4-convert.md, REPORT-r4-percy.md, REPORT-r4-maps.md
- knowledge/round2-2026-12-02/contact-r4.png, contact-r4-percy.png, contact-r10.png, qa_gate_r4.log, pine-r4.log, pine-r4b.log, ART-RESULTS.jsonl
- knowledge/round2-2026-12-02/art/r4_morgan_navy.png, r10-frames/
