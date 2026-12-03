"""Round 3 ped lane tests (2026-12-02). Mirrors the GML in pp_overworld.gml line for line, so a
revert of the clamp or the fallback fails. Covers Bug 1 (explicit look clamped to 8 to 29) and Bug 2
(pp_overworld_ped_encounter returns "" out of range, pp_pedestrian_pick fallback at all three call
sites). No em or en dashes.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OWNED = "game/scripts/pp_overworld/pp_overworld.gml"


def gml(rel=OWNED):
    return (ROOT / rel).read_text(errors="ignore")


# Mirrors pp_overworld_ped_look (GML):
#   if (variable_struct_exists(_tr, "look") && _tr.look >= 8 && _tr.look <= 29) return _tr.look;
#   h = 0; for each char c of id: h = (h * 31 + ord(c)) mod 1000003
#   return 8 + (h + x * 7 + y * 13) mod 22
def ped_look(tr):
    look = tr.get("look")
    if look is not None and 8 <= look <= 29:
        return look
    h = 0
    for ch in tr["id"]:
        h = (h * 31 + ord(ch)) % 1000003
    return 8 + (h + tr["x"] * 7 + tr["y"] * 13) % 22


IDS = ["walk_soton_student", "walk_solent_student", "walk_chip_shop", "walk_landlord", "walk_foreman",
       "walk_ladder", "walk_saints_fan", "walk_pompey_fan", "walk_cruise_tourist", "walk_greggs", "walk_warden",
       "walk_gull_thief", "walk_spoons", "walk_hen_do", "walk_ferry", "walk_wi_lady", "walk_mudlark",
       "walk_busker", "walk_dog_walker", "walk_sotonian", "walk_cyclist", "walk_crane_op"]


# Mirrors pp_overworld_ped_encounter_for_look (GML): k = look - 8; "" when k < 0 or k >= len(IDS).
def ped_encounter_for_look(look):
    k = look - 8
    if k < 0 or k >= len(IDS):
        return ""
    return IDS[k]


# Mirrors pp_overworld_ped_encounter (GML): return pp_overworld_ped_encounter_for_look(pp_overworld_ped_look(_tr));
def ped_encounter(tr):
    return ped_encounter_for_look(ped_look(tr))


def test_explicit_look_in_range_returns_unchanged():
    src = gml()
    assert 'if (variable_struct_exists(_tr, "look") && _tr.look >= 8 && _tr.look <= 29) return _tr.look;' in src
    for look in range(8, 16):
        tr = {"id": "walk_soton_student", "x": 10, "y": 9, "look": look}
        assert ped_look(tr) == look, look


def test_explicit_look_out_of_range_falls_through_to_hash():
    src = gml()
    # the old unclamped line is gone
    assert 'if (variable_struct_exists(_tr, "look")) return _tr.look;' not in src
    for look in (0, 7, 30, 99, -1, -50):
        tr = {"id": "walk_soton_student", "x": 10, "y": 9, "look": look}
        got = ped_look(tr)
        assert 8 <= got <= 29, (look, got)
        assert got != look
        # same as the hash branch with no look field at all
        assert got == ped_look({"id": "walk_soton_student", "x": 10, "y": 9})


def test_ped_encounter_empty_for_out_of_range_frame():
    src = gml()
    body = src.split("function pp_overworld_ped_encounter(")[1].split("function ")[0]
    assert 'return string(_tr.id);' not in body, "ped_encounter must not fall back to the trigger id"
    assert "pp_overworld_ped_encounter_for_look" in body
    for look in (0, 7, 30, 99, -1):
        assert ped_encounter_for_look(look) == "", look


def test_ped_encounter_authored_for_in_range_frames():
    src = gml()
    assert ped_encounter_for_look(8) == "walk_soton_student"
    assert ped_encounter_for_look(29) == "walk_crane_op"
    for i, enc in enumerate(IDS):
        assert ped_encounter_for_look(8 + i) == enc
    for look in range(8, 30):
        tr = {"id": "walk_soton_student", "x": 10, "y": 9, "look": look}
        assert ped_encounter(tr) == IDS[look - 8], look


def test_all_three_call_sites_have_pedestrian_pick_fallback():
    src = gml()
    fire = src.split("function pp_overworld_fire")[1].split("function ")[0]
    assert 'if (_enc == "") _enc = pp_pedestrian_pick(_world, _trigger);' in fire
    assert 'pp_overworld_ped_encounter(_trigger)' in fire
    # touch fight ask
    assert 'if (_touch_enc == "") _touch_enc = pp_pedestrian_pick(_world, _here);' in src
    assert "pp_overworld_ped_encounter(_here)" in src
    # confirm fight ask
    assert 'if (_confirm_enc == "") _confirm_enc = pp_pedestrian_pick(_world, _target);' in src
    assert "pp_overworld_ped_encounter(_target)" in src
    # no call site starts a fight or ask with the raw ped_encounter result
    assert "pp_overworld_fight_ask(_world, pp_overworld_ped_encounter" not in src
    assert "pp_overworld_start_encounter(_world, pp_overworld_ped_encounter" not in src
