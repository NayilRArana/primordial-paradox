# Playtest batch 2026-12-13 progress

Phase A (battle feel): done. Shared crit helper pp_battle_crit_feedback (cue, freeze 8, flash, sparkle, shake, CRITICAL HIT line for every weapon),
Master Bolt conduit (four pulses; perfect 4, good 3, graze 1, miss 0; four perfect arcs add 8 for a crit of 24), TALK on a monster is a reminder line
that spends no turn. Tests: tests/test_conduit_crit.py. Phases B, C, D pending.

## Phase B (1eadd6c): status and items
- Tripping now costs the turn 30 percent of the time (20 percent command swap, SOUL 90 percent). Jittery gives the second action (engine read only Snow before). Every status has a plain sentence, said on every application and shown as an inspect line in the command band; each party member carries a status marker (icon, turns, +N). Item menu: cursor list with counts and a plain sentence of the effect and target. Table: knowledge/STATUS-AND-ITEM-TABLE.md.
- Not proven: no real screenshot (mock PNG at D:\Remote-Inbox\pp-win\item-menu-after.png); no playtest of the trip roll. Full suite 8 failed, none in files this phase touches (build_inputs staging, cleanroom x3, demo_narration, first_fight, project dashes via ai_cache, readme_meta).
