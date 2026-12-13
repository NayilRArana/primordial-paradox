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

## Phase F: playtest of 21c3c36 (four issues)
- 1 Trident crit. Landed figures (same enemy, no defence in the engine, both party multipliers 1.0): knife crit 11 or 12 (power 94 to 100), knife best non-crit 11, trident full thrust 12, trident twisted crit 18. The numbers were never the problem; the twist was. Its press window was 7 steps (116 ms) around the impact, so the crit almost never fired and the trident never showed the crit feel. Now the window opens 8 steps early and stays 3 late (12 steps, 200 ms), the band says "PRESS Z NOW TO TWIST!" inside it, and the crit still goes through the same helper as the knife (cue, freeze, flash, shake, big number, CRITICAL HIT line).
- 2 Vanishing choice box. Cause: in one step the overworld calls pp_dialogue_advance and then pp_dialogue_step; a confirm that skipped the typing on a YES or NO page was then read again in the same step and picked the first answer. Now a choice page is armed 12 steps after its text is fully shown (never times out), and the press that turns a page no longer fast forwards the next page.
- 3 How-to lines. While any weapon command runs, the command band (it used to show the menu) states the move in plain words: Master Bolt "PRESS Z AS EACH PULSE HITS THE GOLD NODE" with pulse n of 4 and LAST: PERFECT, GOOD, GRAZE or MISS (also in the window after each pulse); Trident hold, let go, twist per state; flintlock "PRESS Z WHEN THE RING HITS THE GOLD RING" with the shot count; knife likewise.
- 4 Mollie Dunn now talks, then the shared fight ask (YES or NO), then the battle (encounter walk_solent_student), through a new actor field fight_encounter; she is gone after that enemy is killed. Offer a fight: every pedestrian marker (the walkers, including the Soton and Solent students), navy_sailor (tutorial_sailors) and Mollie Dunn. Do not, by design: Morgan and Percy (their own scenes), the shopkeeper and the bloke by the bins (shops), the save stars. (Superseded by Phase G: Mollie now has her own enemy.)
- Not proven: no real playthrough of any of these; the twist feel, the 12 step arming and the band text are checked by tests and the build only.

## Phase G: Mollie Dunn gets her own fight
- New enemy mollie_dunn (name Mollie Dunn, human tier, same stats as the Solent student walker: 14 HP, attack 1 to 2, spare allowed, mercy as a human) and new encounter mollie_dunn (actor_only, so the random pedestrian pool never picks it). Art reuses the Solent student look: battle_sprite ped_solent_student_big, matching her overworld frame 9. No new sprite was drawn.
- Flags mollie_dunn_killed and mollie_dunn_spared (registered in data/flags.json). Her actors hide only when her own flag is set, so killing or sparing the walker (walk_solent_student, ped_solent_student_killed) never touches her, and the reverse. After a spare a short quay line actor (mollie_dunn_spared) stays.
- Old saves: no new required save fields; the visit flags mollie_1 to mollie_3 are unchanged; a save with the walker already killed still shows Mollie.
- Lines: intro, talk options, win_kill, win_spare and fear variants are in data/dialogue/all.json (28 columns, no dashes); talk card and offline judge entries added.
- Not proven: no real playthrough; the sprite was not seen in the engine; fear variants and the talk judge are checked by data tests only.
