# REPORT r16 (2026-12-04)

Scope kept: only the owned files. pp_battle_director.gml, pp_police.gml, pp_overworld.gml, data/status_effects.json, data/patterns/all.json, data/maps/all.json (two rows: the Solent trigger and quay collision row 26), data/dialogue/all.json (Solent lines only), tests/test_r16_full_list.py, ANSWERS-r16.md, this report, and diag_r16_*.py scripts. No em or en dashes in any change. No credentials read. No game window launched, NOT PLAYED. Zander sprite and other accepted art untouched. pp_ledger.gml needed no change: civilian kills and the calm clock already live there and in pp_police.gml. data/enemies/all.json needed no change. ART-JOBS.json was not created: no bullet sprite was missing, only sizes mismatched their existing sprites.

## Per item verdict

1. Fear from heat 3, short and scaling, foes keep fighting. DONE. pp_battle_fear_turns returns 0 below heat 3, then heat minus 1 (2, 3, 4). Terrified only at heat 4 and up for 1 turn. Frightened data duration 99 to 4. Evidence: tests/test_r16_full_list.py fear tests, 3 tests.
2. Heat decays after a quiet period, sparing or not engaging. DONE. Existing pp_police_heat_of and pp_police_heat_tick already did this and are now pinned by tests. Evidence: heat decay test.
3. Why is the gull frozen. DONE, explained in ANSWERS-r16.md from code. Markers never move their tile, the gull only flapped. Fix: draw only bob in pp_overworld_side_marker_draw. Evidence: gull test.
4. Police do not always start battle, contact must work either side. DONE. Chase revert narrowed to grace and battle requested cases. Evidence: police contact test plus GML pin.
5. Dog Unit bark bark bullets have no art, bullet art in general. DONE. 81 pattern frames resized to their sprite frame width, including all 8 police_dog_charge BARK BARK frames. Automated check over all 27 patterns. Evidence: 2 bullet tests.
6. Intro text skips before it can be read. DONE. pp_battle_step_message now waits for a fresh confirm press when after_message is "menu". Evidence: intro test with model.
7. Equip menu not intuitive. DONE. Full width highlight bar on the selected row, held tag beside the name. Evidence: equip test.
8. Battle item should say what it does, and mid battle reequip. DONE. Item description drawn in pp_battle_draw_sub. EQUIP command verified visible in the menu table and free (no turn spent). Evidence: item and equip tests.
9. NPCs should disappear once killed. DONE. Permanent marker clock, enemy _killed flag, actor destroyed, kill flag checked in draw and hidden gates. Evidence: NPC test.
10. Solent student NPC, where is he. DONE. Tile 36,9 on southampton_town_quay, east south east from the quay start at 24,1. Now stands from the start. Original jokes with correct facts (Solent post 1992, University of Southampton redbrick at Highfield). Web search was available, no posts copied. Evidence: Solent test.
11. Percy clips into buildings, comprehensive clipping check. DONE. Sweep over all maps found and fixed 4 prop tiles on quay row 26 (collision 0 to 1). Percy tile 23,37 and all neighbours are floor. Evidence: clipping test.

## Checks run

Command: .venv/Scripts/python.exe -m pytest tests/test_r16_full_list.py -q. Result: 13 passed.

Command: .venv/Scripts/python.exe -m pytest tests/test_police.py tests/test_police_lifecycle.py tests/test_police_wanted.py tests/test_battle_equip.py tests/test_battle_draw.py tests/test_battle_hud.py tests/test_battle_morgan.py tests/test_morality.py tests/test_intro_skip.py tests/test_r12_invisible_wall_and_zander.py tests/test_check_data.py -q. Result: 182 passed, 2 xfailed, 2 failed. The 2 failures are prior lane tests that pin the superseded rules: test_morality.py test_fear_statuses_and_tiers_are_data_driven asserts the old kill tier fear rule, and test_police_wanted.py test_civilians_present_after_percy_on_both_routes asserts every pedestrian trigger condition is percy_resolved, which the Solent findable fix intentionally breaks for one row. Both files are outside the owned list, so they were not edited. Orchestrator should update them to the R16 rules.

Command: .venv/Scripts/python.exe -m pytest tests/test_status_effects.py tests/test_dialogue_box_roles.py tests/test_dialogue_spacing.py tests/test_dialogue_v2.py tests/test_map_audit.py -q. Result: 53 passed.

Full suite not run, orchestrator does that.

## Changed

game/scripts/pp_battle_director/pp_battle_director.gml: fear from heat, intro Z gate, item description, equip highlight. game/scripts/pp_police/pp_police.gml: chase contact either side. game/scripts/pp_overworld/pp_overworld.gml: killed NPC gone, Solent visible from start, gull bob. data/status_effects.json: frightened 99 to 4. data/patterns/all.json: 81 frame sizes matched to sprites. data/maps/all.json: Solent trigger id and condition, quay row 26 collision. data/dialogue/all.json: Solent lines. tests/test_r16_full_list.py: 13 tests. knowledge/round2-2026-12-02/ANSWERS-r16.md and REPORT-r16.md: new. knowledge/round2-2026-12-02/diag_r16_*.py: exploration and fix scripts.

## Not done

Nothing in the brief is NOT DONE. Two prior tests now fail because they assert the old rules this brief replaces, listed above with file and test names.

## Orchestrator addendum 2026-12-04 (correction, item 11)
The quay row 26 collision change (0 to 1 at x 39 to 42) was WRONG and has been reverted in data/maps/all.json. Reason: data/tile_classes_quay_v2.json puts the crane jib and hook tiles (U, J) on the ABOVE plane with solid False. The player walks under them by design (R12 audit said the same). Making them solid broke the generator pins (test_quay_collision, test_r3_fix, test_quay_v2_wire), created a 1 tile pinch at (39,27) and (40,27) per test_map_style, and contradicted the class file. The R16 sweep test used the legend word "prop" instead of the class file, so it flagged overhead tiles. test_r16_full_list.py now reads the class file and exempts above plane tiles on the quay. Percy clipping: his tile (23,37) and all four neighbours are floor, and his sheet draws 8 px up into floor, so no building clip was found there. The other 10 R16 items stand as reported.
