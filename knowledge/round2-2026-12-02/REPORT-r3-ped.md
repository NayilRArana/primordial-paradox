# REPORT r3 ped (2026-12-02 lane)

Owned paths only: game/scripts/pp_overworld/pp_overworld.gml, tests/test_r3_ped.py, this report. No git reset, checkout, stash or clean. Python was .venv/Scripts/python.exe from the project root. No em or en dashes in any owned file (checked by script, dash_check_bad=[]).

## Bug 1, unclamped explicit look, fixed

pp_overworld_ped_look now reads: if (variable_struct_exists(_tr, "look") && _tr.look >= 8 && _tr.look <= 29) return _tr.look;
An explicit look outside 8 to 29 falls through to the deterministic hash branch, which always returns 8 to 29. The header comment now states that rule, so the promise that frames 0 to 6 and 7 (dealer) are never handed out, and nothing past the last frame of the 30 frame sheet, is true.

## Bug 2, dead pp_pedestrian_pick fallback, fixed

pp_overworld_ped_encounter now returns pp_overworld_ped_encounter_for_look(pp_overworld_ped_look(_tr)) directly, so an out of range frame returns "" instead of the trigger id. The pp_pedestrian_pick fallback now exists at all three call sites, each guarded by an empty check, so no site can start a fight or ask with an empty encounter id:
1. pp_overworld_fire: if (_enc == "") _enc = pp_pedestrian_pick(_world, _trigger);
2. Touch fight ask: if (_touch_enc == "") _touch_enc = pp_pedestrian_pick(_world, _here);
3. Confirm fight ask: if (_confirm_enc == "") _confirm_enc = pp_pedestrian_pick(_world, _target);
pp_pedestrian_pick is still referenced in pp_overworld_fire, keeping tests/test_calm_world.py green. The old comment claiming the fallback could fire is now true.

## Tests

tests/test_r3_ped.py (new, 5 tests) mirrors the GML line for line: explicit look 8 to 15 returns unchanged; explicit look 0, 7, 30, 99, -1, -50 all fall through to the hash and land in 8 to 29 and equal the no look hash; ped_encounter_for_look returns "" for out of range frames and the authored encounter (frame 8 walk_soton_student to frame 29 walk_crane_op) for in range frames; ped_encounter body no longer returns string(_tr.id); all three call sites contain the pp_pedestrian_pick fallback and no site passes the raw ped_encounter result to a fight or ask.

## Checks

Exact check: .venv/Scripts/python.exe -m pytest tests/test_r3_ped.py tests/test_r3_world.py tests/test_calm_world.py -q
Result: 24 passed in 1.83s, exit 0. Output pasted below.
Also ran C:/Users/naran/AppData/Local/hermes/profiles/gamedev/cache/scratch/r3ped_dashcheck.py: dash_check_bad=[], clamp_line=True, pick_fallbacks=3, ped_encounter_calls=4 (1 definition plus 3 call sites).

```
........................                                                 [100%]
24 passed in 1.83s
```

Note: git diff on pp_overworld.gml against HEAD also carries the earlier R3 world lane hunks and the Percy sheet line flagged as Suspect 2 in the review report. Those predate this lane and were not touched here.

What changed per file:
- game/scripts/pp_overworld/pp_overworld.gml: clamp on the explicit look branch, header comment updated, ped_encounter returns "" out of range, pp_pedestrian_pick fallback added at the touch and confirm fight ask sites.
- tests/test_r3_ped.py: new, 5 tests mirroring the GML.
- knowledge/round2-2026-12-02/REPORT-r3-ped.md: this report.
Exact check: .venv/Scripts/python.exe -m pytest tests/test_r3_ped.py tests/test_r3_world.py tests/test_calm_world.py -q
Result: 24 passed, 0 failed.
