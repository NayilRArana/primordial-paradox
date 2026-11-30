# HUD, command box, damage and WILL evidence for card t_3f7a345f

Measured on this host 2026-10-30 between 21:25 and 21:55 local. Repo:
`D:/AI Agent Automations/Shared/projects/primordial-paradox`, branch master, working tree dirty (another card's
uncommitted hunks, see section 4).

Status at the time of writing: every acceptance bullet is IMPLEMENTED in the current source; four of the five are
MEASURED on a recording already on disk, one (the WILL meter moving) has no recording on disk that can show it, and
the fresh take the card asks for could not be taken: `capture_first_fight.py --idle-wait 900` spent the whole fifteen
minutes waiting and exited 4 because a desktop automation (`codex.exe`, `codex-computer-use-swift.exe`) is resident
on this host. Section 6 states the exact blocker and the exact commands that clear it.

## 1. The five acceptance bullets, one line each

| bullet | source (file:line) | measured evidence |
| ------ | ------------------ | ----------------- |
| HP readout legible, 20/20 at fight start | `pp_battle_director.gml:1293` | 42 frames carry the exact glyph pattern (section 2) |
| command box FIGHT / POWER / TALK / SPARE / ITEM | `pp_battle_director.gml:1479-1516`, `pp_battle_commands.gml:9-18` | five labels inked at their own cells, window paper 0.9526 |
| visible cursor and selection | `pp_battle_director.gml:1497-1500` (triangle), `pp_battle_commands.gml:64` (`pp_command_move`) | 20 to 22 px triangle on the FIGHT row, 0 on the other four rows |
| FIGHT reduces enemy HP | `pp_battle_director.gml:371, 446, 466, 472` | enemy bar 64 columns at the fight's first frame, 1 at its last |
| WILL bar moves on relevant actions | `pp_battle_text.gml:553-559`, `pp_talk_live.gml:914-917`, drawn at `pp_battle_director.gml:1275-1284` | NOT on any recording on disk (section 3) |
| PP-KNIFE swing on FIGHT | `pp_battle_director.gml:256-296`, data `items.json` `dads_good_knife.slash_frames [1,2,3]` | swing code reads the weapon row; not separately measured here |

Nothing was changed in this card. The implementation is already in the tree: the recording on disk (2026-10-26)
shows the HP line, the five labels, the cursor and a working damage ramp, and the source that draws them has been in
the tree since 2026-10-27.

## 2. What "HP 20/20" was measured as, not guessed

The line is `pp_font_draw("HP " + hp + "/" + max_hp + "   WILL " + will + "/" + will_max, 16, 156, 1)`, an 8 px
glyph pitch, so each character owns a fixed 8 x 8 cell at x 16 + 8 i, y 156 to 163. The glyph ink on these frames is
the sheet's own white, measured as `(255,255,255)` plus near neighbours within 12; the ground it sits on is the deck
strip's `dim` `(74,74,88)` and its dither partner `(10,6,20)`.

`HP 20/20   WILL 3/3` is 19 characters. Its five spaces fall on cells 2, 8, 9, 10 and 15 (0 based). On the recording:

    frames with the exact blank-cell pattern [2, 8, 9, 10, 15]: 42 of 145
    first f_0058.png, last f_0136.png
    ink px per cell on the first such frame:
      [31, 27, 0, 25, 19, 7, 28, 20, 0, 0, 0, 32, 21, 18, 18, 0, 22, 7, 23]

A line that read 20/20 anywhere else, or that held a different label, could not produce that blank pattern and that
ink. 42 consecutive battle frames is the whole fight, from the first menu frame to the result panel.

Colours: 112 px of the band are pure white on f_0065, the rest is the strip's own `dim` and `ink`; the band is not
washed out or clipped. The band is 22 cells wide from x 16 to x 191, inside the 256 px frame.

## 3. The command box, the cursor, the damage ramp, and the WILL meter

Command box, f_0061 (window paper 0.9526 of its interior, drawn at (8, 168) to (248, 232)):

    FIGHT 119 px | POWER 104 px | TALK 93 px | SPARE 94 px | ITEM 102 px
    cursor triangle, `text` role, at (24-10, 176) to (24-4, 184): 22 px on f_0061
    same triangle on the other four rows: 0 px, on all 145 frames

30 frames carry a 20 to 22 px triangle on the FIGHT row and none on any other row, which is the cursor being drawn
once, where the table puts FIGHT (`pp_command_table` lists FIGHT first and `battle.cursor` starts at 0).

Enemy HP bar, track (8, 100) to (71, 103), fill in the `text` role, measured as filled columns:

    f_0058..f_0063  64   the fight opens with the bar full
    then            55, 55, 55, 55, 46, 46, 46, 46, 38, 38, 38, 29, 29, 29, 29, 21, 21, 21, 21,
                    12, 12, 12, 12, 4, 4, 4, 1, 1, 1, 1
    f_0137 onward   12   the result frames, where the bar is no longer the fight's

The frames immediately after a hit read lower than the bar is (f_0064 reads 42 columns) because the damage popup is a
plate drawn over the enemy slot and over the bar's middle (x 33 to 47 are the plate's own ink and glyph). The menu
frames either side of each popup carry the bar's true width, and that series only ever steps down: 64, 55, 46, 38, 29,
21, 12, 4, 1. Damage lands, the bar empties, and the result panel follows.

WILL meter: the meter is `battle.talk_mercy`, drawn at (8, 112) label and (8, 120) to (71, 123) track, filled in the
`text` role. On the FIGHT take that track carries 0 filled columns on all 42 battle frames, which is correct: the
only things that move `talk_mercy` are `pp_talk_apply` (authored TALK options, `pp_battle_text.gml:556`) and the live
TALK answer (`pp_talk_live.gml:916`), and a FIGHT only run never opens TALK.

The older TALK take on disk cannot close that gap: `output/first_fight_talk_capture.mp4` is dated 2026-10-24 16:00,
74 frames, and the meter was added on 2026-10-26 (card t_ee178652). Measured on its frames, the (8, 120) track does
not exist at all and the (8, 100) bar reads 6 to 8 columns, so it is a different battle screen. No file in this tree
shows the WILL bar moving.

## 4. Build against source, so the take's age is not mistaken for the code's

    output/PrimordialParadox/PrimordialParadox.win   2026-10-30 03:47   606,412 bytes
    pp_battle_director.gml                          2026-10-27 14:05
    pp_battle_commands.gml                          2026-10-27 04:39
    pp_battle_text.gml                              2026-10-27 14:06
    pp_app.gml                                      2026-10-30 20:54
    output/first_fight_capture.mp4 (the take above)  2026-10-26 08:46

The built game contains the battle HUD, the command box and the damage path, because every battle file is older than
the build. It does NOT contain pp_app's 20:54 change, which is another card's `pp_talk_persona` registration. The
recording is four days older than the battle files, which is why its command window has no `HELD: Dad's Good Knife`
line (the (16, 224) to (191, 231) row is pure paper on f_0061); that line is in the current source at
`pp_battle_director.gml:1515`.

Uncommitted in these files, and not touched by this card:

    pp_battle_director.gml  +54  card BATTLE-FULL: hurt_flash, shake, skip_enemy_turn, pp_battle_act_apply, hit cue
    pp_app.gml              +1   pp_app_register(PPMode.talk_persona, pp_talk_persona_mode())

## 5. Tests run, and the interpreter that runs them

    cd "D:/AI Agent Automations/Shared/projects/primordial-paradox"
    python -m pytest tests/test_battle_draw.py tests/test_battle_font.py tests/test_first_fight.py \
        tests/test_fight_endings.py tests/test_enemy_phases.py tests/test_talk_live.py \
        tests/test_talk_baked.py tests/test_talk_guard.py -q
    -> 168 passed in 19.06 s

Interpreter note, measured twice: with the repo's `.venv/Scripts/python.exe` (3.11.9, no Pillow) the same command
gives 166 passed 2 failed, both on `ModuleNotFoundError: No module named 'PIL'` inside
`tools/capture_talk_live.py`; the interpreter on PATH (3.11.16, Pillow 12.3.0) gives 168 passed. The capture
tooling needs Pillow, so the two failures are the venv's, not the code's.

## 6. The fresh take, and why it is not in this report

    python tools/capture_first_fight.py --idle-wait 900

Started 21:31, exited 22:04 with code 4 after using the whole wait. The gate refused to open a window for the entire
900 s, repeating its own words every 21 s:

    P: idle gate waits: a desktop automation is driving the keyboard and mouse
       (codex-computer-use-swift.exe, codex.exe), which keeps the input clock reset; N s of 900 s waited

and then, at the end:

    P: idle gate REFUSED: a desktop automation is running (codex-computer-use-swift.exe, codex.exe) and it presses
    keys and moves the mouse itself, so the 120 s of quiet cannot happen while it runs. ... Stop it
    (codex-computer-use-swift.exe, codex.exe), then run this again, or wait for it to exit.

`tools/idle_check.py --min-idle 120 --json` answers `allowed: false` with those two images, and `idle_seconds` 9136.61
at 21:24 and 10489 at 22:04, so the host has been quiet for nearly three hours and the refusal is the resident
processes, not Nayil's input. `--force` is the person-at-the-keyboard override and was not used: the gate exists so a
window is never opened under an automation that types into it. No window was opened by this card.

Also resident: `PrimordialParadox.exe` (PID 14924), a game window left open on the desktop from before this run. It
was not killed and not used; the capture tool matches windows by its own process id.

What clears it: quit `codex.exe` and `codex-computer-use-swift.exe` (or let them exit), then run the two takes:

    python tools/capture_first_fight.py --idle-wait 900      # HP line, command box, cursor, enemy HP ramp
    python tools/capture_talk_fight.py --idle-wait 900       # TALK path, the WILL meter filling

The second take is the one this card cannot do without: it is the only run that moves `talk_mercy`, so it is the only
run whose frames can show the WILL bar changing.

## 7. Guardrails this card did not move

Thresholds: `VIDEO_PICTURE_MIN` 0.90, `PALETTE_SNAP_TOLERANCE` 12, `PALETTE_SNAP_MIN` 0.90, `BATTLE_BOX_MIN` 0.70,
`BATTLE_BORDER_MIN` 0.70, `FIGHT_SPAN_MIN` 32, `FIGHT_INK_MIN` 20, `VICTORY_PANEL_MIN` 0.85, `VICTORY_WORD_MIN` 24,
`VICTORY_PRESS_MIN` 24, `GLYPH_CONTRAST_MIN` 24: untouched, no file under `tools/` was edited.

Routing: `data/slice.json`, `pp_slice_route`, `pp_slice_handoff`, `pp_route_*`: untouched.
Input keys: confirm Z and Enter, cancel X, arrows walk, F6 flips TALK replay to live: untouched.
TALK budget: `data/talk_live.json` tries_max 3, timeout_steps 780, will.max 100; `tutorial_sailors`
talks_to_spare 3, trust_per_talk 1; `navy_sailor` trust_to_spare 3: untouched.
Meta TALK replay: `PP_TALK_LIVE_MODE "replay"`, the tape lookup and the judge file: untouched.

## 8. Re-running the measurement that does exist

    cd "C:/Users/naran/AppData/Local/hermes/kanban/boards/nayil-ops/workspaces/t_f3b7c557"
    python probe_hud.py "D:/AI Agent Automations/Shared/projects/primordial-paradox/output/first_fight_frames" --json fight_probe.json
    python cursor_probe.py "D:/AI Agent Automations/Shared/projects/primordial-paradox/output/first_fight_frames"

`probe_hud.py` reads its colours from `tools/capture_first_fight.py`'s own `role_colours()` and its decoder from
`load_screen_pixels()`, so it measures the same pixels and the same palette the shipped verifier does.
