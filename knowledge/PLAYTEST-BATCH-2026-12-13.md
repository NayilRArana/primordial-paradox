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

## Phase E: Southampton first wave and Berners-Lee nods 1 to 7
- Names (ids, flags, saves untouched): Quay Gull, Woolhouse Rat (13 column plate limit), Pier Knot, Double Tide, each with new intro lines and its own TALK reminder lines (enemy field talk_reminder, then the standing rule line). Double Tide follows the fact check: tide comes in, hangs about, comes in again; "rises, stalls, rises"; never "twice".
- Text on existing props (no new tile art): Dancing Man chalkboard, Red Funnel calm line (new trigger field calm_id, PP-18 untouched), ferry timetable board, no ball games, gull bin, Unilink stop (no number), Woolston chain.
- Held back: Titanic plaque, cruise liner, horn, Hythe Pier Warden, Mayflower link (not approved); new tile art for vane, wall stub, scarf, masts (needs the tile pipeline; vane and scarf text would not match the art); Wool House wording kept to "brewery cat" only.
- Nods landed: 1 notice board (14,14) beside Telephone House; 2 lamp-post (19,23) web.is.for.everyone.test; 3 Registry door (29,7) 404; 4 Data Pod description on the blue container (38,28); 5 Telephone House door (13,14) public terminal; 6 Soton Student talk page; 7 Web Science plaque (21,7) and the named plaque beside the dock office door (31,25). Nod 8 untouched.

## Phase D: Mollie Dunn (Solent student NPC)
- Text from knowledge/solent-npc-jokes.md word for word (a one page look line from its Look entry opens visit 1), reflowed from 38 to the real 28 column box; second-visit and after-storm lines as written. The engine ends a beat at a goto target, so the 8 jokes run as three visits (6, 6 and 5 pages, one GO ON hop each); BYE skips the rest of that visit. Flags mollie_1 to mollie_3; after visit 3 she says the second-visit line; once the storm is calm she says the after-storm line.
- She stands on Town Quay at (39,9), facing left, by the open square next to the Solent Student walker at (36,9). The map has no Solent gates or East Park Terrace (the High Street map is a 16 by 30 corridor with one actor), so this is the nearest fitting spot. New actor kind "student" draws pedestrian look 9 (the Solent student). No shop: her prices stay as jokes in the text.
- Not proven: no in-engine view of the sprite, the choice box or the three-visit flow; the umbrella and clipboard are only in the text.
