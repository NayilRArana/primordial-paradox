"""TRAILER 2026-12-15: the frame recorder door (PP_CAPTURE_DIR) is off by default and its save call is guarded.

The game writes its own frames with screen_save so a covered window still records what the game drew. A real launch
never sets the variable, so the door must read the environment once, cache the answer, and leave before any file call.
No dashes in this file.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "game" / "scripts" / "pp_app" / "pp_app.gml").read_text(encoding="utf-8-sig")


def _function(src, name):
    start = src.index("function " + name + "(")
    brace = src.index("{", start)
    depth, i = 1, brace + 1
    while depth:
        depth += (src[i] == "{") - (src[i] == "}")
        i += 1
    return src[start:i]


def test_the_macros_split_the_names_like_every_other_door():
    for name in ("CAPTURE_DIR", "CAPTURE_EVERY", "CAPTURE_MAX"):
        assert '#macro PP_%s "PP_" + "%s"' % (name, name) in APP


def test_the_door_reads_the_environment_once_and_defaults_off():
    body = _function(APP, "pp_capture_frame")
    first = body.index('if (!variable_global_exists("pp_cap"))')
    cached = body.index("var _c = global.pp_cap;")
    for call in ("environment_get_variable(PP_CAPTURE_DIR)", "environment_get_variable(PP_CAPTURE_EVERY)",
                 "environment_get_variable(PP_CAPTURE_MAX)"):
        assert body.count(call) == 1
        assert first < body.index(call) < cached, call
    assert 'on: (_dir != "")' in body, "an unset variable must mean off"


def test_every_file_call_sits_behind_the_closed_door():
    body = _function(APP, "pp_capture_frame")
    gate = body.index("if (!_c.on) return;")
    save = body.index("screen_save(")
    assert body.count("screen_save(") == 1 and gate < save
    # the only other file call is the folder, and it is inside the on branch of the one time setup
    create = body.index("directory_create(")
    assert body.index("if (global.pp_cap.on) {") < create < gate


def test_an_absolute_folder_switches_the_door_off():
    body = _function(APP, "pp_capture_frame")
    assert 'string_pos(":", _dir) > 0' in body and "global.pp_cap.on = false;" in body


def test_the_draw_calls_the_recorder_once_after_everything_is_drawn():
    draw = _function(APP, "pp_app_draw")
    assert draw.count("pp_capture_frame();") == 1
    assert draw.index("pp_capture_frame();") > draw.index("pp_fight_tour_shot();") > draw.index("draw_rectangle(")


def test_no_other_script_reads_the_capture_variables():
    for p in (ROOT / "game").rglob("*.gml"):
        if p.name == "pp_app.gml":
            continue
        assert not re.search(r"PP_CAPTURE_(DIR|EVERY|MAX)", p.read_text(encoding="utf-8-sig")), p
