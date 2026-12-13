# Playtest batch 2026-12-13 progress

Phase A (battle feel): done. Shared crit helper pp_battle_crit_feedback (cue, freeze 8, flash, sparkle, shake, CRITICAL HIT line for every weapon),
Master Bolt conduit (four pulses; perfect 4, good 3, graze 1, miss 0; four perfect arcs add 8 for a crit of 24), TALK on a monster is a reminder line
that spends no turn. Tests: tests/test_conduit_crit.py. Phases B, C, D pending.

## Phase B (1eadd6c): status and items
- Tripping now costs the turn 30 percent of the time (20 percent command swap, SOUL 90 percent). Jittery gives the second action (engine read only Snow before). Every status has a plain sentence, said on every application and shown as an inspect line in the command band; each party member carries a status marker (icon, turns, +N). Item menu: cursor list with counts and a plain sentence of the effect and target. Table: knowledge/STATUS-AND-ITEM-TABLE.md.
- Not proven: no real screenshot (mock PNG at D:\Remote-Inbox\pp-win\item-menu-after.png); no playtest of the trip roll. Full suite 8 failed, none in files this phase touches (build_inputs staging, cleanroom x3, demo_narration, first_fight, project dashes via ai_cache, readme_meta).

## Phase C: petty officer removed, objectives page
- quay_officer encounter, map marker and overworld sprite case are gone; monsters are 4 (gull, rats, knot, wave); Master Bolt counted set is 5 (Morgan plus the 4). Flags kill_quay_officer and dealt_quay_officer stay registered so old saves load; they count nothing. The enemy and dialogue rows for petty_officer stay in data unused. No police or heat code reads quay_officer (police scale by the police_ id prefix).
- Objectives page: dim rule between quests, a star on the first open quest, headers MAIN QUEST / SIDE: MASTER BOLT / SIDE: TOWN, NEXT lines that name the next concrete step. Mock PNG at D:\Remote-Inbox\pp-win\objectives-after.png (a drawn mock, not the engine).
- Tests: 874 passed in the quay, encounter, map, flag, ledger, calm, monster, objective, battle subset. Not proven: real screenshot, in-engine playthrough.
