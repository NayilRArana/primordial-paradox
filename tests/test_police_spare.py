"""Phase M 2026-12-13 item 5: a police officer is not sparable on low health, only when trust (the full meter) opens the gate."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
ENC = {e["id"]: e for e in json.loads((ROOT / "data/encounters/all.json").read_text(encoding="utf-8"))["encounters"]}
EN = {e["id"]: e for e in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}


def spare_allowed(enemy, enc, hp, trust):
    """Python mirror of pp_battle_spare_allowed."""
    if hp <= 0:
        return False
    if trust >= enemy["trust_to_spare"]:
        return True
    if enc.get("police"):
        return False
    return hp <= enemy["max_hp"] * enemy["spare_hp_percent"] / 100


def test_gml_has_the_police_clause_before_the_hp_rule():
    body = GML.split("function pp_battle_spare_allowed")[1].split("\n}")[0]
    assert body.index("encounter.police") < body.index("spare_hp_percent")


def test_police_need_trust_but_everyone_else_keeps_the_low_health_rule():
    police = [i for i, e in ENC.items() if e.get("police")]
    assert "police_constable" in police and "police_army_tank" in police
    for i in police:
        e = EN[i]
        assert not spare_allowed(e, ENC[i], 1, 0), i                      # almost dead, no trust: refused
        assert not spare_allowed(e, ENC[i], e["max_hp"], 0)
        assert spare_allowed(e, ENC[i], e["max_hp"], e["trust_to_spare"]), i   # full meter: allowed
    rat = [i for i, e in ENC.items() if not e.get("police") and "spare_hp_percent" in EN.get(i, {})][0]
    assert spare_allowed(EN[rat], ENC[rat], EN[rat]["max_hp"] * EN[rat]["spare_hp_percent"] / 100, 0)                          # others unchanged
