#!/usr/bin/env python3
"""Regression tests for round2 R9 boss intro v2 (R8 addendum).

r8-boss-intro.png showed the top message box cutting both heads, Percy navy
uniform vanishing into flat teal, Zander legs gone, empty bottom box.

Fix in game/scripts/pp_battle_director/pp_battle_director.gml:
pp_battle_draw_field stance branch draws a light diagonal backdrop, speed
lines, and the stance whole at y 56 to 168 with a slide-in on intro steps.
pp_battle_draw skips the bottom band frame and the message box while the
intro stance is on, and draws an ink banner with PERCY SKYE and
Reincarnation of Poseidon plus PRESS Z at the top instead.

Run: .venv/Scripts/python.exe -m pytest tests/test_r9_boss_intro.py -q
No em dash or en dash anywhere in this file.
"""
from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRECTOR = os.path.join(ROOT, "game", "scripts", "pp_battle_director", "pp_battle_director.gml")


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


def test_stance_is_drawn_whole_below_the_banner():
    field = function_body(director(), "pp_battle_draw_field")
    # R10 v3: stance at y 88 to 200 so feet stand on the ground band and the
    # bottom third is used. The R9 pin was y 56 to 168 with an empty bottom.
    # R14: stance at y 92 to 204, 4 px overlap onto the ground band at 200,
    # so black shoes do not read as floating on the black band.
    assert 'pp_art_draw("boss_stance_r3", 0, _slide, pp_battle_bg_y() + 92' in field, "stance must draw whole at y 92, feet overlapping the ground band"


def test_backdrop_covers_the_whole_frame_and_ground_band_fills_the_bottom():
    field = function_body(director(), "pp_battle_draw_field")
    assert "draw_rectangle(0, 0, PP_FRAME_W, PP_FRAME_H, false)" in field, "paper backdrop must cover the whole frame so dark legs read"
    assert "draw_rectangle(0, 200, PP_FRAME_W, PP_FRAME_H, false)" in field, "ink ground band must fill from the feet to the frame bottom"
    assert 'pp_art_draw("boss_stance_r3", 0, _slide + 2' in field, "ink drop shadow behind the stance"


def test_backdrop_and_speed_lines_before_the_stance():
    field = function_body(director(), "pp_battle_draw_field")
    stance = field.find('pp_art_draw("boss_stance_r3"')
    assert stance >= 0
    before = field[:stance]
    assert 'pp_role_colour("paper")' in before, "light backdrop colour before the stance"
    assert "draw_triangle" in before, "diagonal split backdrop before the stance"
    assert "draw_rectangle" in before, "speed lines before the stance"


def test_stance_slides_in_on_the_intro_phase():
    field = function_body(director(), "pp_battle_draw_field")
    assert "phase_steps * 16" in field, "slide-in offset from intro phase steps"


def test_message_box_is_skipped_while_the_intro_stance_is_on():
    draw = function_body(director(), "pp_battle_draw")
    assert "!is_undefined(_battle.messages) && !_intro_stance_on" in draw, "message box must not draw over the intro"


def test_bottom_band_is_skipped_while_the_intro_stance_is_on():
    draw = function_body(director(), "pp_battle_draw")
    assert "!_intro_stance_on && _battle.phase != PPBattlePhase.menu" in draw, "bottom band must not draw over the intro"


def test_banner_names_percy_and_the_title():
    draw = function_body(director(), "pp_battle_draw")
    assert 'pp_font_draw_centre("PERCY SKYE"' in draw
    assert 'pp_font_draw_centre("Reincarnation of Poseidon"' in draw
    assert 'pp_font_draw_centre("PRESS Z"' in draw


def test_battle_sprites_stay_hidden_during_the_intro():
    draw = function_body(director(), "pp_battle_draw")
    assert "if (!_intro_stance_on) {\n        pp_battle_draw_enemy(_battle, _enemy_slot);" in draw
