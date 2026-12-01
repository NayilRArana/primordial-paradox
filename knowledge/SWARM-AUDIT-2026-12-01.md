# Swarm audit, 2026-12-01 (Muse Ember find and verify, plus mechanical gates)

Tool: `tools/ember_swarm_audit.py` (14 workers, resumable, backoff on 429 and 5xx, live mode so no ai_cache writes).
Raw results: `knowledge/swarm_audit/` (pass1.jsonl, pass1b.jsonl, pass2.jsonl, pass3.jsonl, confirmed.json).
Spend: 1975 calls, 1.83 USD, every call traced in `knowledge/ember_usage.jsonl` with purpose `swarm`.

## Numbers

| Stage | Count |
| --- | --- |
| Chunks sent (pass 1: 207 GML by function, 97 data, 5 flag life cycle, 65 generator tools; pass 1b: 474 small overlapping GML windows at medium reasoning) | 848 |
| Raw findings | 473 |
| After dedupe, verified by two Ember calls each (refuter plus scenario writer) | 431 |
| Rejected as ungrounded (cited file, line or id not real) | 6 |
| Rejected by both verifiers | 54 |
| Disputed (verifiers disagree) | 116 |
| Ember "confirmed" (both say REAL) | 255 |
| Pass 3 on the 277 code findings (verbatim defect quote plus guard quote check): grounded real / guard exists / unsure / rejected / no verbatim defect | 196 / 31 / 26 / 18 / 6 |

## False positive rate (the honest number)

Ember confirming Ember is not evidence. I adjudicated 26 findings that Ember called confirmed (all the data
ones that a script could settle, plus every code finding that named a checkable symbol) against the real files.
Real: 3 of 26 (about 12 percent). **False positive rate of "Ember confirmed" is about 88 percent.** The typical
false positive is "reads field X without a variable_struct_exists guard" on an internal invariant, or a claim that
an id does not exist when it does (percy_wall, quay_percy_kill, quay_morgan_kill, percy_aftermath_kill and
wessex_lane_montefiore_court all exist). Verified by mechanical check the swarm was right about nothing it could
not also be told by a script, so the durable value is the mechanical gates below. The 196 "grounded real" code
findings that I did not individually adjudicate should be treated as leads, not bugs.

## Confirmed bugs (verified by script or by reading the code)

| # | Sev | Where | What | Status |
| --- | --- | --- | --- | --- |
| 1 | M | data/items.json `salve` (starting item, 2 in the party, enemy reward) | no kind, no description, no use_lines while 56 of 57 items carry them | FIXED (backup items.json.bak-20261201-swarm, sync_data run, check_data pass) |
| 2 | L | game/scripts/pp_scene/pp_scene.gml lines 435 and 937 | pp_overworld_battle_finished takes 4 arguments, both calls pass 3 (the 4th reads as undefined, which the function tolerates) | FIXED (backup .bak-20261201-swarm; now gated by audit_gml_calls) |
| 3 | L | data/maps/all.json quay_dock_office trigger 0 (6,14) | exit trigger sits on a wall cell (collision 1), walker can never enter it | LEFT: the room is retired (tests/test_level_pass.py), so nothing can strand; listed in audit_xref KNOWN |
| 4 | L | data/encounters/all.json police_armed `talk.fallback_pool` | all three entries are the same line "Hm. Go on then." | LEFT for the police owner |
| 5 | L | data/dialogue/all.json c_urien_call, c_urien_plea, c_urien_one_bag and 13 more | speaker id `urien` (16 uses, "Urien" in 2) but portrait and art are `uriel` (3 uses); one spelling is wrong | LEFT: editorial, needs the author's call |
| 6 | L | data/flags.json dc_gate_hacked, gate_authority, gate_bluff, gate_passed, gate_truth, kronos_spared, prison_entered | defined, never set or read in data or GML (reserved hooks) | LEFT; warned by audit_xref |
| 7 | L | data/patterns kronos_hourglass, enemies deck_hound | pattern used by no enemy; deck_hound has no telegraph_line | LEFT; warned by audit_xref |

## Rejected after checking (examples)

- percy_wall and percy_fan, quay_percy_kill, quay_morgan_kill, percy_aftermath_kill, wessex_lane_montefiore_court "do not exist": they exist (audit_xref proves every referenced id resolves).
- `environment_get_variable(PP_TITLE_CAPTURE)` "unquoted": it is a `#macro` string in pp_config.gml.
- `global.pp_talk_cards` "overwrites the function": a global variable and a function are separate names in GML.
- save `slot_present`/`cache` "off by one": every use indexes slot minus 1.
- special_brew inflicts `drunk`: the status exists. pattern_pool holds ids, as the code expects.
- `sky_splitter_kirin` "missing unlock_flag": pp_ledger.gml deliberately unlocks on the equipped weapon OR the flag.
- deck_hound spare threshold 0.5 hp: the trust route (trust_to_spare 3) is the spare path.
- apply_calm_world.py `_here` "undefined": defined at pp_overworld.gml line 1067.

## New mechanical gates (the lasting result)

- `tools/audit_xref.py`: enemies to patterns, sprites, dialogue, items, status effects; roster; encounters to enemies, dialogue, scenes, flags, music, talk cards; maps (grid sizes, tile legend, spawns and triggers inside the map and not on a wall, map triggers to a real spawn of the target, scenes, dialogue, encounters, flags, shops, actors); scenes (map, start, last command end, say, setflag, branch, battle, music, sfx, actors spawned or on the map); items, powers, shop, party; GML flag literals. Warnings: dead flags (run time built names such as `kill_<id>` are understood), unused patterns and enemies. Result today: 0 errors, 9 warnings. Wired into `tools/qa_gate.py` audit stage and `tests/test_xref_integrity.py` (also proves the gate fails on a planted bad id).
- `tools/audit_gml_calls.py`: every `pp_*` call names a defined function with a legal argument count (1010 functions). Found item 2. Same gate and test.

## For other agents

Nothing in pp_police.gml, pp_battle_director.gml, pp_pause_menu.gml, enemy sprite data or the text fit tools was edited. Two tests already fail without my changes (tests/test_knife.py swing draw order, tests/test_formal_battle_constants.py menu action enum): they follow the battle director edits in progress.

## Full suite on Pine (bg_run name swarm1, run once at the end)

2946 passed, 6 failed, 8 shards-worth of skips and xfails. Two of the six were mine and are fixed and re-run locally
green: test_a_consumable_that_lost_its_heal_is_still_refused (my salve edit added `kind: heal`; the test treats the
one kindless item as the consumable, so `kind` was removed and only description and use_lines kept) and
test_no_em_or_en_dashes_anywhere (literal dashes in a constant of the swarm tool and in raw verifier output; both
scrubbed). The other four belong to the agents editing the battle director and text fit code:
test_knife (swing draw order), test_formal_battle_constants (menu action enum, seen locally), test_dialogue_v2
(box draws with the font), test_text_fit_gml (every dynamic draw fitted or exempt).
