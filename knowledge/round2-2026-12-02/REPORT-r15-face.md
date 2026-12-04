# R15 lane face report: characters face the wrong way while talking

Date: 2026-12-04. Repository: D:\AI Agent Automations\Shared\projects\primordial-paradox. No game window was launched.

## Root cause, verified first

Grep of the shipped code confirmed the orchestrator finding. NPC facing is only set by scene move and face commands in game/scripts/pp_scene/pp_scene.gml and by the map row in pp_overworld_actor_new. Nothing in the overworld talk branch (game/scripts/pp_overworld/pp_overworld.gml, pp_overworld_actor_ahead at the confirm branch) turned the NPC toward the hero. The hero was already turned toward the NPC by the reach box that found them, but the NPC kept its authored facing, so the pair talked sideways. A full grep for facing writes in game/scripts found no wander or idle turn code: the only writers are the hero default, the free walk face rule, the rail move, scene face and actor move commands, and the new R15 helper. While a dialogue box is open, pp_overworld_step returns in its dialogue branch before the free walk, and pp_scene_step returns in its dialogue and talk states before any actor walk, so nobody turns mid talk in the shipped code. That lock is now pinned by test.

## Audit method

Script: knowledge/round2-2026-12-02/diag_r15_face_offenders.py (supporting scans: diag_r15_face_audit.py, diag_r15_face_audit2.py, diag_r15_face_scenes.py, diag_r15_face_ids.py). It simulates every scene in data/scenes/all.json against actor placements in data/maps/all.json: hero default facing down, spawn facing down, move and face commands applied in order, dialogue speakers read from data/dialogue/all.json (hero speaker is zander, narrator beats are solo narration and skipped). At every say and talk beat it checks that every placed party faces the other party, using the dominant axis rule with horizontal ties, the same rule as the new pp_world_face_toward. It also flags any face command that turns someone away from the next beat partner. Scenes checked: 27. Two actor beats checked: 44. Skips (speaker with no placed actor on that map, a voice off screen, not a facing fault): 13.

## Pre fix offenders (16, data only)

1. quay_morgan_encounter[0] face hero dir left: next beat wants down toward morgan at 23,31.
2. quay_morgan_encounter[4] say quay_morgan_pre: morgan faces right, wants up toward zander at 23,30.
3. quay_morgan_encounter[4] say quay_morgan_pre: zander faces left, wants down toward morgan at 23,31.
4. quay_morgan_encounter[5] talk morgan: morgan faces right, wants up.
5. quay_morgan_encounter[5] talk morgan: zander faces left, wants down.
6. quay_morgan_spare[0] say quay_morgan_after_spare: morgan faces down (map default), wants up toward zander at 23,30.
7. quay_dock_office_play[3] talk nye: nye faces down, wants left toward zander at 6,9.
8. quay_dock_office_play[3] talk nye: zander faces up, wants right toward nye at 8,7.
9. s0_carpark[8] say c_konrad_floor: zander faces down, wants left toward konrad at 14,14.
10. s0_carpark[10] say c_konrad_wind: zander faces down, wants left.
11. s0_carpark[20] say c_konrad_flat: konrad faces up, wants right toward zander at 15,10.
12. s0_carpark[20] say c_konrad_flat: zander faces up, wants left toward konrad at 14,10.
13. s0_carpark[23] say c_konrad_keys: konrad faces up, wants right.
14. s0_carpark[23] say c_konrad_keys: zander faces up, wants left.
15. s0_quay[4] say c_quay_arrive: zander faces down, wants left toward konrad at 23,1.
16. s0_quay[9] say c_quay_tuesday: zander faces down, wants left.

Skips (13): quay_arrival[0] konrad, prometheus_interrupt[0] percy, prometheus_interrupt[1] prometheus, quay_dock_office_play[2] clerk, quay_dock_office_play[4] clerk and sailor, s1_approach[3] and [4] konrad, s1_courtyard_play[0] and [1] konrad, s1_room_play[0], [1] and [2] konrad. None of these speakers has a placed actor on the scene map, so there is nobody to turn. The scene code skips them the same way.

## Fixes

Code, game/scripts/pp_overworld/pp_overworld.gml: new pp_world_face_toward (dominant axis, ties horizontal, empty when same tile) and pp_overworld_face_each_other (sets hero facing plus drawn direction and input signs, and actor facing). The overworld confirm branch calls pp_overworld_face_each_other(_world.hero, _talk) immediately after pp_overworld_actor_ahead succeeds, before the shop, scene, fight ask and dialogue outcomes, so every overworld talk opens facing each other whatever the map facing was.

Code, game/scripts/pp_scene/pp_scene.gml: the say case opens the dialogue, then turns every placed non narrator speaker and the hero toward each other. The talk case turns the npc and the hero toward each other once the baked turn opens. Mid talk lock unchanged and pinned: dialogue and talk states return before actor walks.

Data, data/scenes/all.json (face commands only; data/dialogue/all.json carries no facing and needed no change):
- quay_morgan_encounter: face hero left changed to down, face morgan right changed to up (morgan stands south of the hero).
- quay_morgan_spare: added face hero down and face morgan up before the say, because a standalone entry on the map default left morgan facing down.
- quay_dock_office_play: face hero up changed to right (nye stands northeast of the hero after the approach move).
- s0_carpark: added face hero left after konrad faces right; added face hero left and face konrad right before c_konrad_flat; added face hero up before c_urien_one_bag; added face hero left and face konrad right before c_konrad_keys.
- s0_quay: added face hero left after konrad faces right.

The dock office nye beat is the one offender the data alone cannot settle: nye facing comes from the map row in data/maps/all.json (not an owned file), and tests/test_scene_talk.py pins the office scene shape to exactly move, face, say, talk, say, end, so a face nye command cannot be inserted. That beat is settled by the new scene talk code, which turns nye and the hero toward each other from their tiles at open. The hero half is also fixed in the data (face hero right).

## After fix audit

Data only re run (knowledge/round2-2026-12-02/diag_r15_face_offenders_after.txt): 1 offender remains, quay_dock_office_play[3] talk nye, the code settled beat above. Shipped audit (data plus the shipped say and talk code, as tests/test_r15_facing.py models it): 0 offenders.

## Every scene checked (27)

quay_arrival, quay_morgan_encounter, quay_morgan_spare, quay_morgan_kill, quay_bridge_wind, quay_percy_encounter, quay_percy_spare, quay_percy_kill, ship_boarding, ship_log, prometheus_interrupt, percy_aftermath, percy_aftermath_kill, navy_aftermath, navy_aftermath_kill, drive_to_southampton, percy_lore_stop, percy_rematch, quay_dock_office_play, s1_approach, s1_courtyard_play, s1_room_play, s0_carpark, s0_quay, wessex_approach, wessex_courtyard, wessex_room.

## Every dialogue checked (507)

All rows in data/dialogue/all.json were loaded and their speakers read; every say id used by a scene was checked to resolve, and every map actor dialogue id was checked to resolve. Full id list: knowledge/round2-2026-12-02/diag_r15_face_ids.txt. The ids are: ship_rail_note, ship_gangway, ship_log_open, ship_aboard, battle_intro_sailors, talk_navy_sailor, navy_win_kill, navy_win_spare, navy_spare_refused, navy_epilogue_spare, navy_epilogue_kill, percy_lore_stop, percy_entry, talk_percy and its phase, battle, talk and win rows including __k0 to __k3 variants, percy_interrupt_line, prometheus_veil_line, percy_epilogue_spare, percy_epilogue_kill, battle_lose, battle_intro_hound, talk_deck_hound, hound_win_kill, hound_win_spare, say_door_register, say_door_dancing_man, say_door_oceana, say_door_telephone, say_door_kuti, say_door_red_funnel, say_door_playhouse, drive_sign_55, drive_sign_43, drive_sign_30, drive_sign_20, drive_radio_1 to drive_radio_7, drive_cathedral, battle_intro_morgan, talk_morgan, morgan_win_kill, morgan_win_spare, demo_end_card, quay_morgan_pre, quay_morgan_intro, quay_morgan_win_spare, quay_morgan_win_kill, quay_morgan_after_spare, quay_morgan_after_kill, quay_morgan_thanks, quay_bridge_wind, quay_percy_pre, quay_percy_intro, quay_percy_flicker, quay_percy_win_spare, quay_percy_win_kill, quay_percy_after_spare, quay_shopkeeper_idle, quay_percy_after_kill, quay_dock_office, quay_dock_office_pass, s1_approach_lines_1 to s1_approach_lines_4, s1_courtyard_lines_1 to s1_courtyard_lines_3, s1_room_lines_1 to s1_room_lines_4, c_carpark_engine, c_konrad_floor, c_zander_bags, c_konrad_wind, c_urien_call, c_zander_sir, c_urien_plea, c_konrad_flat, c_urien_one_bag, c_zander_helps, c_konrad_keys, c_quay_arrive, c_quay_zander, c_quay_tuesday, c_quay_look, c_quay_alone, intro_wessex_approach_1 to intro_wessex_approach_4, intro_wessex_courtyard_1 to intro_wessex_courtyard_3, intro_wessex_room_1 to intro_wessex_room_4, battle_intro and talk and win rows for deck_rat, gull, bilge_slime, rope_knot, petty_officer and rogue_wave with __k1 to __k3 variants, percy_gun_get, calm_begins, corrupt_rise_1 to corrupt_rise_3, save_point_ask, save_point_done, battle_intro, talk and win rows for the 22 pedestrian types (soton_student, solent_student, chip_shop, landlord, foreman, ladder, saints_fan, pompey_fan, cruise_tourist, greggs, warden, gull_thief, spoons, hen_do, ferry, wi_lady, mudlark, busker, dog_walker, sotonian, cyclist, crane_op) with __k1 to __k3 variants, quay_bloke_idle, quay_bloke_leave, battle_intro, talk and win rows for the police types (pcso, constable, dog_unit, armed, riot, inspector) with __k1 to __k3 variants, talk_police_inspector_phase1 to phase3 and their line rows, talk_morgan_phase2, morgan_phase2_line, fight_ask, fight_ask_yes_line, fight_ask_no_line, mercy_nhs, quay_arrival_horizon. Count verified by diag_r15_face_ids.py: 507.

Overworld map actor dialogues checked the same way: navy_sailor talk_navy_sailor, save_star_deck save_point_ask, morgan quay_morgan_thanks, percy quay_percy_after_spare, shopkeeper quay_shopkeeper_idle, save_star_quay save_point_ask, save_star_bridge save_point_ask, bloke_bins quay_bloke_idle, nye quay_dock_office, dylan quay_dock_office. All resolve. Every one of these talks now opens through the overworld face each other call, so approach side no longer matters.

## Tests

New: tests/test_r15_facing.py, 18 tests. It pins the audit (every scene simulated, data only leaves only the code settled dock office talk, shipped audit zero offenders), the face rule, every data fix, and the code layer (helper sets both facings, overworld talk call before shop, scene, fight ask and dialogue outcomes, scene say and talk calls, mid talk lock).

Run output:

.venv/Scripts/python.exe -m pytest tests/test_r15_facing.py -q
18 passed in 1.57s

Related suites:

.venv/Scripts/python.exe -m pytest tests/test_r15_facing.py tests/test_dialogue_v2.py tests/test_dialogue_box_roles.py tests/test_dialogue_choice_layout.py tests/test_dialogue_spacing.py tests/test_scene_runner.py tests/test_scene_talk.py tests/test_scene_palettes.py tests/test_scene_palette_set.py tests/test_scenes_s1_s3.py tests/test_quay_flow.py tests/test_car_park.py tests/test_intro_skip.py tests/test_overworld_world.py tests/test_move_hold.py tests/test_talk_scene_live.py -q
240 passed, 11 skipped, 6 xfailed, 1 xpassed in 45.93s

.venv/Scripts/python.exe -m pytest tests/test_schemas.py tests/test_three_battles.py tests/test_r8_bridge.py tests/test_arrival_map.py tests/test_demo_shots.py tests/test_route_continuity.py -q
116 passed in 16.07s

No em dash or en dash in any owned file (grep for both returned no match).

## Files changed

- game/scripts/pp_overworld/pp_overworld.gml (talk facing only, minimal diff)
- game/scripts/pp_scene/pp_scene.gml
- data/scenes/all.json (face command fixes only)
- data/dialogue/all.json unchanged (no facing fields)
- tests/test_r15_facing.py (new)
- knowledge/round2-2026-12-02/REPORT-r15-face.md (this report)
- knowledge/round2-2026-12-02/diag_r15_face_audit.py, diag_r15_face_audit2.py, diag_r15_face_offenders.py, diag_r15_face_scenes.py, diag_r15_face_ids.py and their .txt outputs

Acceptance: audit reports zero offenders on the shipped path, new test passes, related tests pass, report lists every scene and dialogue checked. Done.
