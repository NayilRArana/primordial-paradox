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

## Phase H: playtest of 3e566ab (checklist)
- [x] 1 Trident animation. Cause: pp_thrust_draw drew frame 0 of spr_pp_trident (the upright icon) for the draw back and slide, so it was one still picture moving. Now spr_pp_trident_thrust, nine frames (ready, three draw, thrust, impact, three twist), made by tools/make_trident_thrust.py in Percy's three colours; the enemy is knocked back and shakes on the landing; sound cues unchanged. Frame strip: D:\Remote-Inbox\pp-win	rident-frames.png.
- [x] 2 Mollie's own sprites: a 16x16 overworld frame (index 30 of ped_ow_v1) and mollie_dunn_big (64x80, three frames), by tools/make_mollie_sprites.py: bomber jacket, big headphones, Solent lanyard, clipboard, umbrella. Hand placed pixel art, no model call. Sheet: D:\Remote-Inbox\pp-win\mollie-sprites.png.
- [x] 3 Mollie's banter in battle: four attack names (telegraph_lines), four hit lines, a low HP line; her TALK replies come from her card pools. New optional enemy fields telegraph_lines, hit_lines, low_hp_line (schema and GML).
- [x] 4 D: usage list: knowledge\D-DRIVE-USAGE-2026-12-13.md (read only).
- [x] 5 Acting name text: weapon lines use {who} (the member who acts); flintlock reads "PERCY levels the flintlock." and keeps its Zander only line "ZANDER levels the flintlock. It was not his to keep."; Master Bolt, trident, bident, scythe use {who}. The item name stays Percy's Flintlock for both.
- [x] 6 Police follower: root cause chase speed was 0.7 to 0.95 of the hero's, so a walking hero was never caught, and contact needed a strict feet box overlap on a fresh contact (a latched overlap never cleared while the hero walked on). Now contact within one tile (or two tiles for 45 steps), chase speed lifted to 1.0 inside three tiles, a latch expires after 45 steps of a moving hero, a step gap over 250 ms (scene, menu, battle, load) stands every chase down, heat 0 clears the roster.
- [x] 7 Tripping acid warp on the tripping combatant's turn (enemy sprite and background; slow sine, four light NES tints, one change per 30 steps at most, pinned by test).
- [x] 8 Overflow: tripping plain line shortened (status lines now fit NAME: plain in 28 columns, 20 statuses shortened, 11 hints shortened); Master Bolt indicator text 11 columns plus marks flush right in the 19 column timing window; trident and flintlock timing text fitted to 19 columns.
- [x] 9 Width test: tests/test_tripping_visual.py (28 columns for the status inspect row, message and command band; 19 columns for the timing window).
- Unproven: nothing here was played in the engine; the sprites and the acid warp were checked by tests, the strip and the build only; the police fix is a logic fix checked by pure function tests, not by a live chase.

## Phase I: playtest of a453a78 (checklist)
- [x] 1 Objectives: main quest 1 is Morgan and Percy (one DONE line once Percy is gone); main quest 2 "Kill every monster." appears after Percy and never mentions Morgan (counter KILLED n of m). The Master Bolt side quest says once, plainly, "Defeat Morgan and every monster to earn it." with one counter "DEALT WITH n of m" (the grant counts Morgan and every monster together, pp_storm_dealt_count).
- [x] 2 Menu audit: tools/menu_audit.py draws mocks with the real font, window and cursor sheets into D:\Remote-Inbox\pp-win\menu-audit\ and knowledge\MENU-AUDIT.md lists problems and status. Objectives page now has one block per goal, a blank row between goals, a 19 row window and UP and DOWN scroll. Shop footer overflowed by 8 px and is now 28 columns. Not fixed (need a decision): the title settings screen has no options (a placeholder), no on screen back hint in the battle item menu, no cursor on title slot rows.
- [x] 3 Messages: every battle board (status applied, ticks, skipped turn, trip, jitter, damage, intro, talk reply) now waits for a fresh confirm press after the crawl and never closes by itself (the old code closed any board once its text was done; only the intro waited). tests/test_message_confirm.py.
- [x] 4 Mollie's sprite: root cause was tools/package_win.py, which only re-zipped the previous zip's file list, so any new file (mollie_dunn_big.png, spr_pp_trident_thrust.png) never shipped and the game drew the fallback. Fixed to ship every real build file; the new zip was unpacked and checked (see the report). Her pre fight text is now two short lines (intro, the three fear variants) and her own fight ask "Mollie grips her umbrella. Fight her?" (fight_ask_mollie_dunn; any encounter may word its own ask).
- [x] 5 Master Bolt crit: bonus raised from 8 to 20, so four perfect pulses now land 36. Landed figures, same enemy, party multiplier 1.0, no defence: Master Bolt crit 36, flintlock three perfect rings 27, trident twisted crit 18, knife 11 or 12, bident and scythe (the bar) 12. Non crit expected value unchanged (about 7).
- Unproven: nothing here was played in the engine; the objectives page scroll, the message waiting and the Mollie sprite on screen are checked by tests, mocks and the unpacked zip only.

## Phase J: enemy bullets and attack names (ENEMY-ATTACK-AUDIT items 1 to 7, 9)
- Police patterns throw their own art (baton spin, siren, bone, radio wave, torch, riot shield, cuffs, beam); trident stays Percy only. Names: Baton Charge, Blue Light Sweep, K9 Charge, Radio Call, Searchlight Sweep.
- Enemy row `bullet_sprite` overrides the pattern sheet (foreman level, saints scarf, greggs pastry, dog walker ball, cyclist bottle, crane hook, deck hound bone, ferry thermos, WI sponge, hen do confetti, Mollie umbrella, chip shop chip, mudlark mud, tourist luggage). `attack_names` shows a name for every enemy.
- No sizes, speeds or counts changed, so damage and difficulty are unchanged.
- Sheets: D:\Remote-Inbox\pp-win\enemy-audit\after-*.png. Tests: tests/test_enemy_bullets.py.
- NOT done: item 8 (Percy swirl swap), item 10 (knot, wave, crumb frame touch-ups). Unproven in the running game; only seen on contact sheets.
- Full suite still has failures that are not Phase J: first_fight, look (make_colour_rgb already in HEAD), master_bolt_dealt, project cleanroom and dashes, readme_meta, xref (other agents' work).

## Phase J leftovers (audit items 8 and 10, test repairs)
- Percy's bolt_spin is now a 16 px swirl in percy_wall and percy_fan (14 groups); Percy Gun Volley is Flintlock Volley (FLINTLOCK VOLLEY). Knot has rope twist and a loose end, wave a foam cap and flecks, rat cheese crumb dots (tools/touch_up_bullets.py, idempotent). Gull chip drop frames not done.
- Inspector finale: cuffs (16), radio wave and stamps (8), no lightning.
- test_master_bolt_dealt: pin updated to the intended Phase I design (Master Bolt row reads DEALT WITH x of y; monsters are MAIN QUEST 2). test_xref: say triggers on wall cells are signs read by facing (pp_overworld_confirm_target), so audit_xref only errors when no open neighbour exists. test_look: my Phase H trip tints were raw RGB; now palette roles. test_first_fight: pin was stale since party independence (0c82622).

## Checklist: Phase J leftovers and Phase K (updated 2026-12-13)
Phase J leftovers (commit cd16d34, zip PrimordialParadox-cd16d34-win.zip, curl 200):
- [x] test_master_bolt_dealt fixed (pin follows the intended Phase I objectives design)
- [x] test_xref_integrity fixed (audit_xref: signs on wall cells are legal when an open neighbour exists)
- [x] test_look fixed (trip tints by palette role); test_first_fight pin repaired (stale since 0c82622)
- [x] Percy bolt_spin to a 16 px swirl in percy_wall and percy_fan; Percy Gun Volley renamed Flintlock Volley
- [x] knot rope twist and loose end; wave foam cap; rat cheese crumb dots (gull chip drop frames NOT done)
- [x] Inspector finale sprite checked: cuffs 16, radio wave 8, stamps 8, no lightning
- [x] pytest scratch under D:\Remote-Inbox\pytest-tmp emptied (other agents' files in D:\Remote-Inbox left alone)
Phase K (own commit and zip):
- [x] 2 Jittery: the turn that uses the item is spent (no double, no dip, no count down), then two actions on each of the next two turns, normal on turn 4; defer_first_tick row flag, pp_status_end_of_turn, effect_max skips a fresh effect; status text updated. Enemies cannot be Jittery (self_only); the tick is side agnostic.
- [x] 3 Black coffee: patrol officers use one fixed encounter seed, so the drop roll came out the same for every officer of a type and a winning roll dropped for all of them. The drop now rolls once per defeat on its own stream (pp_drop_seed). Chances 28, 30, 40 percent and count 1 unchanged.
- [~] 1 Crit flash and jingle: traced, every weapon path (knife, scythe, bident, flintlock, trident, Master Bolt) already ends in pp_battle_hurt_enemy then pp_battle_crit_feedback (crit_star cue, white flash 14 steps, freeze, shake); I found no weapon that skips it, and added a test. Static Jab is a POWER, which has no crit roll, so it never flashes. Cue and wav are in the zip. NOT proven in the running game why Nayil saw none.

## Phase L group A: status text (items 1 and 2)
- [x] 1 Jittery garble: the cause was the SEMICOLON in "Skip a turn; act twice, twice.": the font (pp_font glyph string) has no semicolon, and the menu row "JITTERY: ..." was 39 columns, cut by pp_text_fit. Text now has no unsupported glyph, and a test checks every status string against the font's glyphs and 28 columns.
- [x] 2 Every status has line_actor (You) and line_enemy (It); pp_battle_status_line picks by target side; the application hint and the menu row show only that one. Meta lane wrote the data (verdict in META-CODING-LANE.md), 14 of 22 pairs corrected by hand.
- Packaging lesson: package_win.py zips output\PrimordialParadox, which integration_build.py fills; Phase K's zip 06100a8 was packed before the last data edit and still carries the old Jittery plain line. Always rebuild before packing.

## Checklist: Phase L (Nayil's playtest of 06100a8)
- [x] 1 Jittery garble (798683a): the semicolon is not in the font; text fixed, glyph and 28 column test
- [x] 2 Status wording per target side (798683a): line_actor and line_enemy on all 22 statuses, Meta lane patch reviewed and 14 pairs corrected, tests; verdict in META-CODING-LANE.md
- [x] 3 More bullet patterns (group B): 37 signature patterns from ten motion families (spiral, pulse ring, crossing lanes, turret fan, delayed grid, zigzag, aimed pair, pendulum, mines, helix), one per enemy, safe path search test. NOT built: homing then split (the engine has no split or homing bullet; aimed pairs stand in).
- [x] 5 Bullet art (group B): 9 new 8 px sheets, hourglass (Kronos) and 16 px cutlass spin (Morgan) replace borrowed art, clipboard, ball and shield redrawn; test that no group falls back to a block
- [x] 4 Mollie battle sprite repainted in the Percy and Solent student style (mock D:\Remote-Inbox\pp-win\mollie-battle-style.png, before and after next to both references); SOLENT shown by a new enemy row field title_line on both battle layouts (above the name plate; layout A under the name). Not seen in the running game.
- [x] 6 Army and tanks at the top heat tiers: Soldier Squad, Sniper, Armoured Car, Tank (tools/make_army.py). Heat 4 (7 civilian kills): Squad then Armoured Car lead the roster. Heat 5 (10 kills): Tank, Squad, Sniper, then the Inspector last. Each has a lane, column, flash or ring warning before its first bullet. Chase sprites are police_ow_v1 frames 6 to 9; all Phase L sheets (army, chase looks, Mollie) pass tools/nes_check.py at 3 colours per 8x8 tile (tile_quantise in make_army.py). Unproven in the running game
- Phase L B/C notes: difficulty. Signature patterns are at most 4 alive, speed 0.5 to 2.6, 8 px (16 px for the cruise tourist and the ferry), 1 to 3 bullets a group, lengths 230 to 560 steps; all passed a safe path search (marker 2 px a step, full size boxes, at mercy bands 0 to 2 for termination and peak). Each enemy's pool is now its old pattern(s) plus the signature, so a fight picks the signature about half the time; that is the only difficulty change (no existing pattern edited, no damage changed). Attack names: attack_names plus six new police ones.
- Item 5 list (before to after): borrowed or flat art replaced: clipboard (flat block, fill 0.95), ball (2 colours), shield (0.88 fill), Kronos hourglass (was the tsunami), Morgan cutlass lanes (was a blade spin), and new art for rung, note, flag, ticket, tray, pint. Sheets: enemy-audit\after-bullets-police.png, -monster.png, -pedestrian.png, after-new-art-2.png, after-new-bullets.png, after-touchups.png.

## Phase M checklist (Nayil's playtest of b85ad86; text and data via the Meta coding lane first)
- [x] 1 Every pattern (tools/pattern_threat.py, tests/test_pattern_threat.py; 13 of 72 failed and got one aimed sting each via tools/fix_threat.py: police_spotlight, sig_navy_sailor, sig_gull, sig_rope_knot, sig_ped_landlord, sig_ped_foreman, sig_ped_saints_fan, sig_ped_hen_do, sig_ped_ferry, sig_ped_crane_op, sig_mollie_dunn, army_sniper_cross, army_tank_barrage; threat = a hazard within 12 px of the marker standing at the arena centre) enters the player's box and threatens a hit (new simulation test), failing patterns fixed
- [x] 2 Mollie's battle art made (tools/ped_sprites_gen.py, candidate B; Meta vision returned 500 so I judged the sheet myself) with the same pipeline as the constable and pub landlord; side by side sheet
- [x] 3 Mollie's overworld talk as short as a normal NPC
- [x] 4 Enemy name (Mollie Solent, 13 columns, the plate limit) "Mollie, Solent student" style, separate SOLENT line removed
- [x] 5 Police spare (no spare on low health for police; full meter only; tests/test_police_spare.py) needs a full mercy meter (or the intended rule is stated)
- [x] 6 Statuses (ledger.members[id].effects; counted in battle rounds only, overworld steps do not tick; a save star clears them; optional save key) persist between battles, count down by turns, saved and loaded
- [x] 7 Army tier (the quay has 8 pedestrian markers plus Mollie; civilian kills only count; thresholds were 1,2,4,7,10, now 1,2,3,4,6, so heat 4 = 4 kills and heat 5 = 6 kills; police kills still do not add heat by the 2026-12-02 rule) reachable (civilian count versus heat thresholds)

## Phase N checklist (Nayil's playtest of 3de11f8)
- [x] 1 Mollie battle talk rewritten (tools/make_mollie_talk.py: five taunts, reply chosen by the game's own pool index so it answers the line; tests/test_mollie_talk.py) (taunts and answering replies, fits boxes)
- [x] 2 Brolly Brigade (tools/make_brolly.py: new 16 px brolly sheet, mollie_brolly_brigade with two umbrella lanes per wave and lane warnings; pattern_threat.moving_hits: 3 of 3 scripted moving players are hit, safe path holds; sheet D:\Remote-Inbox\pp-winrolly-before-after.png) Brolly Brigade threatens a moving player and looks better
- [~] 3 Provenance gate DONE (data/battle_sprite_provenance.json, tools/check_battle_provenance.py run by integration_build, tests/test_battle_provenance.py; audit: 37 of 46 sheets on the pipeline, 5 frozen hand made story sheets percy, morgan, morgan_navy, morgan_pirate, navy_sailor, 4 army sheets on KNOWN_OFF_PIPELINE). Soldier Squad, Sniper, Armoured Car, Tank redo NOT done: Meta image returned 503 on 11 of 12 concept calls on 2026-12-13; DESC entries are already in tools/ped_sprites_gen.py, so run concepts, build, judge, install for the four ids, remove them from KNOWN_OFF_PIPELINE, then check_battle_provenance.py --write. Root cause: the army art was drawn by a hand written PIL script (make_army.py) because nothing in the build knew which tool had to make a battle sheet; the fast path was a script and no gate objected
- [x] 4 Turn order (extra_used per member, tick after the pair; tests/test_phase_n_logic.py) Zander, Zander, Percy; Jittery counter drops after the pair
- [x] 5 Enemy targets (random pick and per-member soul already existed; Percy's heart recoloured red so it differs from Zander's blue; test added) either party member by chance; heart colour and damage follow the target
- [x] 6 Knocked out (status knocked_out at 0 hp, a healing item goes to a knocked out member first, defeat only when all are down, never saved) status at 0 hp, healing revives, loss only when both are down, old saves load

## Phase O checklist (Nayil's play of 37f6ab5; army sheet retry job keeps running, no sprite or KNOWN_OFF_PIPELINE edits)
- [x] 1 Grenade Out explodes with a visible blast that can hurt
- [x] 2 Warnings derive from bullet data; every pattern audited; test
- [x] 3 "redbrick is highfield" line removed cleanly
- [x] 4 Mollie ambulance: sprite removed, survives save and continue; other ambulance cases audited

Item 3: Solent student line replaced with 'Placements, not essays'; test pins no redbrick. Item 4 (Nayil's rule: damaged then spared or killed leaves, undamaged spare stays): flag nhs_<encounter> set in pp_overworld_spare_effect, read by actor placement, spared variant (gone_flag) and pedestrian markers; save accepts kill_ and nhs_ prefixes (kill_walk_* flags were being dropped on load before). Police always leave after a fight (chasers). tests/test_ambulance.py.

Items 1 and 2: Grenade Out grenades stop, a closing ring shows the rest point, then a 16 px core and a 32 px fireball (new spr_pp_bul_blast16/32, life 4 and 10, speed 0; schema minimums relaxed to speed 0 and life 4). Fire At Will was aimed (at_marker) with a vertical column at the wrong x; now fixed vertical bursts, column derived from the burst frame (tools/make_army.py column_for). tools/audit_warnings.py checks every tell against the engine movement maths at bands 0 to 2; it found and tools/fix_warnings.py repaired police_spotlight and police_inspector_finale (size 8 bullets spawned above the box and culled before entering) and percy_wall ring (missing min_band). tests/test_warning_geometry.py. Unproven: no in-game playtest of the blast look; spawn exclusion pushes a blast 24 px off a marker standing on it.

## Phase P checklist (Nayil's play of a8207ff; demo-ready; no army sheet or KNOWN_OFF_PIPELINE edits)
- [x] 2 Calm / Sky Splitter / Master Bolt state survives recruiting or killing Percy, both orders, save then Continue
- [x] 3 WILL persists between battles for Percy and Zander (saved, old saves load)
- [x] 4 Battle menu damage == resolved damage (one function), higher number kept; table test
- [x] 1 Objectives text: main quest Morgan and Percy only; side quest Master Bolt and calm
- [x] 5 Zander collision vs grates, plaques, trees, cops, soldiers; box test from data

Phase P items 2 and 3: item 2 root cause NOT reproduced (no code path resets the latches; all are monotonic flags). Two real faults fixed on the path: pp_save_flag_allowed dropped dealt_, corrupt_seen_, wanted_kill_ and <enemy>_spared flags on every write and load (now accepted by shape), and the credits save was taken before pp_calm_evaluate latched the calm after percy_resolved (now evaluated first). tests/test_phase_p_state.py covers both orders for recruit and kill through a save filter mirror. Item 3: pp_battle_member_make starts from ledger.members[id].will and the commit writes what is left; save star still refills; old saves start full. tests/test_will_persist.py.

Phase P item 4: pp_weapon_hit and pp_power_damage are the one function pair; bar, reticle, thrust and conduit resolve through pp_weapon_hit, the battle POWER row and both equip menus read pp_power_damage and pp_equip_menu_range. Differences found and resolved to the higher number: the Master Bolt menu said 2 to 12 but four perfect pulses land 16 (data damage_max now 16); POWER and the equip lines ignored the kill tier corruption the fight applies (menu now shows the corrupted number). The compare words crit_up/crit_down are now more/less so the 28 column line fits. tests/test_menu_damage.py (table over weapons x members x tiers).

Phase P item 1: MAIN QUEST reads 'Defeat Morgan and Percy.'; the second main quest row is gone; the SIDE: MASTER BOLT row reads 'Defeat every monster to earn the Master Bolt and calm the storm.' Tests and tools/menu_audit.py rows updated; all lines wrap within 28 columns.

Phase P item 5: the feet box (10x8) let the upper body walk into trees, planters, grates, hatches, pipes, crates and plaque or sign tiles. pp_world_blocked now also keeps a body box (x 2 to 13, y 2 to 7) out of solid decor (pp_map_decor in pp_map.gml; constants PP_BODY_* in pp_config.gml). Blank walls are unchanged. tests/test_decor_collision.py sweeps every pixel position around every decor tile on every map. Not changed: cops and soldiers. Police touch starts the fight, so the sprites meet by design; they are not solid. Unproven in play.
