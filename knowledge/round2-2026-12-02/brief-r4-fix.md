# Lane r4-fix brief. Repo is the cwd. Work only there. All earlier lanes are DONE and ended except the playtest lane, which does not touch your files.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r4-fix.md. Write it early. qa_gate2 failures are in knowledge\round2-2026-12-02\qa_gate2.log (7 failed, 3218 passed).

You own ONLY these paths:
- tests\test_quay_flow.py
- data\scenes\all.json
- tools\make_car_park.py (EDIT the generator source only; do not run it as a build step, the test runs the functions itself)
- tools\check_build_inputs.py
- tests\test_r4_fix.py (new)
- knowledge\round2-2026-12-02\REPORT-r4-fix.md

Tasks:
1. Morgan scene start (real bug, not a test bug): tests\test_quay_flow.py::test_an_actor_stands_on_a_walkable_tile_the_hero_can_reach[morgan] fails because data\scenes\all.json scene quay_morgan_encounter start is (7,9), near Morgan's OLD position. Morgan is now at (23,31) in data\maps\all.json. Move the scene start to a talking tile next to Morgan (read reach_tiles logic in the test: it must be a walkable tile adjacent to the actor, reachable from spawn). Keep everything else in the scene identical. Also update tests\test_quay_flow.py::test_morgan_is_top_left_and_percy_is_on_the_bridge: rename it to reflect the new placement (Morgan on the bridge corridor at the wind gate) and assert his new position (23,31) plus Percy still on the pier. Read the whole test first; change only what the Morgan move requires.
2. Car park generator stale: tests\test_car_park.py has two failures, test_the_car_park_generator_is_current and test_the_car_park_spends_no_art_the_sheet_does_not_carry. The freeze lane changed data\maps\all.json halls_car_park strip at (0,10) to (0,13) to wall chars A,B,B,A with collision 1, but tools\make_car_park.py still generates the old floor strip. Edit the generator so its output matches the committed map (read the paint/map_row functions and the test first). Do not edit data\maps\all.json, do not edit tests\test_car_park.py. If test_the_car_park_spends_no_art fails for a different reason, diagnose it in your report with the output; fix only what is in your owned files.
3. Build input checker: tests\test_battle_draw.py::test_the_build_input_checker_names_every_folder_the_mirror_reads fails because tools\sync_art.py now mirrors game\sprites_src\boss (BOSS_SRC, added for boss_stance_r3) but tools\check_build_inputs.py ART_SOURCES does not name it. Add the boss folder to ART_SOURCES with a comment in the style of the list. Do not edit the test.

Acceptance: tests\test_quay_flow.py, tests\test_car_park.py, tests\test_battle_draw.py::test_the_build_input_checker_names_every_folder_the_mirror_reads, and tests\test_r4_fix.py all pass. Paste output. End report with: what changed per file, exact check, result.
