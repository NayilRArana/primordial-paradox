"""Phase H 2026-12-13: the trident thrust is a real animation (Nayil: it plays like a screenshot). The cause was the draw
using the weapon sheet's upright icon for the whole command. Pins: the nine frame sheet is real and distinct per frame,
three colours only, the frame choice covers every state, the enemy is knocked back, and the sheet is what the generator
writes."""
import importlib.util
import json
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
SHEET = ROOT / "game/sprites_src/weapons/spr_pp_trident_thrust.png"


def frames():
    im = Image.open(SHEET).convert("RGBA")
    assert im.size == (288, 32)
    return [im.crop((i * 32, 0, i * 32 + 32, 32)) for i in range(9)]


def test_nine_distinct_frames_in_three_colours():
    fr = frames()
    assert len({f.tobytes() for f in fr}) == 9
    cols = set()
    for f in fr:
        assert any(p[3] for p in f.getdata()), "empty frame"
        cols |= {p[:3] for p in f.getdata() if p[3]}
    assert cols == {(0, 0, 0), (0, 88, 248), (248, 184, 0)}
    side = json.loads(SHEET.with_suffix(".json").read_text(encoding="utf-8"))
    assert side["frames"] == 9 and side["frame_w"] == 32 and side["colour_count"] == 3


def test_sheet_is_what_the_generator_writes():
    spec = importlib.util.spec_from_file_location("mtt", ROOT / "tools/make_trident_thrust.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.build().tobytes() == Image.open(SHEET).convert("RGBA").tobytes()


def test_the_sheet_is_in_the_build_index():
    man = json.loads((ROOT / "game/datafiles/art/title_manifest.json").read_text(encoding="utf-8"))
    text = json.dumps(man)
    assert "spr_pp_trident_thrust" in text


def pp_thr_frame(st, charge, twisted, hold):
    if st == "draw":
        return 1 if charge < 34 else (2 if charge < 67 else 3)
    if st == "stab":
        return 4
    if st == "hold":
        return 6 + ((hold // 2) % 3) if twisted else 5
    return 0


def test_every_state_has_its_own_frame_and_the_gml_matches():
    assert pp_thr_frame("wait", 0, False, 0) == 0
    assert [pp_thr_frame("draw", c, False, 0) for c in (0, 40, 90)] == [1, 2, 3]
    assert pp_thr_frame("stab", 100, False, 0) == 4
    assert pp_thr_frame("hold", 100, False, 10) == 5
    assert {pp_thr_frame("hold", 100, True, h) for h in range(16)} == {6, 7, 8}
    for needle in ("function pp_thr_frame(_t)", "return (_t.charge < 34) ? 1 : ((_t.charge < 67) ? 2 : 3);",
                   "if (_t.st == \"stab\") return 4;", "return _t.twisted ? 6 + ((_t.hold div 2) mod 3) : 5;",
                   "_frame = pp_thr_frame(_t);", 'var _spr = "spr_pp_trident_thrust";',
                   "function pp_thr_enemy_dx(_t)", "_shake += pp_thr_enemy_dx(_battle.thr);"):
        assert needle in GML, needle
    assert "_frame = _t.twisted ? 1 + ((_t.hold div 2) mod 3) : 1;" not in GML


def test_enemy_knockback_eases_off():
    def dx(age, grade, twisted):
        push = (9 if twisted else 6) if grade == "full" else 2
        return max(0, push - (age // 2) * 2) + ((2 if (age // 2) % 2 == 0 else -2) if age < 10 else 0)
    assert dx(0, "full", True) > dx(0, "full", False) > dx(0, "weak", False)
    assert dx(15, "full", True) == 0 and "(_age div 2) * 2" in GML
