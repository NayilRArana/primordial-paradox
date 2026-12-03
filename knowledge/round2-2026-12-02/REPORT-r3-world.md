# REPORT r3-world (2026-12-02 lane)

Status: DONE with one outside lane failure noted for the orchestrator (see Check invoked).

## Visual audit list (R10, data side)

Ran tools/check_maps.py (it prints only the top level type and keys of
data/maps/all.json, so it is not a real audit) plus my own audit script
files D:\Temp\pp-tmp\audit_maps.py, audit_quay.py, audit_r10.py,
audit_r10b.py, audit_r10c.py and audit_repo.py (the repo's own
tools/map_audit.py). Findings and verdicts:

1. Quay top row paving notch. Tiles (22,0) to (25,0) were ':' floor
   class with collision 1. The repo audit reports these as blocked_floor
   and the R2 style test only tolerates them at y=0 as an edge guard.
   FIXED (see below). The rest of row 0 is a T/Y/Z tree canopy border,
   so the paving strip was a light notch in the tree line above the
   arrival street. Before: ':' at (22,0),(23,0),(24,0),(25,0). After:
   'Y','Z','T','Y', continuing the T/Y/Z cycle by x mod 3 (verified
   against every other T/Y/Z tile in row 0). Collision row 0 unchanged
   (still all '1'). The repo audit blocked_floor list for the quay is
   now empty.
2. Quay crane tiles (39,26) to (42,26), 'U','J','J','J', prop class,
   collision 0. Checked data/tile_classes_quay_v2.json: U is crane_hook
   and J is crane_jib, both plane "above". Walkable is correct, the hero
   walks under the jib. NOT a bug, no change.
3. Montefiore blocked doors. 18 door class tiles at x7 to 9, y3 to 8,
   all collision 1. tools/map_audit.py check_readability states a
   blocked door is meant to be confirmed, not walked onto, so this is
   not a readability bug. NOT changed.
4. Montefiore halls_floor chars in solid areas (28 tiles). The class
   names there are sheet pattern groups, not walkability semantics, and
   the repo audit reports no readability finding for that map. NOT
   changed.
5. Halls car park unreachable floor strip at (0,10) to (0,13), chars
   '5','5','5','6', collision 0, separated by a wall at x1. This IS an
   audit finding (reachability, 4 unreachable floor tiles). It cannot
   be fixed under the R10 rules: changing the chars to wall class
   would create a phantom_wall finding (walkable wall) and keeping
   collision identical is required. Left for the orchestrator: needs a
   collision edit or a class change outside the owned files.
6. Ship maps. ship_small and ship_cabin read clean in the repo audit
   (reachability 0, readability clean). The (18,7) door with collision
   '2' is the story blocked exit to ship_cabin behind story_flag
   ship_door_open, with its map trigger at the same tile. Ship dock
   office, drive, street and court maps: palettes all valid, no
   missing legend chars, no blocked spawns or markers.
7. Palettes. Every map room_palette exists in data/room_palettes.json
   sets (deck_day, ship_cabin, quay_night, office_night, drive_night,
   halls_day, street_rain, halls_court_day, halls_carpark_day) and
   every palette_indices entry is within 0 to 53. No palette fix
   needed. No battle background png file was touched.

## R22 Morgan placement

Morgan moved in data/maps/all.json from (6,9) facing right to (23,31)
facing down. (23,31) is tile 'j', floor class, collision 0, on the
bridge corridor x22 to 24, one tile north of the storm wind gate
triggers at (22,32),(23,32),(24,32) (scene quay_bridge_wind, touch,
condition !morgan_resolved). The player crosses that corridor to reach
the gate, so blocking now reads as intentional. Encounter, dialogue
quay_morgan_thanks, scene quay_morgan_encounter, done_flag
morgan_spared, gone_flag morgan_killed and calm_hide are identical.
No position pins inside data/maps/all.json referenced (6,9) for
Morgan (all rails lists are empty). Pins outside my owned files that
still say (6,9) and need an orchestrator update:
tests/test_demo_shots.py (test_the_arrival_leg_ends_beside_morgan...)
pins (6,9) and now fails, and tests/test_map_style.py line 328 also
pins (6,9) but still passes because its room fixture is built by
make_quay_town and does not read all.json actors. I did not edit
either file (outside my owned list).

## R27 deterministic NPC looks

Problem found: pp_overworld_ped_draw drew the frame in the trigger
row's look field, but pp_pedestrian_pick in pp_ledger.gml (not owned)
picked the battle encounter from the world step count, tile and a
running counter, so the battle sprite did not match the drawn frame,
and the two fight ask paths used the row's generic id
walk_soton_student for all 8 quay markers.

Palette measurement (script files D:\Temp\pp-tmp\measure_palettes.py
and measure_palettes2.py, PIL over game/datafiles/art): ped_ow_v1.png
is 480x16, 30 horizontal frames. Frames 8 and up carry one accent
cloth colour each and frames 0 to 6 carry none. Naive accent colour
matching between the battle big sprites and the overworld frames only
recovers 4 of 22 designed frames, because the battle sprites share
skin, hair and outline colours. So the authored mapping is used, not a
re-measured one: art/make_pedestrians.py LOOKS order with
look_index = 8 + roster index, whose cloth colours match the measured
frame accents exactly (for example frame 8 measured (0,0,188) against
LOOKS #0000bc, frame 9 (248,56,0) against #f83800, frame 15
(0,88,248) against the Pompey blue).

Change in game/scripts/pp_overworld/pp_overworld.gml only:
- New function pp_overworld_ped_look(_tr): an explicit look in the
  row wins, otherwise a hash of the trigger id and its tile in the
  range 8 to 29. No random stream, no step count.
- New function pp_overworld_ped_encounter_for_look(_look): frames 8
  to 29 map to walk_soton_student through walk_crane_op in authored
  order, "" outside that range.
- New function pp_overworld_ped_encounter(_tr): the frame decides,
  falling back to the trigger id.
- pp_overworld_ped_draw now calls pp_overworld_ped_look.
- pp_overworld_fire, the touch ask and the confirm ask now start the
  frame's encounter. pp_pedestrian_pick remains only as the fallback
  inside pp_overworld_fire for a frame outside 8 to 29 (it is still
  referenced, so tests/test_calm_world.py keeps passing).
- Dealer untouched: pp_overworld_draw_actors still forces frame 7.

## What changed, per file

- game/scripts/pp_overworld/pp_overworld.gml: added pp_overworld_ped_look,
  pp_overworld_ped_encounter_for_look, pp_overworld_ped_encounter;
  ped draw uses pp_overworld_ped_look; fire and both fight ask paths
  use pp_overworld_ped_encounter.
- data/maps/all.json: Morgan (6,9) facing right becomes (23,31) facing
  down; quay row 0 tiles (22,0) to (25,0) ':' become 'Y','Z','T','Y'.
  The whole file diff against the pre edit working tree is exactly
  those 4 lines (the two unicode escapes were restored to their
  original form). No map size changed.
- data/characters/: no change needed. The dealer actor already has no
  look field, which test_r2_round2 pins.
- tests/test_r3_world.py: new file, 8 tests.
- knowledge/round2-2026-12-02/REPORT-r3-world.md: this report.

## Check invoked

Commands run from the project root with .venv\Scripts\python.exe:

1. ".venv/Scripts/python.exe" -m pytest tests/test_r3_world.py tests/test_r2_round2.py -q
   Result: 26 passed, 1 failed. All 8 new tests pass. The failure is
   tests/test_r2_round2.py::test_every_enemy_has_a_reward, which
   asserts no enemy row has a "drops" field. data/enemies/all.json is
   outside my owned files and I never edited it; a script file
   (D:\Temp\pp-tmp\check_enemies.py) comparing HEAD against the
   worktree shows HEAD has 0 enemy rows with drops and the worktree
   has all 38 (a parallel lane's R19 work). Not fixable inside my
   owned paths, reported here for the orchestrator.
2. ".venv/Scripts/python.exe" -m pytest tests/test_r2_round2.py -q
   --deselect tests/test_r2_round2.py::test_every_enemy_has_a_reward
   Result: 18 passed, 1 deselected.
3. ".venv/Scripts/python.exe" -m pytest tests/test_map_style.py
   tests/test_calm_world.py -q
   Result: 32 passed, 3 xfailed.
4. ".venv/Scripts/python.exe" -m pytest tests/test_demo_shots.py -q -k morgan
   Result: 1 failed (the (6,9) pin, outside owned files, see R22),
   1 passed.
5. Size dump before (D:\Temp\pp-tmp\audit_maps.py at session start)
   and after (D:\Temp\pp-tmp\sizes.py): ship_small 20x15,
   ship_cabin 16x15, southampton_town_quay 48x45, quay_dock_office
   20x15, drive_m4_corridor 160x24, wessex_lane_montefiore 16x15,
   southampton_high_street 16x30, wessex_lane_montefiore_court 32x24,
   halls_car_park 32x24. Identical before and after. Row and column
   lengths verified in test_map_sizes_unchanged.

## Result

R27, R22 and the quay half of R10 are done in my owned files with
tests passing. Two items need the orchestrator: the R2 drops failure
in data/enemies/all.json and the (6,9) pin in tests/test_demo_shots.py.
The car park unreachable strip needs a collision decision.
