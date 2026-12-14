"""Phase M 2026-12-13 item 6: status effects on party members persist between battles, count down by battle rounds,
are saved and loaded as an OPTIONAL key (an old save loads with none)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
BD = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
SAVE = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
DEFS = {r["id"] for r in json.loads((ROOT / "data/status_effects.json").read_text(encoding="utf-8"))["status_effects"]}


def to_record(effects):
    return [{"id": e["id"], "turns_left": e["turns_left"]} for e in effects if e["turns_left"] > 0]


def from_record(rec, defs=DEFS):
    return [{"id": e["id"], "turns_left": e["turns_left"], "fresh": False} for e in (rec or []) if e["id"] in defs and e["turns_left"] > 0]


def end_round(effects):
    out = []
    for e in effects:
        e = dict(e, turns_left=e["turns_left"] - 1)
        if e["turns_left"] > 0:
            out.append(e)
    return out


def test_effects_survive_a_battle_boundary_and_keep_counting_down():
    a = [{"id": "jittery", "turns_left": 3, "fresh": False}]
    a = end_round(a)                                   # battle one: one round passes, 2 left
    ledger = {"effects": to_record(a)}                  # commit
    b = from_record(ledger["effects"])                  # battle two starts with 2 left
    assert b[0]["turns_left"] == 2
    b = end_round(end_round(b))
    assert b == []                                      # gone after two more rounds, not reset to 3


def test_old_save_has_no_effects_and_loads_clean():
    assert from_record(None) == [] and from_record([]) == []
    assert from_record([{"id": "no_such_status", "turns_left": 2}]) == []


def test_gml_wiring():
    assert "effects: pp_battle_effects_from_ledger(_ledger, _id)" in BD
    assert "_st.effects = pp_battle_effects_to_record(_m.effects);" in BD
    assert "_st.effects = [];" in BD.split("function pp_party_heal_all")[1].split("\n}")[0]       # a save star heals them
    assert "effects: (is_struct(_st)" in SAVE and "variable_struct_exists(_pr, \"effects\")" in SAVE
    need = SAVE.split('var _need = ["id", "hp", "max_hp", "will", "will_max", "weapon"]')[1].split("\n")[0]
    assert "effects" not in need and "effects" not in SAVE.split('var _need = [')[1].split("];")[0]   # not a REQUIRED field
