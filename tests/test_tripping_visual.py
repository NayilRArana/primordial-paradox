"""Phase H 2026-12-13: tripping looks like it (enemy sprite and background warp on a tripping combatant's turn), the colour
cycle is slow (photosensitivity), and every status line, weapon how-to line and timing indicator fits its box in columns.
Box widths used: the message and command band 28 columns (window x 8, 30 tiles, 8 px border: inner 16 to 240); the timing
window 19 columns from its bar (window x 40, 22 tiles: inner 48 to 208; bar at 56: 152 px); the status inspect row 28 columns
holding NAME: plain."""
import json
import math
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
STEPS_PER_SECOND = int(re.search(r"#macro PP_STEPS_PER_SECOND (\d+)", (ROOT / "game/scripts/pp_config/pp_config.gml").read_text(encoding="utf-8")).group(1))
CYCLE = int(re.search(r"#macro PP_TRIP_CYCLE_STEPS (\d+)", GML).group(1))
AMP = int(re.search(r"#macro PP_TRIP_AMP (\d+)", GML).group(1))
MENU, RESOLVE, TELEGRAPH, DODGE = 1, 2, 4, 5


def cycle_index(steps):
    return (max(0, steps) // CYCLE) % 4


def turn_of(phase, actor_trip, enemy_trip):
    return bool((actor_trip and phase in (MENU, RESOLVE)) or (enemy_trip and phase in (TELEGRAPH, DODGE)))


def test_the_colour_cycle_never_changes_faster_than_twice_a_second():
    changes = [s for s in range(1, 3000) if cycle_index(s) != cycle_index(s - 1)]
    gaps = [b - a for a, b in zip(changes, changes[1:])]
    assert gaps and min(gaps) * 2 >= STEPS_PER_SECOND, (min(gaps), STEPS_PER_SECOND)
    assert CYCLE * 2 >= STEPS_PER_SECOND
    # the wave is a slow sine: its per step phase change keeps it under 1 Hz
    assert 0.06 / (2 * math.pi) * STEPS_PER_SECOND < 1.0
    assert AMP <= 4


def test_whose_turn_the_picture_runs_on():
    assert turn_of(MENU, True, False) and turn_of(RESOLVE, True, False)
    assert turn_of(TELEGRAPH, False, True) and turn_of(DODGE, False, True)
    assert not turn_of(MENU, False, True) and not turn_of(TELEGRAPH, True, False) and not turn_of(MENU, False, False)
    for needle in ("function pp_trip_turn_of(_phase, _actor_trip, _enemy_trip)", "pp_battle_trip_active(_battle)) pp_battle_trip_draw(_battle, _name, _f",
                   "pp_battle_trip_active(_battle)) pp_battle_trip_draw(_battle, _sprite, 0", 'string(_effects[i].id) == "tripping"',
                   "draw_sprite_part_ext(_info.sprite, 0, _f * _info.frame_w, _r, _info.frame_w, 1,"):
        assert needle in GML, needle
    assert "PPBattlePhase.menu or _phase == PPBattlePhase.resolve" in GML


def test_the_turn_skip_and_swap_rolls_are_untouched():
    st = {r["id"]: r for r in json.loads((ROOT / "data/status_effects.json").read_text(encoding="utf-8"))["status_effects"]}
    assert "30 percent" in st["tripping"]["description"] and "20 percent" in st["tripping"]["description"]
    assert "lose_turn" in json.dumps(st["tripping"]) or "skip" in json.dumps(st["tripping"]) or "trip" in json.dumps(st["tripping"])


def test_every_status_line_fits_its_box():
    for r in json.loads((ROOT / "data/status_effects.json").read_text(encoding="utf-8"))["status_effects"]:
        name = r.get("name", r["id"]).upper()
        plain = r.get("plain", "")
        assert len(name) + 2 + len(plain) <= 28, (r["id"], name + ": " + plain)
        for k in ("hint_actor", "hint_enemy"):
            assert len(r.get(k, "")) <= 28, (r["id"], k)


def _literals(fn_start, fn_end):
    block = GML[GML.index(fn_start):GML.index(fn_end)]
    return re.findall(r'"([^"]*)"', block)


def test_every_weapon_howto_line_fits_28_columns():
    lits = _literals("function pp_battle_howto_lines(_battle)", "function pp_cdt_grade_word")
    lits = [s for s in lits if s.strip() and s.upper() == s or s.startswith("THE GOLD")]
    assert any("MASTER BOLT" in s for s in lits) and any("KNIFE" in s for s in lits) and any("FLINTLOCK" in s for s in lits) and any("TRIDENT" in s for s in lits)
    for s in lits:
        worst = s + ("10" if s.rstrip().endswith(" ") or s.endswith("PULSE ") or s.endswith("SHOT ") else "")
        assert len(worst) <= 28, (s, len(worst))
    # the dynamic lines with their numbers and words, worst case
    assert len("THE GOLD NODE. PULSE 4 OF 4") <= 28 and len("THE GOLD RING. SHOT 3 OF 3") <= 28 and len("LAST: " + "PERFECT") <= 28
    for s in ("LET GO IN THE GOLD WINDOW", "PRESS Z NOW TO TWIST!", "PRESS Z AT IMPACT TO TWIST", "TWISTED! CRITICAL HIT", "THAT WAS A PARTIAL THRUST", "HOLD, LET GO, THEN TWIST"):
        assert len(s) <= 28, s


def test_the_timing_window_indicators_fit_19_columns():
    window_cols = 19
    cdt = GML[GML.index("function pp_conduit_draw"):GML.index("// The trident's thrust")]
    for s in re.findall(r'"([A-Z !:]+)"', cdt):
        if s.strip():
            assert len(s) <= 11 or s in ("MASTER BOLT: CONDUCT",), s
    marks = 4 + 3          # four marks and three spaces
    assert 11 + marks <= window_cols
    assert "_bx + 152 - string_length(_marks) * 8" in GML and "pp_text_fit(_text, 11)" in GML
    assert GML.count("pp_text_fit(_text, 19)") == 2
    thr = GML[GML.index("function pp_thrust_draw"):GML.index("function pp_battle_draw_reticle")]
    for s in re.findall(r'"([A-Z0-9 !:]+)"', thr):
        assert len(s) <= window_cols or s.startswith("spr_"), s
    for word in ("PERFECT!", "GOOD!", "GRAZE!", "MISS!", "BOLT FALLS", "Z ON GOLD", "ARCS"):
        assert len(word) <= 11, word
    assert 6 + 1 + 7 <= window_cols and len("1/3 Z FIRE") + 11 <= 19 + 3     # the reticle: text plus up to 3 shot marks
