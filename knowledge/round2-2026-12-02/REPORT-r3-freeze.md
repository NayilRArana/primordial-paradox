# REPORT r3-freeze (2026-12-02)

Scope kept: only tests/test_r2_round2.py, tests/test_demo_shots.py, game/scripts/pp_pause_menu/pp_pause_menu.gml, data/maps/all.json, tests/test_r3_freeze.py, this report. No git reset, checkout, stash or clean. No inline python, scripts were written to scratch files.

## 1. Enemy drops (tests/test_r2_round2.py)
test_every_enemy_has_a_reward flipped. It now requires drops on every one of the 38 enemies: each drop row id must name a shipped item in data/items.json and chance_percent must be in the 1 to 100 band. The original rewards assertion is kept unchanged. The shipped drop rows use keys id and chance_percent, so the test reads those keys.

## 2. Morgan pin (tests/test_demo_shots.py)
Arrival leg pin updated from (6, 9) to (23, 31). Only that pin changed. data/maps/all.json quay actor morgan is at (23, 31) facing down, scene quay_morgan_encounter.

## 3. Pause HEAT row (game/scripts/pp_pause_menu/pp_pause_menu.gml)
File: pp_pause_menu.gml. Function: pp_pause_menu_draw (line 268). HEAT was drawn at y 64 and MERCY at y 72. Both moved down one 8 px font row, to y 72 and y 80, and every line below moved down 8 px with them (STATUS 88, ITEMS 104, item rows from 120, scroll arrows, calm line 184, hint 200), same 8 px font and same 8 px spacing. Window is drawn at (8, 8) with height 26 tiles, bottom at 216, so the hint at 200 with 8 px height still fits inside. New check in tests/test_r3_freeze.py parses the HEAT draw y from the GML and asserts y >= 8 (one full font row from the top) and MERCY is exactly one row below HEAT.

## 4. Halls strip (data/maps/all.json)
Before, halls_car_park tiles (0,10) to (0,13) were 5,5,5,6 (legend floor) with collision 0, separated by x1 chars A,B,B,A (legend wall, collision 1). Changing chars alone would leave collision 0 wall drawn tiles, which map_audit reports as phantom_wall, and reachability reads collision, so unreachable walkable tiles would remain. Chosen fix: chars changed to the x1 wall chars A,B,B,A AND collision changed 0 to 1 on those four tiles, so the strip is wall in both layers. Map size unchanged: halls_car_park is still 32x24, tiles 24 rows of 32, collision 24 rows of 32.

Audit before (tools/map_audit.py):
== halls_car_park (B1 CAR PARK: Montefiore Halls reception forecourt) 32x24  walkable=487  score=114
  unreachable walkable tiles: 4
  pinch tiles: 30
  unrewarded dead ends: 2

Audit after (tools/map_audit.py):
== halls_car_park (B1 CAR PARK: Montefiore Halls reception forecourt) 32x24  walkable=483  score=78
  pinch tiles: 26

After: no unreachable walkable tiles line, no walkable tiles drawn as wall line (no phantom_wall), no unrewarded dead ends line. Walkable dropped by exactly the four strip tiles (487 to 483).

Note: running tools/map_audit.py also regenerated knowledge/MAP-AUDIT.md and output/map_audit/ overlays. That regeneration is a tool side effect outside the owned list, reported here, not edited by hand.

## Acceptance checks, exact commands and output
Command: .venv/Scripts/python.exe -m pytest tests/test_r3_freeze.py -q
Output: 2 passed in 1.66s

Command: .venv/Scripts/python.exe -m pytest tests/test_r2_round2.py -q
Output: 19 passed in 1.26s

Command: .venv/Scripts/python.exe -m pytest tests/test_demo_shots.py -k morgan -q
Output: 2 passed, 26 deselected in 0.95s

Command: .venv/Scripts/python.exe -m pytest tests/test_map_style.py -q
Output: 21 passed, 3 xfailed in 1.68s

## What changed per file, exact check, result
- tests/test_r2_round2.py: drops assertion flipped to require drops with shipped item id and chance_percent 1 to 100, rewards kept. Check: pytest tests/test_r2_round2.py. Result: 19 passed.
- tests/test_demo_shots.py: Morgan pin (6,9) to (23,31) only. Check: pytest tests/test_demo_shots.py -k morgan. Result: 2 passed.
- game/scripts/pp_pause_menu/pp_pause_menu.gml: pp_pause_menu_draw HEAT 64 to 72, MERCY 72 to 80, lines below down 8 px. Check: pytest tests/test_r3_freeze.py heat test parses the draw y and asserts >= 8. Result: passed.
- data/maps/all.json: halls strip chars to A,B,B,A and collision 0 to 1 at (0,10) to (0,13). Check: tools/map_audit.py before and after plus pytest tests/test_map_style.py. Result: unreachable 4 to none, no phantom wall, walkable 487 to 483, test_map_style 21 passed 3 xfailed.
- tests/test_r3_freeze.py: new file, two tests (HEAT y >= 8 with MERCY one row below; halls strip wall legend and collision 1 with size 32x24). Check: pytest tests/test_r3_freeze.py. Result: 2 passed.
- knowledge/round2-2026-12-02/REPORT-r3-freeze.md: this report.
