# REPORT r3 review world (2026-12-02 lane)

READ ONLY review. No game, data or test file was edited. Probe scripts written outside the repo at
C:\Users\naran\AppData\Local\hermes\profiles\gamedev\cache\scratch\r3_review_probe.py and
r3_review_morgan.py. This report is the only file written inside the repo.

## Findings

### CONFIRMED BUG 1. Explicit ped look is returned unclamped, pp_overworld_ped_look bypasses its own 8 to 29 contract

File: game/scripts/pp_overworld/pp_overworld.gml line 852.
Code: `if (variable_struct_exists(_tr, "look")) return _tr.look;`
The header comment at lines 845 to 846 promises the look is "in the per type frame range 8 to 29" and
that frames 0 to 6 and 7 (dealer) are "never handed out here". Line 852 hands out whatever the row says,
unchecked, to pp_overworld_ped_draw at line 894. A row with look 7 would dress a pedestrian as the dealer,
a look of 30 or more would draw past the last frame of the 30 frame ped_ow_v1 sheet (480x16 px), and a
negative look would draw a negative frame. It would also feed pp_overworld_ped_encounter_for_look an
out of range frame.

Proof (simulated GML logic in r3_review_probe.py, mirroring lines 851 to 886 exactly):
look 0 returns 0, look 7 returns 7, look 30 returns 30, look 99 returns 99, look -1 returns -1, and in
every case the encounter falls back to the trigger id. The function body has no clamp, no range check and
no test pins the explicit branch: tests/test_r3_world.py only ever mirrors the hash branch.

Scope of the bug: no current real actor hits it. All 8 pedestrian triggers in data/maps/all.json carry an
explicit look and every one is in range (8, 9, 10, 11, 12, 13, 14, 15), and no actor anywhere in the file
has a look field. So CLEAN on live data, CONFIRMED as a latent logic bug on the next data edit.

### CONFIRMED BUG 2. The pp_pedestrian_pick fallback in pp_overworld_fire is dead code

File: game/scripts/pp_overworld/pp_overworld.gml lines 882 to 886 and 969 to 970.
pp_overworld_ped_encounter returns pp_overworld_ped_encounter_for_look result when non empty, otherwise it
returns string(_tr.id). It can never return "". Therefore the guard at line 970,
`if (_enc == "") _enc = pp_pedestrian_pick(_world, _trigger);`, can never fire. The comment at lines 966
to 968 ("pp_pedestrian_pick stays as the fallback for a frame outside the per type range") is false:
that branch is unreachable.

Effect: on the out of range edge from Bug 1, all three call sites (fire at line 969, the touch fight ask
at line 1254, the confirm fight ask at line 1333) start the fight with the trigger id. All 8 quay
pedestrian triggers share the id walk_soton_student, so the battle sprite would be the soton student no
matter what frame was drawn, which is exactly the mismatch R27 was supposed to remove. On live data the
frame is always in range, so the mismatch does not occur today.

Proof: r3_review_probe.py prints "ped_encounter can NEVER return '' because fallback returns trigger id;
pp_overworld_fire 'if _enc==\"\"' branch is dead". tests/test_calm_world.py still passes because it only
asserts the string pp_pedestrian_pick appears in the fire body, not that the branch is reachable.

### SUSPECT 1. Unreported halls_car_park tiles and collision change sits inside the reviewed diff

File: data/maps/all.json, git diff -w against HEAD, halls_car_park section.
The diff changes rows at (0,10) to (0,13): tile chars 5, 5, 5, 6 (legend floor) become A, B, B, A (legend
wall) and the collision at those 4 tiles changes 0 to 1. That is 8 changed lines (4 tile rows, 4 collision
rows). REPORT-r3-world.md says the opposite: item 5 of the audit list says this strip was "Left for the
orchestrator: needs a collision edit or a class change", and the changed files section says "The whole file
diff against the pre edit working tree is exactly those 4 lines" (Morgan 3 lines plus quay row 0, 1 line).
Against HEAD the file carries 12 changed lines, not 4. Attribution cannot be proven from an uncommitted
tree, so this may be a parallel lane's pre existing edit, but as the diff stands the lane report is
inaccurate about what is in it and the orchestrator must confirm the owner of this hunk before it lands.

The change itself looks correct. A and B are wall class in the same map legend, collision 1 matches, the
x=1 column beside the strip is already A, B, B, A wall with collision 1, there is no spawn, trigger or
actor on those 4 tiles, and tools/map_audit.py now reports no unreachable tiles for halls_car_park (see
checks below). No size changed. A correct fix, reported as not fixed.

### SUSPECT 2. Unreported Percy sheet change inside the reviewed GML diff

File: game/scripts/pp_overworld/pp_overworld.gml, git diff against HEAD, one line.
`#macro PP_PERCY_SHEET "percy_ow_v2"` became `"percy_ow_r3"`. REPORT-r3-world.md never mentions it, and the
lane did not own a sheet swap. Both percy_ow_v2.png and percy_ow_r3.png exist in game/datafiles/art, so
nothing is missing and no check failed over it, but the reviewed diff contains a change outside the three
tasks and outside the report. Same attribution caveat as Suspect 1.

### SUSPECT 3. The hashed look branch is never exercised by real data

All 8 quay pedestrian triggers carry an explicit look, so pp_overworld_ped_look always takes the line 852
branch in game today. The hash branch (lines 853 to 861) is only exercised by tests/test_r3_world.py, which
mirrors the arithmetic in Python rather than running GML. Determinism of the hash is therefore proven by
mirror only, not by a run of the game. Low risk: the mirror is line for line, and the hash body contains
no random and no step count read, confirmed by reading lines 851 to 861.

### CLEAN 1. R27 on real actors

pp_overworld_ped_look never returns a frame outside 8 to 29 for any pedestrian trigger that exists in
data/maps/all.json: 8 triggers, looks 8 to 15, every trigger id is a valid encounter id in
data/encounters/all.json. pp_overworld_ped_draw is only called for marker triggers (line 1409), never for
actors, so Morgan and other actors are unaffected by the ped look. The dealer remains forced to frame 7
in pp_overworld_draw_actors, and no actor has a look field. The three fight paths all call
pp_overworld_ped_encounter, so frame, touch ask and confirm ask agree on live data.

### CLEAN 2. R22 Morgan at (23,31), encounter intact

Full Morgan row against HEAD: only x 6 to 23, y 9 to 31, facing right to down change. dialogue
quay_morgan_thanks, scene quay_morgan_encounter, done_flag morgan_spared, gone_flag morgan_killed,
calm_hide true and kind sailor are identical to HEAD. quay_morgan_thanks exists in data/dialogue/all.json
and quay_morgan_encounter is referenced in data/scenes/all.json. His tile (23,31) is char j, legend floor,
collision 0, and all four neighbours (23,30), (23,32), (22,31), (24,31) are floor with collision 0, so
the player can stand beside him from any side. A flood fill from the 4 quay spawns reaches (23,31) and
all 813 walkable tiles, so he is reachable and nothing got boxed in. No trigger or actor shares (23,31).
The wind gate triggers at (22,32), (23,32), (24,32) are untouched by the diff.

### CLEAN 3. R10 quay row 0, collision untouched, no size change

git diff -w on data/maps/all.json shows exactly one quay tile change: row 0 at x 22 to 25, ':' becomes
Y, Z, T, Y, continuing the T/Y/Z cycle. Comparing every collision row HEAD against worktree for
southampton_town_quay: zero rows differ, row 0 stays all '1' across 48 tiles. Row by row tile comparison
shows row 0 is the only changed tile row. Every map in the file keeps its HEAD width and height and the map
id set is identical, so no map size changed anywhere. tools/map_audit.py on the quay reports walkable 813
with no unreachable and no blocked_floor line, matching the test assertion that the blocked floor list is
now empty.

## Checks run

All from the project root with .venv\Scripts\python.exe, no inline python, no heredocs.

1. `.venv/Scripts/python.exe -m pytest tests/test_r3_world.py tests/test_map_style.py tests/test_calm_world.py -q`
   Result: 40 passed, 3 xfailed.
2. `.venv/Scripts/python.exe -m pytest tests/test_demo_shots.py -q -k morgan`
   Result: 2 passed, 26 deselected. The (6,9) pin failure reported in REPORT-r3-world.md no longer fails;
   a parallel lane has updated tests/test_demo_shots.py since.
3. `.venv/Scripts/python.exe tools/map_audit.py` (the tool has no per map argument, it audits every map and
   prints one section per map; output/ is gitignored)
   southampton_town_quay 48x45 walkable=813 score=44, pinch tiles 12, longest walk 12, no unreachable, no
   blocked_floor. halls_car_park 32x24 walkable=483 score=78, pinch tiles 26, no unreachable line, which
   confirms the strip from Suspect 1 is gone.
4. Probe script r3_review_probe.py: enumerated all 8 pedestrian triggers (looks 8 to 15, all valid
   encounter ids, none out of range), compared HEAD against worktree for quay tiles and collision row by
   row (only row 0 tiles, zero collision rows differ), compared halls_car_park tiles and collision (rows
   10 to 13 at x 0), confirmed no map size changed, simulated the GML look and encounter logic for look
   0, 7, 30, 99 and -1 (all returned unclamped, all fell back to the trigger id, fallback branch dead),
   and confirmed both percy_ow_v2.png and percy_ow_r3.png exist in game/datafiles/art.
5. Probe script r3_review_morgan.py: Morgan full row, tile and neighbours, flood fill reachability
   (813 of 813 walkable tiles reachable from spawns, (23,31) reachable), dialogue and scene ids exist,
   car park strip has no spawn, trigger or actor on it.

## Verdicts

R27: SUSPECT. Works on all live data, but the explicit look branch is unclamped (Bug 1) and the documented
pp_pedestrian_pick fallback is unreachable (Bug 2), so the first out of range data edit silently restores
the sprite mismatch the task removed.
R22: CLEAN. Walkable tile, reachable from spawn, encounter, dialogue and flags byte identical to HEAD.
R10: CLEAN on the quay scope. Row 0 fix is exactly 4 tiles, collision identical everywhere, no size
changed. The halls_car_park collision hunk in the same diff (Suspect 1) is a correct fix that the lane
report denies making, and the Percy sheet line (Suspect 2) is outside the task and the report, so both
need an owner confirmed by the orchestrator before commit.
