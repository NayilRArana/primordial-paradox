# REPORT r3-fix (2026-12-02)

Status: owned tasks done. Acceptance run has 4 failures, all outside this lane's owned paths (details below).
Work only in D:/AI Agent Automations/Shared/projects/primordial-paradox. No git reset/checkout/stash/clean.
No em or en dashes in changed files (checked with grep, NO_DASHES).

## What changed per file

1. game/scripts/pp_battle_director/pp_battle_director.gml
   - Banner in pp_battle_enter_result: "* PERCY IS DEAD. THE TRIDENT PASSES TO ZANDER." changed to
     "* THE TRIDENT PASSES ON." Comment above it reworded with no member name.
   - pp_battle_roll_drop: added max_carry clamp. Reads item row max_carry (default 99), counts copies of
     that item already in _battle.actor.items, only pushes while count is below max_carry, and only
     returns the item when at least one copy was granted. Existing pp_data_find, array_push and
     ledger.items lines kept.
   - pp_equip_set: now function pp_equip_set(_row, _member = undefined). After pp_equip_owned, it
     resolves the member (explicit _member, else the row's wielder) and returns false unless
     pp_equip_wields(_row, _who) is true. One argument call sites unchanged.
   - Call sites verified: director pp_battle_equip_step at line 503 passes pp_equip_list filtered row;
     pp_pause_menu pp_pause_menu_equip_step at line 123 passes pp_equip_list filtered row. Both work
     with the optional second argument defaulting to the row wielder.

2. tools/make_quay_town.py
   - dress(): at the end, row 0 tiles that are paving (":" or ",") become the tree cycle
     "TYZ"[(x + 0) % 3], same formula as the T conversion with y=0. This makes build_all emit
     the committed row 0 (tree cycle across x 22 to 25, the street mouth) instead of ":".
   - Generator source only. Did not run it as a build step. Did not edit data/maps/all.json.

3. game/sprites_src/boss/ (new)
   - Moved boss_stance_r3.png and boss_stance_r3.json from game/sprites_src/title/ to
     game/sprites_src/boss/. Title folder no longer contains them.
   - Ran tools/sync_art.py --no-project (write): output "copied 1 png, index written, 218 animations".
     KNOWN GAP: tools/sync_art.py SOURCES does not include game/sprites_src/boss, so the write run
     DELETED game/datafiles/art/boss_stance_r3.png and removed boss_stance_r3 from
     game/datafiles/art/title_manifest.json. So the stance no longer resolves in the art index.
     sync_art.py is outside this lane's owned paths (brief: run it, not edit it), so this lane
     cannot fix it. A BOSS_SRC entry in SOURCES is needed, owned by another lane.
   - Ran tools/sync_art.py --check --no-project after the write: "art mirror is current: 218 animations",
     exit 0. That check only proves the mirror matches the folders sync_art scans; it does not prove
     boss resolves, because boss is not scanned.

4. tests/test_r3_fix.py (new)
   - Banner contains no member name, and the whole-file code scan (comments stripped, lowercased)
     contains no zander, konrad or hadrian.
   - Generator row 0 matches committed quay row 0, and the whole room matches, via
     make_quay_town.build_all() compared with quay_collision_audit.room(), as test_quay_collision does.
   - boss_stance_r3 not under sprites_src/title, present under sprites_src/boss, and still indexed
     in game/datafiles/art/title_manifest.json with the PNG in game/datafiles/art/.
   - pp_battle_roll_drop mentions max_carry; pp_equip_set mentions pp_equip_wields.

5. knowledge/round2-2026-12-02/REPORT-r3-fix.md (this file)

## Exact checks and results

Check A (my fixes in isolation), command:
  .venv/Scripts/python.exe -m pytest test_party_turn_order_is_real_and_visible
    test_the_generator_builds_the_committed_collision test_banner_contains_no_member_name
    test_generator_row_0_matches_committed_quay_row_0 test_roll_drop_mentions_max_carry
    test_equip_set_mentions_pp_equip_wields -q
Result: 6 passed in 1.91s.

Check B (boss scope, script at D:/Temp/pp-tmp/check_r3_fix_boss_scope.py):
  boss_stance_r3 not in title rebuild scope; present under sprites_src/boss
  title/ui sheets in scope: 90
Result: pass. test_title_rebuild was NOT run, per brief (orchestrator runs it).

Check C (GML audit):
  .venv/Scripts/python.exe tools/audit_gml_calls.py
Result: audit_gml_calls: 1027 function(s), 0 problem(s), exit 0.

Check D (acceptance run), command:
  .venv/Scripts/python.exe -m pytest tests/test_r3_fix.py tests/test_quay_collision.py
    tests/test_final_battle.py::test_party_turn_order_is_real_and_visible
    tests/test_r3_combat.py tests/test_r3_wire.py -q -p no:cacheprovider
Result: 4 failed, 27 passed in 2.11s.
Failures:
  - tests/test_r3_fix.py::test_boss_stance_not_under_title_and_still_indexed and
    tests/test_r3_wire.py::test_stance_image_drawn_in_intro_file: boss_stance_r3 not in art index.
    Cause: sync_art.py does not scan game/sprites_src/boss (see gap above). Outside owned paths.
  - tests/test_r3_combat.py::test_percy_dead_is_set_on_the_percy_kill_path: asserts
    "THE TRIDENT PASSES TO ZANDER" in src, which task 1 of the brief explicitly removes.
    That test file is outside owned paths, so this lane cannot update it.
  - tests/test_quay_collision.py::test_every_person_the_overworld_draws_is_as_tall_as_the_sailor:
    expects percy_ow_v2, but the wire lane changed PP_PERCY_SHEET to percy_ow_r3 in
    game/scripts/pp_overworld/pp_overworld.gml (modified in working tree by another lane).
    Outside owned paths. All other quay tests, including the generator collision test, pass.

Paste of the acceptance tail:
  FAILED tests/test_r3_fix.py::test_boss_stance_not_under_title_and_still_indexed
  FAILED tests/test_quay_collision.py::test_every_person_the_overworld_draws_is_as_tall_as_the_sailor
  FAILED tests/test_r3_combat.py::test_percy_dead_is_set_on_the_percy_kill_path
  FAILED tests/test_r3_wire.py::test_stance_image_drawn_in_intro_file
  4 failed, 27 passed in 2.11s

## Notes
- data/maps/all.json shows as modified in git status. That change predates this lane (world lane,
  line ending bulk edit). This lane did not edit it, per brief.
- No other files outside the owned list were edited by this lane. game/datafiles/art/ mirror files
  are gitignored build output regenerated by sync_art.py and by the test conftest.
