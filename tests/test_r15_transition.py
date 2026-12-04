#!/usr/bin/env python3
"""R15 trans: boss intro dialogue is visible on the stance screen and the
exit is a fast wipe, not a hard cut to the battle menu.

Broken path (before this fix): pp_battle_step_intro at line 832 set
intro_stance true and entered quay_percy_intro through pp_battle_say,
but pp_battle_draw suppressed the message box while _intro_stance_on
(line 2981), so the player pressed Z through invisible pages and the
screen jumped straight to the menu.

Fix: the board types on a paper plate in the gap between the banner
(y 0 to 55) and the stance top (y 92), the stance flag still clears
exactly in pp_battle_after_message when the board closes, and the
stance then slides out over PP_INTRO_WIPE_STEPS.

Run: .venv/Scripts/python.exe -m pytest tests/test_r15_transition.py -q
No em dash or en dash anywhere in this file.
"""
from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRECTOR = os.path.join(ROOT, "game", "scripts", "pp_battle_director", "pp_battle_director.gml")
CONFIG = os.path.join(ROOT, "game", "scripts", "pp_config", "pp_config.gml")


def read(path):
    with open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def function_body(text, name):
    start = text.find("function " + name + "(")
    assert start >= 0, name
    nxt = text.find("\nfunction ", start + 1)
    return text[start:] if nxt < 0 else text[start:nxt]


def director():
    return read(DIRECTOR)


def test_intro_dialogue_draws_on_the_stance_screen():
    draw = function_body(director(), "pp_battle_draw")
    banner = draw.find('pp_font_draw_centre("PERCY SKYE"')
    assert banner >= 0
    block = draw[banner:banner + 2000]
    assert "pp_text_board_draw(_battle.messages, 16, 60)" in block, "board must type on the stance screen"
    assert "!is_undefined(_battle.messages) && _battle.phase == PPBattlePhase.message" in block


def test_text_plate_sits_between_banner_and_stance_top():
    draw = function_body(director(), "pp_battle_draw")
    banner = draw.find('pp_font_draw_centre("PERCY SKYE"')
    block = draw[banner:banner + 2000]
    # Banner ink ends at 55, stance top is 92, plate is 56 to 88.
    assert "draw_rectangle(8, 56, PP_FRAME_W - 8, 88, false)" in block
    assert "pp_role_colour(\"paper\")" in block
    # The top message box stays suppressed over the stance.
    assert "!is_undefined(_battle.messages) && !_intro_stance_on" in draw


def test_stance_flag_clears_exactly_when_the_board_closes():
    after = function_body(director(), "pp_battle_after_message")
    clear = after.find("_battle.intro_stance = false")
    assert clear >= 0
    assert "_battle.messages = undefined" in after
    # Both happen in pp_battle_after_message, the one board close door,
    # and the wipe is armed from the flag as it was before the clear.
    assert after.find("_battle.messages = undefined") < clear
    assert "var _was_intro_stance" in after
    assert after.find("var _was_intro_stance") < clear
    assert "_battle.intro_wipe = true" in after


def test_wipe_step_count_is_in_the_fast_range():
    config = read(CONFIG)
    match = re.search(r"#macro PP_INTRO_WIPE_STEPS (\d+)", config)
    assert match, "PP_INTRO_WIPE_STEPS must exist in pp_config"
    steps = int(match.group(1))
    assert 1 <= steps <= 20, f"wipe must be fast, got {steps}"
    # 16 steps at 16 px per step crosses the 256 px frame exactly.
    assert steps * 16 == 256


def test_wipe_reuses_the_entry_slide_and_holds_input():
    field = function_body(director(), "pp_battle_draw_field")
    assert "_battle.phase == PPBattlePhase.menu" in field
    assert "phase_steps * (PP_FRAME_W div PP_INTRO_WIPE_STEPS)" in field
    assert "phase_steps * 16" in field, "entry slide is untouched"
    step_menu = function_body(director(), "pp_battle_step_menu")
    assert "_battle.intro_wipe" in step_menu
    assert "PP_INTRO_WIPE_STEPS" in step_menu


def test_stance_art_and_position_unchanged():
    field = function_body(director(), "pp_battle_draw_field")
    assert 'pp_art_draw("boss_stance_r3", 0, _slide, pp_battle_bg_y() + 92' in field
    assert 'pp_art_draw("boss_stance_r3", 0, _slide + 2, pp_battle_bg_y() + 94' in field
    assert "draw_rectangle(0, 200, PP_FRAME_W, PP_FRAME_H, false)" in field


def test_no_long_dashes_in_new_code():
    for path in (DIRECTOR, CONFIG):
        text = read(path)
        assert "\u2014" not in text and "\u2013" not in text, path
