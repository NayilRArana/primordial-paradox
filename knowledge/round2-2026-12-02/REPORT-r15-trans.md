# R15 trans report: boss intro now transitions into the battle

Date: 2026-12-04. Time at build: 13:02 Pacific, hold on game window
launch runs until about 14:01, so no frames were captured. The six
r15-transition PNGs were not made, and that is recorded here rather
than faked.

## What broke, with evidence

Root cause candidate from the brief verified, not replaced.

1. game/scripts/pp_battle_director/pp_battle_director.gml line 832 to
   833, pp_battle_step_intro: at PP_INTRO_FLASH_STEPS plus
   PP_FRAME_SLIDE_STEPS (18) it sets _battle.intro_stance true and
   enters quay_percy_intro through pp_battle_say with after "menu".
2. pp_battle_say (line 1287) puts the board in the message phase.
   pp_battle_step_message (lines 1302 to 1320) types it, advances
   pages on confirm, and calls pp_battle_after_message when done.
3. The draw in pp_battle_draw suppressed the only text for those
   pages: line 2955 before this fix, the message box branch required
   "!is_undefined(_battle.messages) && !_intro_stance_on", and the
   _intro_stance_on block (lines 2924 to 2933) drew only the banner
   (PERCY SKYE, Reincarnation of Poseidon, PRESS Z). So the player
   pressed Z through invisible dialogue.
4. pp_battle_after_message (line 1329) cleared intro_stance and set
   the menu phase in one step (line 1396). No wipe, no fade, a hard
   cut from the stance screen to the battle menu and sprites.

The diag script knowledge/round2-2026-12-02/diag_r15_trans_trace.py
prints each of those lines; run it with the project venv python.

## What changed

Only the two owned game files changed.

game/scripts/pp_config/pp_config.gml
- Added PP_INTRO_WIPE_STEPS 16. At the entry slide speed of 16 px
  per step that crosses the 256 px frame, about a quarter second.

game/scripts/pp_battle_director/pp_battle_director.gml
- Visible dialogue: inside the _intro_stance_on banner block, when
  the phase is message and messages exist, a paper plate is drawn at
  y 56 to 88 and pp_text_board_draw(_battle.messages, 16, 60) types
  the board on it. That gap sits between the banner (y 0 to 55) and
  the stance top (y 92), so the message box at y 0 to 48 stays
  suppressed and no head is cut. Banner, stance art, stance position
  (y 92, shadow at 94, ground band at 200) and Zander are untouched.
- Fast wipe: pp_battle_after_message still clears intro_stance at
  exactly the board close (captured first in _was_intro_stance), and
  when it was set with after "menu" it arms intro_wipe. The stance
  field branch now also covers menu with intro_wipe, and the slide
  runs as min(PP_FRAME_W, phase_steps * (PP_FRAME_W div
  PP_INTRO_WIPE_STEPS)), the entry slide in reverse. _intro_stance_on
  in pp_battle_draw covers the wipe, so enemy, party and plate wait
  it out, the turn banner and the command list are held, and
  pp_battle_step_menu returns early until phase_steps reaches
  PP_INTRO_WIPE_STEPS, then clears intro_wipe. No new system, the
  existing slide machinery only.

## Tests

New: tests/test_r15_transition.py, 7 tests. Pins the board draw on
the stance screen, the plate geometry, the flag clearing in
pp_battle_after_message, the wipe step count in the fast range
(1 to 20, and 16 times 16 equals 256), the slide reuse and input
hold, the stance art unchanged, and no long dashes.

Run with the project venv:
.venv/Scripts/python.exe -m pytest tests/test_r15_transition.py -q
Result: 7 passed.

Related, same venv:
tests/test_r9_boss_intro.py, test_r8_bridge.py, test_r3_wire.py,
test_intro.py, test_intro_skip.py, test_battle_draw.py,
test_final_battle.py, test_formal_battle_constants.py:
114 passed, 5 xfailed.
tests/test_battle_hud.py, test_battle_font.py, test_battle_morgan.py,
test_battle_equip.py, test_battle_room_sprites.py,
test_r9_battle_hud.py, test_three_battles.py, test_r2_round2.py,
test_morality.py: 124 passed, 1 xfailed.

No game window was launched. No art changed. No em or en dashes in
the changed game files or the new test (pinned by a test).

## Frames

Not captured: the hold on launching the game window was still in
force at 13:02. r15-transition-1.png through r15-transition-6.png do
not exist. After the hold, capture through the guarded drivers:
intro stance with dialogue typing, last page, wipe mid slide, first
menu frame after the wipe.
