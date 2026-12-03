# Lane r3-fix brief. Repo is the cwd. Work only there. Wire, freeze, combat lanes are DONE and ended.

Rules: No em or en dashes anywhere. Never reset/checkout/stash/clean git. No credentials. Write script files, no inline python -c or heredocs. Python is .venv\Scripts\python.exe. TEMP is D:\Temp\pp-tmp. Report: knowledge\round2-2026-12-02\REPORT-r3-fix.md. Write it early. The check that found these: knowledge\round2-2026-12-02\qa_gate.log (7 failed) plus isolated reruns.

You own ONLY these paths:
- game\scripts\pp_battle_director\pp_battle_director.gml
- tools\make_quay_town.py (EDIT the generator source only; do not run it as a build step, the test runs build_all itself)
- game\sprites_src\title\boss_stance_r3.png and boss_stance_r3.json (move them out, see task 3)
- game\sprites_src\boss\ (new directory for the moved stance files)
- tests\test_r3_fix.py (new)
- knowledge\round2-2026-12-02\REPORT-r3-fix.md
You may RUN tools\sync_art.py (not edit it) to refresh the art mirror after the move.

Tasks:
1. test_final_battle.py::test_party_turn_order_is_real_and_visible fails because the code search lowercases pp_battle_director.gml and forbids the words zander, konrad, hadrian. The r3-combat banner line "THE TRIDENT PASSES TO ZANDER." trips it. Reword the banner so no member name appears (for example "THE TRIDENT PASSES ON.") and check the whole file for any other member name in code or comments you touched. Do not edit the test.
2. test_quay_collision.py::test_the_generator_builds_the_committed_collision fails: the generator still emits ':' floor tiles at quay row 0 positions (22,0) to (25,0), the committed data now has the T/Y/Z tree cycle there (world lane fix, REPORT-r3-world.md). Edit tools\make_quay_town.py so build_all emits the same row 0 tiles as the committed data/maps/all.json. Read the generator section that builds row 0 first. Do not edit the test, do not edit data\maps\all.json.
3. test_title_rebuild.py fails: game\sprites_src\title\boss_stance_r3.png is a committed sheet that tools\art\rebuild_title.py cannot reproduce (it is an AI image, not generator output). Move boss_stance_r3.png and its .json sidecar from game\sprites_src\title\ to game\sprites_src\boss\ (a directory the rebuild test does not scan), then run tools\sync_art.py to refresh the mirror and confirm boss_stance_r3 is still in game\datafiles\art\ and in the art index, so the game draw in pp_battle_draw_field still resolves. Prove it with tools\sync_art.py --check --no-project.
4. Reviewer suspects (REPORT-r3-review-combat.md findings 3 and 5): (a) pp_battle_roll_drop pushes drop copies with no max_carry check while pp_shop_buy enforces it. Clamp the grant: read the item row max_carry and only push copies while the bag count for that item is below max_carry. (b) pp_equip_set checks pp_equip_owned but not pp_equip_wields, so the wield gate lives only in pp_equip_list. Add a pp_equip_wields check in pp_equip_set as well, keeping the existing return behaviour for valid equips. Verify both live call sites still work (director equip list path and pp_pause_menu path, which both pass filtered rows).
5. Tests in tests\test_r3_fix.py: banner contains no member name; generator row 0 matches committed quay row 0 (call make_quay_town.build_all and compare, as the test does); boss_stance_r3 not under sprites_src/title and still indexed; roll_drop mentions max_carry; pp_equip_set mentions pp_equip_wields.

Acceptance: tests\test_r3_fix.py, tests\test_quay_collision.py, tests\test_final_battle.py::test_party_turn_order_is_real_and_visible, tests\test_r3_combat.py, tests\test_r3_wire.py all pass. Paste output. NOT run: test_title_rebuild (slow, orchestrator runs it). End report with: what changed per file, exact check, result.
