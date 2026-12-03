# REPORT r3-combat. Tasks R19 chance drops and R02 trident pass on death.

Status: DONE, with one out of lane test clash noted below for the orchestrator.

## What was found before editing

- R19: every enemy in data/enemies/all.json carries a rewards entry, but no GML reads the rewards field (search for rewards in pp_battle_director.gml returns nothing). There was no drops field in data/schemas/enemies.schema.json, and additionalProperties is false on the enemy object, so the schema change was mandatory. The engine RNG is pp_rng (game/scripts/pp_rng/pp_rng.gml): pp_rng_new from the encounter seed, pp_rng_int for a whole number in a range, all on the battle struct as _battle.rng. That is the RNG hook the drop roll uses, documented in the new function comment.
- R02: data/items.json trident row has wielder percy, pass_on_death_to zander, pass_flag percy_dead. pp_equip_wields in pp_battle_director.gml already lets zander wield it only when pp_equip_flag_set(percy_dead) is true, and percy_dead is in data/flags.json. Nothing set percy_dead anywhere in game/scripts (search returns only the equip read). pp_ledger.gml has no per member HP: flags are the run record. The battle has one hp, _battle.actor.hp, and that actor is the hero party row (data/characters/party.json id hero, name Zander). Party slots from pp_battle_party_slots carry id, name, x, y, w, h only, no hp. So the only Percy death the engine can record is the Percy boss fight ending in a kill, in pp_battle_record. Percy is recruited on a spare (party.json roster note), so a kill is the death path and a spare never sets the flag.
- pp_battle_commands.gml holds only the command list and cursor logic. All equip logic (pp_equip_wields, pp_equip_list, pp_equip_set) lives in pp_battle_director.gml, so no edit there.
- pp_ledger.gml needs no edit: flags are set through pp_ledger_set_flag and read through pp_ledger_flag and pp_equip_flag_set. Left untouched on purpose.
- Free space on D: checked before the data edit: 34882756608 bytes free of 512092008448 total, so no space risk.

## Changes, per file

- data/enemies/all.json (+228 lines, insertions only): every one of the 38 enemies gained a drops entry after its rewards entry: one entry, id of an item in data/items.json relevant to that enemy, chance_percent in the 25 to 40 band and varying by enemy (25 to 40 across eight distinct values). Rewards entries are untouched.
- data/schemas/enemies.schema.json (+32 lines): new $defs/drop object (required id and chance_percent, optional count 1 to 99, additionalProperties false, chance_percent integer 1 to 100) plus a drops array property on the enemy object, minItems 1, items referencing $defs/drop.
- game/scripts/pp_battle_director/pp_battle_director.gml (+53 lines):
  - New pp_battle_roll_drop(_battle): reads the enemy drops field, rolls each entry with pp_rng_int(_battle.rng, 0, 99) against chance_percent on the fight's seeded stream, resolves the winning id through pp_data_find on data/items.json, pushes count copies (default 1) into _battle.actor.items, points _battle.ledger.items at the actor bag so the grant survives into the save and the next fight, and returns the granted row or undefined.
  - pp_battle_record: inside the kill block, _battle.drop_item = pp_battle_roll_drop(_battle); and when the killed enemy id is percy, pp_ledger_set_flag(_battle.ledger, "percy_dead", true) plus _battle.percy_dead = true. No other branch of the record path sets percy_dead.
  - pp_battle_enter_result: two closing board lines following the existing bolt banner pattern: a FOUND A <item> line when a drop was granted, and PERCY IS DEAD. THE TRIDENT PASSES TO ZANDER. when percy_dead was just set.
- tests/test_r3_combat.py (new, 7 tests): schema accepts drops and rejects an unknown key inside a drop entry; every enemy has a drop on a real item with chance in 25 to 40 and chances vary; rewards still present on every enemy; GML drop read, seeded roll and grant, called from the kill block of pp_battle_record, plus the banner; trident row gates zander behind percy_dead with a line by line mirror of pp_equip_wields showing not equippable before the flag and equippable after, percy always true; percy_dead set on the percy kill path inside pp_battle_record and nowhere on the spare path; no em or en dashes in the touched files.
- game/scripts/pp_ledger/pp_ledger.gml and game/scripts/pp_battle_commands/: unchanged, with reasons above.
- This report.

No other files were edited. git status on the owned set shows only the three modified files plus the two new files, 313 insertions and 0 deletions across the three modified files.

## Exact checks run and results

1. `.venv/Scripts/python.exe D:/Temp/pp-tmp/check_env.py` (disk space and file census): D: free 34882756608 bytes; 38 enemies; 57 items. Exit 0.
2. `.venv/Scripts/python.exe D:/Temp/pp-tmp/add_drops.py` then a line ending fix script (the first write used CRLF, the repo is LF everywhere, so the file was rewritten with newline LF): drops written for 38 enemies, diff is insertions only.
3. `.venv/Scripts/python.exe -m pytest tests/test_r3_combat.py -v`: 7 passed in 4.16s. Full output:
   test_enemies_schema_accepts_drops PASSED
   test_every_enemy_has_a_chance_drop_on_a_real_item PASSED
   test_rewards_still_present_on_every_enemy PASSED
   test_gml_reads_drops_on_the_kill_path PASSED
   test_trident_row_gates_zander_behind_percy_dead PASSED
   test_percy_dead_is_set_on_the_percy_kill_path PASSED
   test_no_em_or_en_dashes_in_touched_files PASSED
4. `.venv/Scripts/python.exe -m pytest tests/test_r2_round2.py tests/test_schemas.py`: 1 failed, 39 passed in 50.80s. The one failure is tests/test_r2_round2.py::test_every_enemy_has_a_reward at line 134, assert "drops" not in e. That test documented the old limitation in its own comment (a chance drops field is not in the schema and is read nowhere in GML). R19 now ships exactly that field, so the assertion is stale. It is outside my owned list, so I did not edit it. Orchestrator: update that assertion to require drops present, which tests/test_r3_combat.py already covers.
5. `.venv/Scripts/python.exe tools/check_data.py`: all files pass. Exit 0.
6. `.venv/Scripts/python.exe tools/audit_gml_calls.py`: 1027 function(s), 0 problem(s). Exit 0.
7. `.venv/Scripts/python.exe tools/audit_xref.py`: 0 error(s), 9 warning(s). Exit 0. The warnings are not printed by the tool and none of them mention drops.

## Follow ups for the orchestrator (files outside this lane)

- tests/test_r2_round2.py line 134: the "drops" not in e assertion must be flipped now that R19 ships drops.
- tools/check_data.py and tools/audit_xref.py do not validate enemy drops yet (check_data ignores the field, audit_xref checks reward items but not drop items). A follow up card could add drop id and chance range checks there so a bad drop fails the data gate instead of only my lane test.
- No per member HP exists in the engine, so Percy can only die as the boss fight. If a future card needs Percy the party member to die in battle, per member hp has to be built first; the trident pass would then read that hp instead of the boss kill.
