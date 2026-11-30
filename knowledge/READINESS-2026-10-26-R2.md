# Readiness refresh 12, 2026-10-26 17:27 to 17:36: the 22 row table re-measured

Written by audit for card `t_67ffd0e1` (AUTO-AUDIT-REFRESH, 45 minute cap, 9 minutes used).
Every number below came from a command this run ran on this PC or offloaded to Pine between 17:27 and 17:36 Pacific, or from a file this run opened and read. Worker reports, card results and the earlier readiness pages were not accepted as evidence.

Two baselines are shown, because the card named one and the project convention needs the other:
`Before 22` is the 22 row table in `knowledge/HACKATHON-AUDIT-2026-10-22.md` section 1, the table the card ordered me to re-measure.
`Prev 11` is `knowledge/READINESS-2026-10-26.md`, refresh 11, finished 06:28 today, which is the page immediately before this one.
`After 12` is mine. The 06:28 page is untouched, this is a new page.

Tree under test: Shared repo HEAD `33ecdb59`, project tree DIRTY. `git status` lists `README.md`, `data/scenes/all.json`, `data/schemas/cutscenes.schema.json`, `game/scripts/pp_app/pp_app.gml` and `game/scripts/pp_scene/pp_scene.gml` as modified, among others. Every number here is the working tree at 17:20 to 17:31, not a commit, and two cards that rewrite content (`t_df00acbe` PP-VOICE-1, `t_fffc168b` PP-HEAD-COHERENT) were running while I measured.

Palette rule used throughout: `knowledge/ART-BIBLE.md` RULE 0 point 1, every drawn colour is a NES 2C02 colour, master set `data/nes_palette.json` (64 entries, 55 distinct RGB, 55 usable). "Legal share" below means the fraction of pixels whose RGB is one of those 55.

## 0. What this run measured, in one place

| Measurement | Command or source | Result |
| --- | --- | --- |
| Build | `python tools/integration_build.py` (my run 17:28, log `build/audit-readiness-build.log`) | exit 0, `BUILD PASS: Igor compiled the project (compile mode, the game was not run)`, `build/last-igor.log` ends `Igor complete.` |
| Build contents | `build/last-igor.log` GMA stats line | `sc=896, ob=4, ro=4, da=283, ma=6`; four rooms compiled, nothing launched, so no live line comes from this step |
| Rooms | `ls game/rooms`, resources in `game/PrimordialParadox.yyp` | 4: `rm_pp_boot`, `rm_pp_drive`, `rm_pp_ship`, `rm_pp_title` (same as refresh 11, and one more than the 10-22 audit's 3) |
| Pine suite | `pine_offload.py --shards 3 --name audit-readiness`, 17:28 to 17:31 | shard 0: 696 passed 15 failed (189.6 s); shard 1: 585 passed 9 failed (158.1 s); shard 2: 573 passed 5 failed (95.2 s), files `pine/data/results/offload-audit-readiness-{0,1,2}.json` |
| Suite total | the three result files | **1854 passed, 29 failed**, 3 deselected, 117 of 121 test files offloaded. Refresh 11 at 06:28 measured 1553 passed, 1 failed over 89 files |
| Tests Pine cannot run | `deselected_on_pine` in each file | `test_mix_check_v3.py::test_the_script_still_runs_on_a_slice`, `test_project.py::test_generated_project_files_are_current`, `test_project.py::test_project_graph_matches_disk`: 3 tests are unrun, not green |
| Test files added since 06:28 | set difference of the two runs' `files` lists | 28 added, 0 removed, 89 to 117 files; `test_dialogue_v2`, `test_demo_bed`, `test_check_readme`, `test_move_hold`, `test_route_continuity`, `test_idle_gate_automation` and 22 more are new this cycle |
| Where the 29 reds live | same result files | 6 in files added since 06:28 (`test_check_readme` 1, `test_demo_bed` 2, `test_make_architecture_diagram` 1, `test_scenes_s1_s3` 1, `test_spawn_handles` 1); 23 in files that already existed at 06:28, when their content held 1 red |
| Live title capture | `python tools/capture_title.py` (my run 17:30, log `build/audit-readiness-capture.log`) | **EXIT 4**, `P: idle gate REFUSED: a desktop automation is running (codex-computer-use-swift.exe, codex.exe) and it presses keys and moves the mouse itself ... A window opened now would be covered by that automation mid recording.` I did not pass `--force` |
| First fight capture | `output/first_fight_verify.json`, 319836 B, written 2026-10-26 08:46 | **6 of 7 checks `ok: true`**: `battle_box_in_sample` (first at `f_0058`, t=58.0 s), `fight_command_in_sample` (5 label clusters at t=62.0), `victory_text_in_sample` (t=134.0), `muted_line_in_log`, `battle_start_in_log`, `no_crash_in_log`. Video 768x720, 60 fps, 145.0 s, 14228083 B, `size_ok` and `duration_ok` true |
| Why that file still says ok false | same file, plus `tools/capture_first_fight.py:1116-1119` | `video.game_picture_ok = false` (game share 0.5638 at t=58, 0.5578 at t=79.75, 0.5477 at t=101.5 against a 0.90 floor) and `nes_palette_ok = false`; top level `ok` is the AND of the six checks plus those video flags. At 06:28 this same file was `checked_at 2026-10-25T18:15:50` with 5 of 7 false and empty frames |
| PNG census, committed frames | Pillow over `output/` against the 2C02 set | `nes_title_frame.png` 256x240, 11 RGB, share **1.0000**; `ui_battle_preview.png` 5 RGB 1.0000; `ui_dialogue_preview.png` 5 RGB 1.0000; `bg_battle_preview.png` 1560x696 16 RGB 1.0000; `chars_contact.png` 736x2768 25 RGB 1.0000; `sprites_v2_sheet.png` 1024x5360 19 RGB 1.0000; `crawl_mid.png` 768x720 4 RGB 0.9667 |
| PNG census, illegal surfaces | Pillow | `battle_font_3x.png` 768x1448, 6 RGB, share **0.0358** (10-26 09:41); `title_ui_preview.png` 1920x784, 9 RGB, share **0.0109**; `drive_corridor_preview.png` 8 RGB and `drive_gantry_preview.png` 7 RGB both 1.0000 at 256x240 (10-26 09:59) |
| Window captures are not the rule's business | Pillow | `title_run_1.png` 784x759, 4716 RGB, share 0.9294, written 2026-10-25 21:38; `intro_1.png` 784x759, 266 RGB, 0.9294, 2026-10-23. The viewport is not an integer scale of 256x240, so about 7 percent of pixels are blends. Legality is judged on 256x240 frames only |
| Demo artifacts | `output/demo/*_verify.json` | `run_001_verify` ok false; `run_002_verify` ok true (10-23); `demo-box`, `demo-talk`, `demo-walk`, `nightly-2026-10-26` all ok true. Each states in its own `audio` field: `rendered stand-in ... not the game's live output` |
| The cut that would be submitted | `output/demo/DEMO-CUT-V3.mp4` 9446735 B and `DEMO-CUT-V3-captioned.mp4` 8798087 B, both 16:19 | `grep -l DEMO-CUT-V3 output/demo/*.json output/*.json` returns nothing: **no verify file covers either cut** |
| Root docs | `ls -la README.md LICENCE CREDITS.md` | `README.md` **2885 B, written today 16:35** (refresh 11 measured 12887 B at 06:14); `LICENCE` 5040 B from 10-23; `CREDITS.md` 14411 B from today 09:44 |
| README checker | `tests/test_check_readme.py` (shard 0) | `test_check_readme.py::test_the_real_readme_passes_the_real_tree` **FAILED** |
| Board | read-only copy of `kanban/boards/nayil-ops/kanban.db` | 1803 cards, 154 open. Done since 10-22: R24 SLICE-ROUTE `t_e063f248`, R25 TITLE-PATH `t_136b5d08`, R26 SAVE-SLICE `t_7098c5fe`, R27 GAME-OVER `t_24eab5ff`, R45 README-SLICE `t_8d7bad5f`, R48 BATTLE-BG-WIRING `t_59bfc884`, R51 BUG-TRIAGE `t_5c018549`, AUTO-GATE-GREEN `t_dacb50c7`, SFX-WIRE-PROOF `t_0cac113b`, SUBMISSION-KIT `t_7b2f6aae` |

No key or login file was opened and no value from one appears on this page. Only paths, sizes, test output and pixels appear here. The suite ran on Pine; the only Python on this PC was three read only JSON and PNG probes plus the build.

## 1. The 22 row table

Scale, unchanged: 0 nothing, 1 spec only, 2 code or data but unproven in the game, 3 proven in the running game with a capture or a test, 4 polished.

| # | Subsystem | Before 22 | Prev 11 | After 12 | Measured evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Title screen | 3 | 3 | 3 | **Not re-earned.** `capture_title.py` exited 4 on the idle gate at 17:30. Held on the committed frame, which my census puts at 256x240, 11 RGB, share 1.0000. Newest window capture is 10-25 21:38 |
| 2 | Intro crawl | 3 | 3 | 3 | **Not re-earned.** No live run today; `crawl_mid.png` 768x720, 4 RGB, share 0.9667, file from 10-22. Held |
| 3 | Drive cutscene | 1 | 2 | 2 | Room and data exist (`rm_pp_drive`, `drive_to_southampton` on map `drive_m4_corridor` in a 15 scene file, my build reports `ro=4`), and both drive previews are 256x240 at share 1.0000. Not 3: no capture of the drive in the running game, and card `t_2a743083` measures 12 of 12 drive shots at 0.0000 to 0.0167 |
| 4 | Overworld movement | 3 | 3 | 3 | `tests/test_move_hold.py` and `tests/test_overworld_world.py` ran in shard 2 and are in no FAILED line, so the walk path has a test. No live capture today. Held |
| 5 | Maps and doors | 2 | 2 | 2 | `data/slice.json` carries the 8 step route with `lose: gameover`; `test_route_continuity.py` ran green. Held down by `test_check_data.py::test_real_data_passes` FAILING today, and no door traversal has a capture |
| 6 | Dialogue and talk system | 3 | 3 | **2** | **Dropped.** Four box and checker tests FAIL on today's tree: `test_dialogue_v2.py::test_every_page_is_inside_the_spec_05_box`, `test_dialogue_v2.py::test_the_checker_refuses_a_page_line_one_character_too_long`, `test_slice_story.py::test_every_dialogue_line_fits_the_spec_05_box`, `test_slice_story.py::test_the_simulation_is_the_checkers_and_the_checker_passes`; `test_check_data`, `test_schemas` and `test_project::test_data_passes` all print an assertion beginning `['data/dialog...`. Refresh 11 held this at 3 because it could not see the v2 work |
| 7 | Battle and the talk fight | 2 | 2 | **3** | **Raised, and it is the biggest single mover.** `output/first_fight_verify.json` (written 08:46, after refresh 11 measured the old red file) proves the fight on screen: box at t=58.0, FIGHT row with 5 clusters at t=62.0, victory text at t=134.0, `PP: battle start` in the log, no crash, 145 s video. Proof of function, not of colour: same file, `game_picture_ok` false (blocker B3) |
| 8 | Enemies | 2 | 2 | 2 | `enemies_preview_3x.png` unchanged and `test_enemy_phases.py::test_the_shipped_data_passes_every_checker_rule` FAILS today. Held |
| 9 | Party and stats | 2 | 2 | 2 | `data/characters/party.json` only, no test named for stats, no capture of a stat number on screen. Held |
| 10 | Save and load | 2 | 3 | 3 | Held at refresh 11's 3: `output/save_capture_verify.json` (10-24 20:47) is 20 `ok: true` over 18 checks including `CONTINUE landed on the saved tile`. New red leg today: `test_save.py::test_check_data_passes_on_a_private_copy_of_the_data` FAILS, which is the data tree, not the save logic |
| 11 | Ledger | 2 | 2 | 2 | `tests/test_ledger.py` ran in shard 2 and is in no FAILED line. Still no capture that reads a ledger row back, and LEDGER-PROOF is now card `t_73295f13` (blocked). Held |
| 12 | Audio bus and cues | 3 | 3 | 3 | My build was compile only and launched nothing, so no audio line exists today. Held on the earlier live evidence |
| 13 | Music per scene | 2 | 2 | 2 | `test_demo_bed.py::test_all_32_beats_stay_accounted_for` and `::test_no_segment_carries_the_drive_cue` both FAIL with SystemExit. Held |
| 14 | SFX | 3 | 3 | 3 | `tests/test_sfx.py` did not fail, and SFX-WIRE-PROOF `t_0cac113b` is done. No new live capture. Held |
| 15 | UI windows and menus | 2 | 2 | 2 | The three `test_nes_check.py` failures of 10-22 are gone, and `ui_battle` and `ui_dialogue` previews measure 5 RGB at share 1.0000. Held at 2 by `title_ui_preview.png` at **0.0109**, the same surface refresh 11 held it on, and I did not run `nes_audit_all` today |
| 16 | Art pipeline | 2 | 2 | 2 | Nine of the 11 art test names red on 10-22 are green (`test_make_title_ui` 5, `test_title_art_v2` 2, `test_scene_palette_set` 1, `test_make_title_world` 1 all in no FAILED line), and the 06:28 stale `scene_palettes.json` red is gone too. Held at 2 by `test_look.py` still failing 4 tests and by `battle_font_3x.png` at share 0.0358 |
| 17 | Sprites per character | 2 | 2 | 2 | `sprites_v2_sheet.png` is now 1024x**5360** against refresh 11's 4592, so rows were drawn, and it measures 19 RGB at share 1.0000; `chars_contact.png` 25 RGB at 1.0000. Not 3: no capture shows a character drawn on screen in the fight run. Held |
| 18 | Backgrounds per scene | 3 | 2 | 2 | Four `bg_battle_*_frame.png` legal and `bg_battle_preview.png` 16 RGB at 1.0000, but refresh 11's reason for the drop (8 of 8 `*_text_preview` and `*_fight_preview` at 0.2222 and 0.4222) was not re-measured by me, so I do not move it either way. Held at refresh 11's 2 |
| 19 | Build and packaging | 3 | 3 | 3 | My build is exit 0 with four rooms and 896 scripts. Not 4: no install step, no zipped artifact, exe still the older runner. Held |
| 20 | Tests and gates | 2 | 2 | 2 | **Worse, from 1 red to 29.** 1854 passed, 29 failed, 3 unrun. 23 of the 29 names live in test files that existed at 06:28 when they held 1 red. Held at 2, which is the floor for this row |
| 21 | Capture and demo tooling | 2 | 3 | 3 | `test_play_demo.py` (9 red on 10-22) and `test_capture_title.py` (5) are in no FAILED line, `test_first_fight_capture.py` and `test_play_demo_cover.py` ran green, and five demo verify files hold `ok: true`. Held at 3, for two reasons named in blockers: the tool's live run was refused at 17:30, and no verify file covers DEMO-CUT-V3 |
| 22 | Docs and repo hygiene | 1 | 3 | **2** | **Dropped.** `README.md` is 2885 B written today at 16:35, against refresh 11's 12887 B at 06:14, and `test_check_readme.py::test_the_real_readme_passes_the_real_tree` FAILS. `LICENCE` 5040 B and `CREDITS.md` 14411 B still exist, which is why it is not 1 |

Means: `2026-10-22` 50 of 110, **2.2727**. `2026-10-26 06:28` 54 of 110, **2.4545**. `2026-10-26 17:36` 53 of 110, **2.4091**.
Against refresh 11: two rows down (6 dialogue, 22 docs), one row up (7 battle), nineteen held. No row is at 4.

## 2. What moved, in plain terms

Up: the first fight. This is the only row that earned a rise, and it earned it on a new artifact: the 10-22 audit had no capture of a fight, refresh 11 found the capture red with empty frames, and today's file shows the box, the FIGHT row and the victory text at named timestamps with no crash.

Down: dialogue, from 3 to 2, because the box and checker tests are red while `t_df00acbe` rewrites every line; and docs, from 3 to 2, because the 12887 byte README was replaced by a 2885 byte one that fails its own checker.

Flat but worth naming: the drive row and the save row both stood still for good reasons (drive blocked on a palette ruling, save holding on a 10-24 capture); the art pipeline recovered nine test names and stayed at 2 because `test_look` is still red; the test row got much worse without passing through a lower number, because 2 is already the bottom rung that still means "code exists".

Fixed by name since 10-22: 28 tests across 9 files. `test_play_demo` 9, `test_capture_title` 5, `test_nes_check` 3, `test_make_title_ui` 5, `test_title_art_v2` 2, `test_scene_palette_set` 1, `test_make_title_world` 1, `test_intro` 1, `test_make_env_ship` 1.

New since the 06:28 page: 28 test files, and 29 reds of which 6 sit in those new files. The other 23 sit in files that existed at 06:28. Whether each of those 23 is a new test added to an old file or a real regression cannot be told from the Pine result files, because their `results_txt` is truncated at 4000 characters and carries the summary only. That limit is itself a finding: a gate whose evidence is truncated cannot be triaged.

## 3. The top 5 blockers to a playable title to first fight slice

B1. The dialogue box is red, and it is the surface the talk fight is judged on. Nine of the 29 failures touch data or dialogue: `test_check_data::test_real_data_passes`, `test_schemas::test_real_data_matches_every_schema`, `test_project::test_data_passes`, `test_dialogue_v2` x2, `test_slice_story` x2, `test_save::test_check_data_passes_on_a_private_copy_of_the_data`, `test_enemy_phases::test_the_shipped_data_passes_every_checker_rule`. One of them is the checker's own negative test, so today the checker cannot prove its rule either. Cards: `t_fffc168b` PP-HEAD-COHERENT (gamedev, running), `t_9d6c1f43` GATE4-RERUN (testing, blocked), `t_df00acbe` PP-VOICE-1 (assistant, running). Uncovered: no card owns the spec 05 box width against the rewritten lines. Proposed card: **DIALOGUE-BOX-RED**, owner builder, to be created after PP-VOICE-1 lands, acceptance list the four named tests plus a green `test_check_data`.

B2. No live capture of anything could be taken today, so every row that says "proven in the running game" rests on a capture from 10-25 or earlier. My title capture exited 4: `idle gate REFUSED: a desktop automation is running (codex-computer-use-swift.exe, codex.exe)`. Cards: `t_84fe6ab8` QA-PLAYTHROUGH (testing, blocked for this exact reason) and `t_52166d5a` CAPTURE-QUIET (testing, blocked on the house being empty). Uncovered: no agent can fix this, because the fix is stopping a desktop automation. **Q: for Nayil**, not for gamedev: clear codex.exe for a 10 minute window so the title take, the route take and a fresh fight take can run in one pass.

B3. The first fight is not on the NES palette. Same artifact as row 7: `game_picture_ok` false with game share 0.5477 to 0.5638 at the three battle samples against a 0.90 floor, `nes_palette_ok` false, `look_rule.ok` false under RULE 0 point 1, and `battle_font_3x.png` measures share **0.0358**, the lowest legal share I found in `output/`. Cards: `t_73e40064` (blocked, the cursor palette rule needs a decision), `t_6420e93e` ARENA-HAZARD-ROLE (gamedev, blocked), `t_a1170172` (done, and it fixed the title frame, not the battle). Uncovered: no card owns the battle screen's colours against the 2C02 set. **Q: for gamedev** on the re-cut, because a palette re-cut is a spec decision and this audit does not overrule a gamedev spec; the build card that follows is **BATTLE-PALETTE-LEGAL**, owner builder.

B4. The video the judges watch has no check on it. `DEMO-CUT-V3.mp4` (9446735 B, 16:19) and its captioned twin have no verify json at all, and every verify file that does hold `ok: true` says in its own words that its audio is a rendered stand-in, not the game's output. Cards: `t_70840bce` W4 JUDGE-PANEL (testing, running), `t_4da3eb20` PLAY-DEMO-POSTCOVER (gamedev, ready), `t_3a932e73` GEMINI-EYE (testing, blocked). Uncovered: nothing verifies the cut that ships. Proposed card: **DEMO-CUT-VERIFY**, owner testing, one run of the existing verifier against `DEMO-CUT-V3.mp4` plus a stated answer on the audio stand-in.

B5. The gate cannot be read. 29 failures on a dirty tree, 3 tests that cannot run on Pine at all, 23 of the 29 reds in files that held 1 red at 06:28, and Pine's `results_txt` truncated so the failure body is not recoverable from the result file. AUTO-GATE-GREEN `t_dacb50c7` is done, but it classified the 33 of 10-22, not these 29. Cards that look close and do not cover it: `t_9d9b5b1d` (gamedev, todo, the build step timeout), `t_3523f84a` (builder, blocked, the gate on HEAD), `t_fffc168b` (running). Proposed card: **GATE29-CLASSIFY**, owner testing, one table of the 29 split into real, Windows-only and dirty-tree-in-flight, with the command that proves each class, and the 6 in new files versus 23 in old files as the starting split.

## 4. Rows held at 2 or below, with no card that closes them

Listed only, none created. Owners as the board has them today.

1. **README-GREEN**, owner assistant: `README.md` was replaced today by a 2885 byte version that fails `test_check_readme.py::test_the_real_readme_passes_the_real_tree`. Row 22 went from 3 to 2 on it. This is the cheapest fix on the page.
2. **BATTLE-FONT-LEGAL**, owner builder: `battle_font_3x.png` at share 0.0358 is the lowest legal share in `output/`, and the fight's command labels are drawn with it (row 16, blocker B3).
3. **TITLE-LIVE-RECAPTURE**, owner testing: one fresh 256x240 title frame from the running game, since the newest window capture is 10-25 21:38 and the committed frame is 10-21 (row 1). It waits behind B2.
4. **PARTY-STATS**, owner builder: `data/characters/party.json` against the stat model, with a test that a level up changes a displayed number. Still no card and no test named for stats (row 9).
5. **GATE-RESULT-FULLTEXT**, owner testing: keep the whole pytest output of each Pine shard, not the 4000 character tail, so a red can be triaged from the result file alone. Without it every later classification pass pays for a rerun (row 20, blocker B5).

## 5. Verdict

The build and the suite both run, and the project is bigger than it was this morning: four rooms compile from today's source (my run, exit 0, 896 scripts), 1854 tests pass on Pine against 1553 at 06:28, the first fight now has a capture whose six checks pass, and 28 tests that were red on 10-22 are green by name.

The slice is not playable on evidence. The fight capture fails its own picture check on the palette rule, the demo cut that would be judged has no verify file, the dialogue box is red while its lines are rewritten, the root README regressed to a version that fails its own checker, and no live capture of any kind could be taken today because a desktop automation holds the window. The mean went from 2.4545 to 2.4091 on the three rows that moved.

P: build exit 0, 4 rooms, 896 scripts, nothing launched.
P: suite 1854 passed 29 failed 3 unrun on Pine, 117 of 121 files offloaded; 23 of the 29 reds are in files that held 1 red at 06:28.
P: first fight capture 6 of 7 checks true, game picture share 0.5477 to 0.5638 against a 0.90 floor, battle font share 0.0358.
P: mean maturity 2.2727 on 10-22, 2.4545 at 06:28, 2.4091 now; rows 6 and 22 down, row 7 up, no row at 4.
P: live capture refused at 17:30 with EXIT 4 on the idle gate (codex.exe running).
Q: for gamedev: whether the battle screen's colours are re-cut now or accepted as they are, alongside the drive palette already queued as `t_f034f9d0`. This audit does not overrule a gamedev spec.
Q: for Nayil: clear codex.exe for a 10 minute window so the capture tools can produce a live frame and a live route take today.
