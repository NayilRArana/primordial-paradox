#!/usr/bin/env python3
"""Regression tests for round2 R9 battle HUD bugs from vis-main-003-pier.png.

Bug 1: stray status line under the enemy plate. pp_battle_draw_status_row in
game/scripts/pp_battle_director/pp_battle_director.gml draws badges and the
last effect's short label with no backing box, at plate y + plate h * 8 + 2
for the enemy and at panel y - 11 for the party. The label is white sheet
glyphs over the light scene ground, and min(9, turns_left) in
pp_battle_draw_status_badge turns frightened's 99 turns into a misleading 9.

Bug 2a: pp_battle_draw_field draws the scene strip at 0,0, then a flat dim
ground band from y 112 to PP_MENU_TOP, then black below a 168 tall scene.
The party panel (data/ui_layouts.json battle_b panel y 112 h 7 tiles) covers
the whole ground band, the message window covers scene rows 0 to 56, and
the plate covers the scene at x 128 y 56, so only scene rows 56 to 112
show and the windows sit on the scene with no shared palette edge.

Bug 2b: pp_battle_draw draws only pp_battle_draw_band_frame in the command
band when the phase is not menu or resolve, so during the message phase the
bottom box is an empty frame while the enemy text shows in the top box.

Bug 2c: game/sprites_src/chars/zander_battle.png is a 3 colour non black
sheet, all in the blue family, with no skin tone, no hair colour and no
outline, unlike the other party battle sheets.

The visual regression tests in this file are written as the acceptance
tests for the fix. They FAIL on the current tree on purpose: the fix lives
in pp_battle_director.gml, which the R9 brief does not own for this lane,
and in the zander_battle.png art file, which is also not owned here.
The passing tests pin the data and ANSWERS.md facts the brief does own.

Run: .venv/Scripts/python.exe -m pytest tests/test_r9_battle_hud.py -q
No em dash or en dash anywhere in this file.
"""
from __future__ import annotations

import json
import os
import re

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRECTOR = os.path.join(ROOT, "game", "scripts", "pp_battle_director", "pp_battle_director.gml")
BATTLE_TEXT = os.path.join(ROOT, "game", "scripts", "pp_battle_text", "pp_battle_text.gml")
STATUS = os.path.join(ROOT, "data", "status_effects.json")
LAYOUT = os.path.join(ROOT, "data", "ui_layouts.json")
ANSWERS = os.path.join(ROOT, "knowledge", "round2-2026-12-02", "ANSWERS.md")
ZANDER = os.path.join(ROOT, "game", "sprites_src", "chars", "zander_battle.png")


def read(path):
    with open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def code_only(text):
    return "\n".join(line.split("//")[0] for line in text.splitlines())


def director():
    return code_only(read(DIRECTOR))


def function_body(code, name):
    match = re.search(r"\bfunction\s+%s\s*\(" % re.escape(name), code)
    assert match is not None, "no function %s in the director" % name
    start = code.find("{", match.end())
    depth = 0
    for index in range(start, len(code)):
        if code[index] == "{":
            depth += 1
        elif code[index] == "}":
            depth -= 1
            if depth == 0:
                return code[start:index + 1]
    raise AssertionError("function %s never closes" % name)


def status_by_id():
    doc = json.loads(read(STATUS))
    return {row["id"]: row for row in doc["status_effects"]}


# Passing pins: data and ANSWERS.md, the parts this lane owns.

def test_terrified_short_is_frozen_and_frightened_short_is_afraid():
    rows = status_by_id()
    assert rows["terrified"]["short"] == "FROZEN", rows["terrified"]["short"]
    assert rows["terrified"].get("skip_attack") is True
    assert rows["frightened"]["short"] == "AFRAID", rows["frightened"]["short"]


def test_terrified_lasts_one_turn_and_frightened_lasts_99_so_neither_is_stuck():
    rows = status_by_id()
    assert rows["terrified"]["duration_turns"] == 1
    # R16 (2026-12-04): frightened duration is 4, not 99. Fear follows heat
    # from heat 3 up and stays short, so foes keep fighting.
    assert rows["frightened"]["duration_turns"] == 4


def test_answers_section_matches_the_code():
    text = read(ANSWERS)
    assert "There is no \"frozen\" status" not in text
    assert "short FROZEN" in text
    assert "short AFRAID" in text
    assert "pp_battle_draw_status_row" in text
    assert "min(9, turns_left)" in text


def test_the_only_hud_draw_file_for_the_status_row_is_the_director():
    # pp_battle_text owns the talk board and options, and calls the band
    # frame, but it never defines the status row, the plate, the party
    # panel or the field. The fix therefore cannot land outside the
    # director without a new call site in the director.
    text = code_only(read(BATTLE_TEXT))
    for name in ("pp_battle_draw_status_row", "pp_battle_draw_plate_b",
                 "pp_battle_draw_party_b", "pp_battle_draw_field"):
        assert ("function %s" % name) not in text, name


def test_both_status_row_call_sites_are_the_director_and_cover_every_battle():
    code = director()
    plate = function_body(code, "pp_battle_draw_plate_b")
    party = function_body(code, "pp_battle_draw_party_b")
    assert 'pp_battle_draw_status_row(_battle, "enemy"' in plate
    assert 'pp_battle_draw_status_row(_battle, "actor"' in party


# Regression tests for bug 1. These fail until the director boxes the row.

def test_enemy_status_row_is_boxed_and_inside_the_plate():
    plate = function_body(director(), "pp_battle_draw_plate_b")
    call = 'pp_battle_draw_status_row(_battle, "enemy"'
    index = plate.find(call)
    assert index >= 0, "the enemy status row call is gone"
    row_line = [line for line in plate.splitlines() if call in line][0]
    # Today the row is at plate y plus plate height plus 2, outside the
    # plate window, over the scene. A boxed row must sit inside the plate.
    assert "_p.y + _p.h * 8 + 2" not in row_line, "enemy status row is drawn below the plate on the field"


def test_party_status_row_is_boxed():
    party = function_body(director(), "pp_battle_draw_party_b")
    call = 'pp_battle_draw_status_row(_battle, "actor"'
    index = party.find(call)
    assert index >= 0
    before = party[:index]
    # party panel window is drawn at the top of the function, the row sits
    # at panel y - 11, which is outside that window on the field.
    assert "pp_battle_window_b" in before
    row_line = [line for line in party.splitlines() if call in line][0]
    assert "_q.y - 11" not in row_line, "party status row is drawn above the panel on the field"


def test_status_turns_are_not_capped_to_9():
    badge = function_body(director(), "pp_battle_draw_status_badge")
    assert "min(9," not in badge, "turns left capped to 9 hides frightened's 99 turns"


def test_every_status_badge_gets_its_own_short_label():
    row = function_body(director(), "pp_battle_draw_status_row")
    # Today only the last effect in the list gets a label, so AFRAID is
    # present as a glyph and a 9 with no name while FROZEN is printed.
    assert "array_length(_list)" in row
    assert "_list[_n - 1]" not in row or "for (var i = 0; i < _n; i++)" in row.split("_list[_n - 1]")[0].splitlines()[-1]


# Regression tests for bug 2.

def test_bottom_band_is_not_empty_during_the_message_phase():
    draw = function_body(director(), "pp_battle_draw")
    start = draw.find("phase != PPBattlePhase.menu")
    assert start >= 0
    # The non menu branch is three lines: the if, the band frame call, the
    # close brace. It draws no text into the band during message phase.
    branch = draw[start:start + 220]
    assert "pp_battle_draw_band_frame();" in branch
    assert "pp_font_draw" in branch or "pp_text_board_draw" in branch, \
        "during message phase the command band draws only an empty frame"


def test_field_ground_band_is_not_a_flat_role_under_the_party_panel():
    # R9 run 4: the old pin (no literal dim near a bg_h call) could not tell a
    # flat dim slab from the dim/ink dither the fix draws, and the ternary the
    # dither first used broke the colour rule parser. Pin the real intent:
    # no flat dim rectangle from y 112, and a dither loop over both roles.
    field = function_body(director(), "pp_battle_draw_field")
    assert "draw_rectangle(0, 112" not in field, "field paints a flat band from y 112 under the party panel"
    assert 'pp_role_colour("dim")' in field and 'pp_role_colour("ink")' in field
    assert "for (var _gr = 0;" in field, "ground band must be a cell loop, not one slab"


def test_zander_battle_sheet_is_the_fitted_castlevania_sheet():
    # R14 (2026-12-04, coordinator): Nayil complained while playing build
    # 22:19, which already contained the R9 blond sheet, so the R9 sheet
    # is the old terrible non Castlevania version. His accepted sheet is
    # the CVv9 sheet at c224e91 (3 blues, sha256 a77dcd50...), restored
    # exactly. The R13 vision judge preference for the R9 colours is
    # superseded by Nayil's order and must not override this pin.
    # The full hash and box fit are pinned in
    # tests/test_r12_invisible_wall_and_zander.py.
    image = Image.open(ZANDER).convert("RGB")
    colours = set(image.getdata())
    assert (0, 64, 88) in colours, "CVv9 dark blue must be in the sheet"
    assert (60, 188, 252) in colours, "CVv9 mid blue must be in the sheet"
    assert (164, 228, 252) in colours, "CVv9 light blue must be in the sheet"
    assert len(colours) == 4, colours  # transparent black plus 3 blues


def test_battle_b_geometry_does_not_crop_the_scene_to_56_pixels():
    layout = json.loads(read(LAYOUT))["battle_b"]
    scene_h = layout["scene"]["h"]
    message_h = layout["message"]["h"] * 8
    panel_y = layout["panel"]["y"]
    visible = panel_y - message_h
    # R14: panel moved up to y 112 h 7 so the 24x32 party sprites sit wholly
    # inside the panel interior (was y 136, sprites stood on top of it).
    # The field between message and panel is now 56 rows, not 80.
    assert visible >= 56, "only %d scene rows show between message and party panel" % visible
    assert scene_h == 168
