"""PLAYTEST BATCH 2026-12-13 Phase B: every status says what it does, every one has a real effect, tripping loses turns,
every member shows a status mark, the item menu reads plainly."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
ST = json.loads((ROOT / "data/status_effects.json").read_text(encoding="utf-8"))["status_effects"]
IT = json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))["items"]
REAL = ("tick_effect", "arena_move_multiplier_percent", "command_swap_chance_percent", "enemy_attack_multiplier_percent",
        "skip_attack", "actions_per_turn", "lose_turn_chance_percent")

def test_every_status_has_plain_text_and_a_real_effect():
    for r in ST:
        assert r.get("plain") and len(r["plain"]) <= 56, r["id"]
        real = r.get("tick_effect", "none") != "none" or any(k in r for k in REAL[1:])
        assert real, r["id"] + " does nothing"

def test_data_copy_identical():
    for n in ("status_effects.json", "items.json"):
        assert (ROOT / "data" / n).read_bytes() == (ROOT / "game/datafiles" / n).read_bytes()

def test_tripping_loses_turns_in_code_and_data():
    t = [r for r in ST if r["id"] == "tripping"][0]
    assert t["lose_turn_chance_percent"] == 30
    assert '"lose_turn_chance_percent"' in GML and "The turn is lost." in GML

def test_hint_said_on_every_application():
    assert "_applied > 0" in GML and "_applied2 > 0" in GML and "_also_applied > 0" in GML
    assert 'variable_struct_exists(_def, "plain")' in GML

def test_jittery_gives_second_action():
    assert 'pp_battle_effect_max(_battle, "actor", "actions_per_turn") >= 2' in GML

def test_member_marker_and_inspect():
    assert "pp_battle_draw_member_status(_battle, i, _px" in GML
    assert "pp_battle_status_inspect_line" in GML

def test_item_menu_plain():
    assert "pp_battle_draw_item_list" in GML and "LEFT " not in GML.split("function pp_battle_draw_item_list")[1][:3000]
    for r in IT:
        if r.get("kind") == "will_heal":
            assert r.get("will_heal", 0) > 0, r["id"]
        if r.get("kind") == "inflict":
            assert r["inflicts"] in {s["id"] for s in ST}, r["id"]
        if r.get("also_inflicts"):
            assert r["also_inflicts"] in {s["id"] for s in ST}, r["id"]
