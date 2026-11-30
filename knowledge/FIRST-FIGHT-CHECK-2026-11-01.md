# FIRST-FIGHT CHECK, 2026-11-01 (card t_1e73b26f)

Verdict: no check could be measured. The capture tool refused to open a window, exit 4, because a
desktop automation is running on this PC. All seven checks are UNKNOWN. Nothing here is a pass and
nothing here is a fail.

## 1. The command and its raw output

    cd D:/AI Agent Automations/Shared/projects/primordial-paradox
    .venv/Scripts/python.exe tools/capture_first_fight.py

    P: idle gate REFUSED: a desktop automation is running (codex-computer-use-swift.exe, codex.exe)
    and it presses keys and moves the mouse itself, so the 120 s of quiet cannot happen while it runs.
    That input is not Nayil at the keyboard; it is why this gate kept answering 'input 329 s ago'.
    A window opened now would be covered by that automation mid recording. Stop it
    (codex-computer-use-swift.exe, codex.exe), then run this again.
    exit=4

Six more gate polls at 30 s spacing, 180 s of waiting in total, refused every time
(`.venv/Scripts/python.exe tools/idle_check.py`, exit 4 each poll, last poll reported input 618 s
ago). `tasklist` shows `codex.exe` (22132) and `codex-computer-use-swift.exe` (26764) live. The gate
refuses on the process, not on the idle clock, so waiting longer does not clear it. Opening the
window anyway with `--force` would put the game under an automation that is pressing keys right
now, and the recording would be of that, not of the fight. Not done.

## 2. The artefacts on disk are not evidence for this card

    output/first_fight_capture.mp4      2026-10-26 08:46
    output/first_fight_verify.json      2026-10-30 21:29  (the t_5d4a1fa8 baseline, ok=false)

Both predate the two commits that carry the work this card checks:

    5a963796  2026-11-01 12:51:21  the route fight's enemy slot carries the sailor's sheet
    cc2c9f15  2026-11-01 12:52:46  hp and will read from one hud reader, and printed where the arena cannot cover them

## 3. Second blocker, a clean window would still not score the fixes

a) The build is older than the fixes.

    output/PrimordialParadox/PrimordialParadox.win   2026-11-01 12:46:44   675916 B
    sha256 af0d9acf78d519967d7f42ad28df9da3ddcc6d3a2b99101ce597fdd823d25f46

    `find game -name "*.gml" -newer ...PrimordialParadox.win` -> game/scripts/pp_battle_director/pp_battle_director.gml
    only. The compiled data file was written five minutes before the two commits landed.

    Strings read out of the compiled data file (`grep -ac` counts, `grep -ac "battle start"` is the
    control that the read works):

        battle start      1     control, old code present
        muted             1     control, old code present
        WILL              1     control, old code present
        hud HP            0     the t_8dcd842f reader's own log prefix is absent
        navy_sailor_big   0     the t_021a589c sheet name is absent

    So the built game cannot contain either fix. A run against it would score pre-fix code and any
    red would be an artefact of the stale build.

b) The route moved under the capture tool. `data/slice.json`, uncommitted right now, inserts a new
   step between the gate and boarding:

        gate -> office (scene quay_dock_office_play, card t_1163ca72) -> boarding -> fight

   `tools/capture_first_fight.py` still documents and schedules the old chain
   "title -> crawl -> drive -> arrival -> gate -> boarding -> fight" (module docstring line 27, and
   `ROUTE_Z_LAST_S = 44.6  # the boarding scene has ended by here` at line 156). Its press cadence
   has no press for a scene that did not exist when the cadence was measured. The office beat also
   takes a typed line in the game's own text box, and this tool only presses keys. Whether confirm
   presses alone walk through that beat is unverified; what is certain is that the capture's fixed
   schedule no longer matches the route `data/slice.json` declares.

## 4. Per-check verdict

    battle_box_in_sample      UNKNOWN   no frame sample exists for this build
    fight_command_in_sample   UNKNOWN   same
    victory_text_in_sample    UNKNOWN   same
    muted_line_in_log         UNKNOWN   no new run log (`build/first_fight_game.log` not rewritten)
    battle_start_in_log       UNKNOWN   same
    no_crash_in_log           UNKNOWN   same
    video                     UNKNOWN   no new recording, the mp4 on disk is from 2026-10-26

The four things the card asks a person to confirm on the frames are therefore also unconfirmed: HP
20/20 legible on screen, the enemy not drawn as a white block on screen, 8 turns of FIGHT reaching
the victory panel, and the battle backdrop carrying no deep-blue off-palette colour. No on-screen
symptom can be named, because no window opened.

## 5. What was verified without a window (code and data, not frames)

    keys unchanged          `git status` on game/scripts/pp_input is empty. The input table is untouched.
    TALK budget             tutorial_sailors talks_to_spare 3 in HEAD and in the worktree. The one added
                            "talks_to_spare": 3 in the encounters diff belongs to the new morgan_gate row.
    Meta TALK replay path   pp_config.gml:13 `#macro PP_TALK_LIVE_MODE "replay"`, pp_talk_live.gml:61
                            mode_default: "replay", tools/ai_bridge.py replay rung. Present.
    enemy asset             game/datafiles/art/navy_sailor_big.png, 1694 B, 3 drawn frames (idle, idle,
                            hurt with X eyes), transparent background, 5 opaque colours. Not a white block
                            at the asset level. tests/test_battle_room_sprites.py:107 asserts the slot
                            carries that sheet pixel for pixel.
    HP readout              tests/test_battle_hud.py:368 asserts the reader asks for ["HP 20/20", "WILL 3/3"].
    progress from data      tests/test_first_fight.py 26 passed. tests/test_battle_hud.py,
                            test_battle_room_sprites.py, test_enemy_phases.py, test_fight_endings.py
                            54 passed.

These say the code and the data are in place. They do not say the fight draws correctly, and this
card is about the drawing.

## 6. To unblock, in this order

1. Stop `codex.exe` and `codex-computer-use-swift.exe` so the desktop is quiet.
2. Rebuild so the data file carries both fixes (Igor, compile only, nothing launched):
   `Igor.exe /uf="C:/Users/naran/AppData/Roaming/GameMakerStudio2-LTS2026" /rp="C:/ProgramData/GameMakerStudio2-LTS2026/Cache/runtimes/runtime-2026.0.0.23" /project="D:/AI Agent Automations/Shared/projects/primordial-paradox/game/PrimordialParadox.yyp" /config=Default -- Windows Compile`
3. Either bring `tools/capture_first_fight.py`'s schedule up to the `office` step, or run the check
   against a commit whose `data/slice.json` still goes gate -> boarding.
4. `.venv/Scripts/python.exe tools/capture_first_fight.py`, then read `output/first_fight_verify.json`
   and the frames under `output/first_fight_frames/`.

Nothing was fixed, no threshold touched, no source file edited by this card.
