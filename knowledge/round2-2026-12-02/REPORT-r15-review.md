# R15 review: ow, face and trans lanes (read only)

Date: 2026-12-04. Repository: D:\AI Agent Automations\Shared\projects\primordial-paradox.
Scope: reviewer only. No game, data, tools or tests file was edited. No game window was launched.
Files checked: tests/test_r15_percy_ow.py, tools/make_r5_percy.py, game/scripts/pp_overworld/pp_overworld.gml, tests/test_r15_facing.py, game/scripts/pp_scene/pp_scene.gml, data/scenes/all.json, tests/test_r15_transition.py, game/scripts/pp_battle_director/pp_battle_director.gml, game/scripts/pp_config/pp_config.gml. Supporting reports: REPORT-r15-ow.md, REPORT-r15-face.md, REPORT-r15-trans.md.

## Lane 1, Percy overworld sheet: no confirmed bugs

Frame order is correct. pp_world_dir_row in pp_overworld.gml at lines 2025 to 2033 returns down 0, up 1, right 2, left 3. With two frames per direction (pp_world_sheet_frame at lines 2040 to 2046, _per 2 for an 8 frame sheet) that is down idle 0, down walk 1, up idle 2, up walk 3, right idle 4, right walk 5, left idle 6, left walk 7. The builder in tools/make_r5_percy.py at lines 180 to 186 now builds frames in exactly that order: down0, walk(down0), up0, walk(up0), right0, walk(right0), then left as a mirror of right idle and right walk. The old base, step, base, step, base, step, mirrored base, mirrored step paste is gone.

Margin fit is real. fit_margin at lines 50 to 68 crops to the opaque bbox, shrinks to fit a 14x22 box with nearest neighbour, centres horizontally and anchors the bottom at the given exclusive row. Idle is bottom 23 and walk is bottom 22, so idle feet end at the test measured bbox bottom 23 and walk feet at 22, one row above the frame edge and one for the bob. The shipped PNG was checked by the test on every frame: bbox x0 at least 1, y0 at least 1, x1 at most 15, y1 at most 23. The two mirrors on disk match: SHA256 143ee8a8dcc082a677da7ba18bfb74618a27a8332fa26d61f851dd854e8b4b63 for both game/sprites_src/chars/percy_ow_r3.png and game/datafiles/art/percy_ow_r3.png. The sidecar game/sprites_src/chars/percy_ow_r3.json reads frame_w 16, frame_h 24, frames 8.

Hand placed pixels are only on the down direction. hand_face is called once, on down0 at line 177. up0 comes from make_up(base) at line 178, right0 from make_right(base) at line 179, and the left frames mirror the right frames at lines 185 to 186. Down walk is walk_frame(down0), so the hand placed pixels appear in the down direction only, as intended. The right frame has its own single eye pixel from make_right at lines 118 to 120, which is a different authored pixel, not hand_face. The contact sheet knowledge/round2-2026-12-02/contact-r15-percy-ow.png was also read by vision: down shows a face, up shows the back of the head with no face, right is a strict profile, left is its mirror, and no frame is chopped at an edge.

Caveats, not bugs. The test pins the idle up frame for zero skin and zero black in the top half, but it does not pin the up walk frame the same way. The builder quantises the bob at line 167, so a future palette change could in principle bring a skin or black pixel back into the up walk head block without the test noticing. make_up at line 95 also repaints rows y0 to y1 plus 1 inclusive (range y1 plus 2), one row below the head bbox, when that row is opaque. On the shipped sheet that row does not paint a brown stripe on the jacket, as the contact sheet shows, but the extra row is wider than the stated head block.

Fix I would make: add a walk up skin and black count to tests/test_r15_percy_ow.py mirroring the idle up check, and tighten make_up to stop at y1 plus 1 exclusive. Neither is a shipped fault today.

## Lane 2, facing while talking: no confirmed bugs

The helper is correct. pp_world_face_toward at pp_overworld.gml lines 194 to 200 returns an empty string on the same tile, otherwise picks the dominant axis with ties going horizontal: abs(_dx) at least abs(_dy) gives right or left, otherwise down or up. The _dx zero case cannot reach the horizontal branch except on the same tile, and the _dy zero case cannot reach the vertical branch, because the same tile case returns first. pp_overworld_face_each_other at lines 207 to 220 sets hero facing plus dir_x, dir_y, face_x and face_y from the new facing, and sets the actor facing. Setting face_x and face_y to the facing vector means the next free walk step reads the turn from the facing just given, which matches pp_world_face_input at lines 338 to 350. When the two share a tile it returns false and turns nobody, which is documented in the comment and cannot be reached from the overworld reach box, which only finds an actor ahead of the hero.

Call sites cover every shipped talk. The overworld confirm branch at line 1352 calls pp_overworld_face_each_other(_world.hero, _talk) right after pp_overworld_actor_ahead, before the shop branches at lines 1354 and 1362, before the scene branch at line 1370, before the fight ask at line 1379 and before the dialogue at line 1383. The scene say case at pp_scene.gml lines 215 to 225 walks every page speaker, skips narrator, zander and hero, looks the speaker up with pp_scene_actor and turns the hero and that actor to each other. The scene talk case at lines 485 to 486 does the same for the named npc once the baked turn has opened. Speakers with no placed actor are skipped by both the code and the audit, which is the right behaviour for a voice off screen, and the audit lists 13 such skips.

The data fixes match the audit. data/scenes/all.json now has quay_morgan_encounter with hero down and morgan up, quay_morgan_spare with hero down and morgan up before the say, quay_dock_office_play with hero right, s0_carpark with hero left and konrad right before the engine, flat and keys beats and hero up before the urien bag beat, and s0_quay with hero left after konrad faces right. The shipped audit in diag_r15_face_offenders_after.txt checks 27 scenes and 44 beats and leaves exactly 1 data only offender, quay_dock_office_play talk nye, where nye facing comes from the map row. The scene talk code settles that beat from the tiles at open, and the shipped audit in tests/test_r15_facing.py reports zero offenders. Every shipped beat in that audit is exactly two parties, one placed actor plus the hero, so the hero ends the say loop facing the only placed speaker.

Caveats, not shipped bugs. The say loop turns the hero once per placed speaker in page order, so if a future say dialogue ever had two placed actors on opposite sides of the hero, the hero would end facing only the last page speaker, and earlier actor pages would show the hero sideways. No shipped say dialogue does this, and the test model in simulate with shipped true checks the hero against the first other party rather than the page speaker, so it would not catch that future case either. The same tile case in the helper also leaves both facings unchanged, so two figures written onto one tile would talk sideways, but no shipped scene or map does that.

Fix I would make: add a test that fails if any say dialogue in a shipped scene ever resolves to more than one placed non hero speaker, and align the shipped audit model in tests/test_r15_facing.py with the shipped page order. That pins the single speaker assumption the current code relies on.

## Lane 3, boss intro transition: no confirmed bugs

The intro dialogue now shows. pp_battle_step_intro at pp_battle_director.gml lines 832 to 833 sets intro_stance true and opens quay_percy_intro with after menu, and pp_battle_draw at lines 2938 to 2958 now draws the board inside the stance block when the phase is message and messages exist: a paper plate at draw_rectangle(8, 56, PP_FRAME_W minus 8, 88) and pp_text_board_draw(_battle.messages, 16, 60). The plate fits the geometry. The banner ends at y 55, the stance top is pp_battle_bg_y() plus 92 and pp_battle_bg_y returns 0 at line 2327, and the board is capped at 3 rows by pp_text_board_rows_max in pp_battle_text.gml, drawn at a 10 px pitch from y 60, so the last row sits at y 80 to 88 inside the plate. The quay_percy_intro lines are short enough that both pages fit in 3 rows. The top message box stays suppressed on the stance through the existing not _intro_stance_on guard at line 2981, so the plate is the only text and no head is cut.

The stance flag clears exactly once. pp_battle_after_message at lines 1337 to 1339 captures _was_intro_stance before clearing intro_stance to false, and arms intro_wipe only when the flag was set and after_message is menu. That function is the one board close door called from pp_battle_step_message at lines 1299 and 1325, and after it runs the phase moves to menu at line 1406, so it cannot run twice for the same board. A second call would see _was_intro_stance false and would not re arm the wipe.

Input cannot leak into the menu during the wipe. pp_battle_step_menu at lines 840 to 843 returns before the menu live log, before the live mode flip and live box, before talk, before the sub lists, before the cursor moves and before confirm and cancel, whenever intro_wipe is set and phase_steps is below PP_INTRO_WIPE_STEPS. The draw side holds the same screen: _intro_stance_on at lines 2824 to 2829 includes the menu wipe, so the enemy, party and plate wait at lines 2830 to 2833, the turn banner is held by the not _intro_stance_on guard at line 2928, and the command list is held by the same guard at line 2960. The wipe is fast. PP_INTRO_WIPE_STEPS is 16 in pp_config.gml, and the slide at line 2442 is phase_steps times (256 div 16), which is 16 px per step and crosses the 256 px frame in 16 steps, about a quarter second at 60 steps per second. At phase_steps 16 the step guard clears intro_wipe and falls through, and the stance would already be fully off frame at 16 times 16 equals 256.

Caveats, not bugs. The first wipe frame jumps 16 px, because the slide at phase_steps 1 is already 16 rather than 0, so the stance teleports one slide step on the first menu frame. intro_wipe is also only cleared by the step menu guard at phase_steps 16, so if a future code path ever left the menu phase early with the flag still set, the stance would come back on a later menu phase. No shipped path does that, because the menu cannot be left while the guard holds input.

Fix I would make: draw the wipe slide as (phase_steps minus 1) times 16 so the first wipe frame starts from the entry end position, and clear intro_wipe in pp_battle_phase_set whenever the new phase is not menu. Both are hardening, not fixes for a shipped fault.

## Test output, quoted

Three new R15 files, run by the reviewer:

Command: .venv/Scripts/python.exe -m pytest tests/test_r15_percy_ow.py tests/test_r15_facing.py tests/test_r15_transition.py -q -p no:cacheprovider

Output:

...............................                                          [100%]
31 passed in 1.70s

Boss intro, quay flow and scene tests, run by the reviewer:

Command: .venv/Scripts/python.exe -m pytest tests/test_r9_boss_intro.py tests/test_quay_flow.py tests/test_scene_runner.py tests/test_scene_talk.py tests/test_scene_palettes.py tests/test_scene_palette_set.py tests/test_scenes_s1_s3.py tests/test_r4_percy.py -q -p no:cacheprovider

Output:

........................................................................ [ 61%]
......x........x....xx......x.................                           [100%]
113 passed, 5 xfailed, 1 warning in 14.76s

Related dialogue, overworld, intro and battle tests, run by the reviewer:

Command: .venv/Scripts/python.exe -m pytest tests/test_dialogue_v2.py tests/test_dialogue_box_roles.py tests/test_overworld_world.py tests/test_intro.py tests/test_intro_skip.py tests/test_battle_draw.py tests/test_final_battle.py tests/test_three_battles.py tests/test_car_park.py tests/test_talk_scene_live.py -q -p no:cacheprovider

Output:

182 passed, 5 xfailed, 295 warnings in 47.16s

Warnings in those runs are the pre existing Pillow getdata DeprecationWarning. No em dash or en dash was found in the reviewed files by grep, and none is used in this report.

## Verdict

Lane 1 (ow): no confirmed bugs. Lane 2 (face): no confirmed bugs. Lane 3 (trans): no confirmed bugs. The three hardening fixes above are optional and are listed per lane.
