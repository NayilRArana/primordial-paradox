# Round 3 playtest report (lane r3-playtest, brief-r3-playtest)

Status: BASELINE RUN COMPLETE. Code lanes were still editing, so this is the first run on the current tree, not the final build. A second run after the orchestrator confirms the code lanes are done is still owed.
Date: 2026-12-02 evening (Pacific).

## qa_gate full run

Command (background process, run to completion, never killed): env -u PP_META_REASONING .venv/Scripts/python.exe tools/qa_gate.py, output redirected to knowledge/round2-2026-12-02/qa_gate.log.
Result: QA GATE FAIL, audit=ok, tests=FAIL. Final line of qa_gate.log: QA_GATE_EXIT:1.
Stage results: audit stage PASS (audit=ok). Tests stage FAIL: 7 failed, 3184 passed, 49 skipped, 64 xfailed, 6 xpassed in 800.99 s (pytest exit 1 in 802 s). Checklist stage never ran because the tests stage failed and --keep-going was not given.
The 7 failures (verbatim from qa_gate.log):
- tests/test_check_data.py::test_the_output_carries_the_nes_limits_verdict
- tests/test_counterpoint_z3.py::test_turning_minimisation_off_shows_the_raw_core_is_not_minimal (known baseline, passes in isolation per FINAL-REPORT.md)
- tests/test_final_battle.py::test_party_turn_order_is_real_and_visible
- tests/test_osm_to_map.py::test_cached_place_never_re_queries_overpass (known baseline, project venv lacks requests, passes under system python per FINAL-REPORT.md)
- tests/test_quay_collision.py::test_the_generator_builds_the_committed_collision
- tests/test_r2_round2.py::test_every_enemy_has_a_reward, AssertionError; check_data output in the log shows data/enemies/all.json carrying a `drops` field the enemy schema rejects (Additional properties are not allowed, 'drops' was unexpected). This is a parallel lane edit in the tree during the run.
- tests/test_title_rebuild.py::test_every_committed_title_and_ui_sheet_is_reproduced_byte_for_byte
Note: the audit stage log carries one line "FAIL: 4 problem(s)" inside a sub check, but the stage verdict printed by qa_gate is audit=ok. The final run must be re-checked after the code lanes land, because at least one failure is from a lane edit mid run.

## Playtest driver

New file tools/play_r2_all.py. Built on tools/capture_title.py (window, key, capture), tools/pp_launch.py (idle gate, muted launch, off screen placement), tools/capture_talk_fight.py (build, LogTail, TITLE_LEG), tools/capture_hold_walk.py (direction holds). Phases:
- phase A: PP_LOAD_SLOT=1 (copied slot), quay HUD, pause menu, walk, confirm.
- phase B: PP_WARP=southampton_town_quay:start, new game, title legs, overwrite YES/NO prompt, walk toward Morgan, talk attempts.
- phase C: PP_LOAD_SLOT=2, police heat wait, pause menu, walk, confirm.
- phase D: PP_LOAD_SLOT=1, walk the pier toward Percy at the north end, talk attempts, wind gate dialogue.
Saves: all three slots backed up to D:/Temp/pp-tmp/r3-saves-backup before any phase and restored after every phase. Verified after the run: slot 1 sha256 prefix 395480c2e910, slot 2 f988f82b6218, slot 3 c5402278fa32, all RESTORED (identical to backup). Frames: 30 PNGs in D:/Temp/pp-tmp/r3-frames/. Game log per phase overwritten at build/play_r2_all_game.log; needle counts saved beside frames as *_needles.txt.
Launch rule: every launch went through pp_launch with no --force. Two launches were refused by the idle gate (desktop automation active, then input under three minutes) and were retried only after the gate allowed. Every launched game was closed afterwards (P: exit lines, code 0).

## Vision judging

Frames copied to knowledge/round2-2026-12-02/art/ as r3pt_hud_overworld.png and r3pt_pause_menu.png. Judge jobs queued through ART-JOBS.json (written only while absent, job ids judge-r3pt_hud_overworld and judge-r3pt_pause_menu, sources are repo relative png paths). The art driver consumed the file into ART-JOBS-1796283719.json and appended to ART-RESULTS.jsonl.
- judge-r3pt_hud_overworld: ACCEPT. Meta: HEAT and MERCY visible at top right, quay and platform tiles render cleanly with characters standing clear of doors and walls, no entities overlap.
- judge-r3pt_pause_menu: REJECT. Meta: ZANDER readable and HEAT 0 and MERCY - listed, but the overworld HEAT text at the top edge is clipped/cut off behind the menu. This is a real finding: the pause menu overlaps the HUD text behind it.
Gemini side of both jobs FAILED FileNotFoundError (same as every other judge job in ART-RESULTS.jsonl this session).

## Per tracker row R01 to R30

R01 NOT PLAYED. The fight_ask YES/NO prompt was never seen: needles "PP dialogue: fight_ask with" count 0 in all four phases. A YES/NO choice prompt was seen on the title screen (OVERWRITE SLOT 1? THE OLD RUN IS KEPT AS A BACKUP, cursor at NO in phaseB_001_quay_start.png), and answering YES led to autosave (PP: autosave, southampton_town_quay 24,1). Talking at the pier produced the wind gate line "* You can't cross yet." (phaseD_005_talk_percy.png), not a fight ask. Morgan was not reached: the scripted walk from quay start (24,1) ended in the plaza with no NPC in frame (phaseB_006_talk_morgan.png).
R02 NOT PLAYED. No equip screen, no gun, no trident, no Master Bolt seen. Needles "PP: equipped" and "PP: Master Bolt" count 0.
R03 PLAYED. Log line "PP: pause menu open" in phases A and C. Screenshot phaseA_002_pause_menu.png read by vision: name label at top of pause menu says ZANDER, no AESON anywhere. HP 20/20, WILL 3/3, GOLD 7, HEAT 0, MERCY -, STATUS none, Salt Salve x2.
R04 NOT PLAYED. Shop never opened. Needles "PP: shop open," "PP: shop sold" "PP: shop bought" count 0. The shopkeeper at quay (27,9) was not reached by the scripted walk.
R05 NOT PLAYED. Dealer at quay (41,18) never seen on screen. phaseB frame shows the plaza near the shop row, dealer tile not in frame.
R06 PLAYED. HEAT and MERCY visible top right in overworld frames phaseA_001_hud_overworld.png, phaseD_005_talk_percy.png and phaseB_006_talk_morgan.png. Pause menu lists HEAT 0 and MERCY - (phaseA_002_pause_menu.png). Judge job judge-r3pt_hud_overworld ACCEPT.
R07 NOT PLAYED. Percy overworld sprite seen standing at the north end of the pier in phaseD_005_percy_pages.png (one of two identical human sprites, same sheet as the hero), but no judgment of new art style was possible from this run. The art lane owns the sprites; this lane only reports what the screen showed.
R08 NOT PLAYED. No status effect seen in play.
R09 NOT PLAYED. Status list not exercised in play.
R10 NOT PLAYED as a makeover judgment. Quay frames captured (30 frames, contact sheet knowledge/round2-2026-12-02/contact-playtest.png). Judge ACCEPT covers the HUD frame tiles only: tiles render cleanly, no clipping, no overlap. The full map and background makeover was not judged frame by frame.
R11 PLAYED (limited to the quay HUD frame). Judge-r3pt_hud_overworld ACCEPT states characters stand clear of doors and walls in phaseA_001_hud_overworld.png. No door approach was scripted, so door collision itself was not tested.
R12 PLAYED (limited to the quay HUD frame). Judge-r3pt_hud_overworld ACCEPT states no entities overlap each other in phaseA_001_hud_overworld.png. Police chase separation was not exercised.
R13 NOT PLAYED. No battle transition was reached. Needle "PP: battle dissolve start" never appeared.
R14 NOT PLAYED. Percy boss intro never started (no scene, no battle). Percy seen only as an overworld sprite at the pier north end.
R15 NOT PLAYED. No brother, horizon or Dad dialogue seen. The only dialogue text captured was "* You can't cross yet."
R16 NOT PLAYED. No storm kill, no Master Bolt grant. Needle "PP: Master Bolt" count 0.
R17 NOT PLAYED. No mercy, no NHS line, no Percy heal. Needles "PP: NPC spared clean", "PP: NPC taken to hospital by the NHS", "PP: Percy mysteriously healed after the spare" count 0.
R18 NOT PLAYED. No police battle. Needle "PP: police battle over" count 0, "PP: police spawn heat" count 0 in phase C (30 s wait, slot 2 heat may be 0).
R19 NOT PLAYED in the game. Note from qa_gate instead: tests/test_r2_round2.py::test_every_enemy_has_a_reward failed because data/enemies/all.json now carries a `drops` field the schema rejects. A parallel lane is editing this; not played, not claimed.
R20 NOT PLAYED. No police simultaneous collision seen.
R21 NOT PLAYED. No clipboard dialogue read in play.
R22 NOT PLAYED. Morgan never reached, so his placement at (6,9) was not visually checked. phaseB walk ended in the plaza east of Morgan.
R23 NOT PLAYED. No Morgan battle, no transform, no rum or cutlass.
R24 NOT PLAYED. No Terrified status applied to police in play.
R25 NOT PLAYED. No Master Bolt grant banner seen.
R26 NOT PLAYED. No battle text seen, so the confirm wait was not observed. Needles "PP: battle menu, turn" count 0.
R27 NOT PLAYED. NPC palette diversity not checked; only the cover NPCs and Percy were in frame.
R28 PLAYED as a gate run. qa_gate full run completed in the background, exit code 1, audit=ok, tests=FAIL with the 7 failures listed above. Contact sheet written to knowledge/round2-2026-12-02/contact-playtest.png (1152x1080, 9 picked frames). CI not run (no push, lane rule forbids publishing). The final numbers must come from the re-run after the code lanes land.
R29 NOT PLAYED. Node usage (Pine, Kaggle, Gemini, OpenCode) is orchestrator owned; this lane ran no node. Gemini judge side failed FileNotFoundError for both playtest judge jobs, recorded above.
R30 NOT PLAYED. ANSWERS.md was not opened or verified by this lane.

## What changed, per file

- tools/play_r2_all.py: NEW playtest driver, 4 phases (A load slot 1, B warp new game, C load slot 2, D Percy pier walk), save backup and restore, needle evidence, frames to D:/Temp/pp-tmp/r3-frames/.
- knowledge/round2-2026-12-02/REPORT-r3-playtest.md: this file.
- knowledge/round2-2026-12-02/qa_gate.log: full qa_gate output, final line QA_GATE_EXIT:1.
- knowledge/round2-2026-12-02/contact-playtest.png: NEW contact sheet, 9 frames from the run.
- knowledge/round2-2026-12-02/art/r3pt_hud_overworld.png and r3pt_pause_menu.png: copies of playtest frames for the art judge driver.
- knowledge/round2-2026-12-02/ART-JOBS.json: written only while absent with 2 judge jobs, consumed by the art driver into ART-JOBS-1796283719.json (results in ART-RESULTS.jsonl).

## Exact checks run

- env -u PP_META_REASONING .venv/Scripts/python.exe tools/qa_gate.py (background, output to qa_gate.log, ran to completion)
- .venv/Scripts/python.exe tools/play_r2_all.py --phase A, --phase B (3 attempts, 2 idle gate refusals), --phase D (3 attempts), --phase C
- .venv/Scripts/python.exe tools/pp_launch.py (idle gate check before each launch)
- Save restore check: sha256 of all three slots match the backup after the run
- Vision judge jobs judge-r3pt_hud_overworld, judge-r3pt_pause_menu through ART-JOBS.json

## Result

qa_gate: FAIL, exit 1, audit ok, tests 7 failed and 3184 passed. Playtest: R03 and R06 PLAYED with screenshots and judge ACCEPT, R11 and R12 PLAYED limited to one quay frame, R28 PLAYED as the gate run above, all other rows NOT PLAYED with the reason named. Saves verified restored. Game process closed after every phase. Finding for the UI lane: the pause menu overlaps the overworld HEAT text at the top edge (judge REJECT on the pause frame). Final run still owed after the code lanes are done.
