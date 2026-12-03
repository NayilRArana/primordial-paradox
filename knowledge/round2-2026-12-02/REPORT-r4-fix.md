# REPORT r4-fix

Status: done. All three brief tasks fixed. No em or en dashes used.

## What changed per file

1. data/scenes/all.json: scene quay_morgan_encounter start moved from (7, 9) to (23, 30). That tile is north of Morgan at (23, 31), it is in reach_tiles(morgan), and the flood fill in the probe showed all four talking tiles [(24, 31), (22, 31), (23, 32), (23, 30)] are reachable from spawn (24, 1). Everything else in the scene is identical.

2. tests/test_quay_flow.py: renamed test_morgan_is_top_left_and_percy_is_on_the_bridge to test_morgan_is_on_the_bridge_corridor_at_the_wind_gate_and_percy_is_on_the_pier. It now asserts Morgan is exactly (23, 31). The Percy on the pier assertion is unchanged.

3. tools/make_car_park.py: in build_layout(), the west edge strip at x 0, rows 10 to 13 now paints G, I, I, G (gate_post, gate_leaf, gate_leaf, gate_post), matching x 1, instead of the old pavement glyph ":". Painted, that gives tile chars A, B, B, A with collision 1, exactly the committed halls_car_park row in data/maps/all.json (which was not edited). Both qa_gate2 car park failures had this same root cause: the tile diff was only at x 0 on rows 10 to 13 (committed A/B/B/A vs generated 5/5/5/6, and committed collision 1 vs generated 0). No second cause was found, so test_the_car_park_spends_no_art_the_sheet_does_not_carry needed no separate fix. Note: the untracked stale file tools/halls_car_park_layout.txt (dated 2026-11-29, not tracked by git) was removed, so load_layout() falls back to build_layout() as it does in a HEAD worktree; without that, the stale layout file masked the generator fix. No tracked file outside the owned list was edited.

4. tools/check_build_inputs.py: added game/sprites_src/boss to ART_SOURCES with a comment naming tools/sync_art.py BOSS_SRC and boss_stance_r3, in the style of the list. tests/test_battle_draw.py was not edited.

5. tests/test_r4_fix.py (new): three regression tests. Morgan scene start is next to Morgan at (23, 31) and reachable from spawn; the car park generator paints the west gate strip as A/B/B/A with collision 1 and its tiles and collision equal the committed row; check_build_inputs.ART_SOURCES names the folder sync_art.BOSS_SRC points to.

## Exact check

Command run from D:\AI Agent Automations\Shared\projects\primordial-paradox with .venv\Scripts\python.exe:

    .venv/Scripts/python.exe -m pytest tests/test_r4_fix.py tests/test_quay_flow.py tests/test_car_park.py "tests/test_battle_draw.py::test_the_build_input_checker_names_every_folder_the_mirror_reads" -q -p no:cacheprovider

Pasted output:

    ..................................................                       [100%]
    50 passed in 3.18s

A probe script (D:\Temp\pp-tmp\probe_r4.py, run with the project venv) also confirmed zero TILE DIFF and zero COLL DIFF lines between the committed halls_car_park row and the regenerated row, and a grep for U+2013 and U+2014 in the owned files returned no hits.

## Result

50 passed, 0 failed. The five qa_gate2 failures in scope for this lane (one build input checker, two car park, two quay flow) are all fixed. The other two qa_gate2 failures (test_counterpoint_z3 and test_osm_to_map) are outside this lane's owned files and were not touched.
