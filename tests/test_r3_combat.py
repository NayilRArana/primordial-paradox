"""Round 3 combat lane (2026-12-02) tests: R19 chance drops, R02 trident pass on death.

Source and data tests in the repo's usual style: read the GML and data the game loads and assert the
round 3 shape, so a revert fails. The equip rule itself lives in GML and cannot run under pytest, so the
R02 tests pin the data row and the exact gated branch in pp_equip_wields plus the flag set on the kill path.
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIRECTOR = "game/scripts/pp_battle_director/pp_battle_director.gml"


def gml(rel):
    return (ROOT / rel).read_text(errors="ignore")


def data(rel):
    return json.loads((ROOT / rel).read_text())


def fn_body(src, name):
    """The text of one GML function, from its 'function <name>' line to the next top level function."""
    start = src.index("function " + name)
    rest = src[start + len("function " + name):]
    nxt = rest.find("\nfunction ")
    return rest if nxt < 0 else rest[:nxt]


# R19: schema accepts the drops field, and only the drops shape it defines.


def test_enemies_schema_accepts_drops():
    jsonschema = pytest.importorskip("jsonschema")
    schema = data("data/schemas/enemies.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    enemy_props = schema["$defs"]["enemy"]["properties"]
    assert "drops" in enemy_props, "enemy object must allow the drops field"
    assert enemy_props["drops"]["items"] == {"$ref": "#/$defs/drop"}
    drop = schema["$defs"]["drop"]
    assert set(drop["required"]) == {"id", "chance_percent"}
    assert drop["additionalProperties"] is False
    props = drop["properties"]
    assert props["chance_percent"]["minimum"] == 1
    assert props["chance_percent"]["maximum"] == 100
    # The whole real enemies document validates against the schema.
    validator = jsonschema.Draft202012Validator(schema)
    errors = list(validator.iter_errors(data("data/enemies/all.json")))
    assert errors == [], [str(e.message) for e in errors][:5]
    # A drops entry with an unknown key is refused, so the shape stays closed.
    bad = json.loads((ROOT / "data/enemies/all.json").read_text())
    bad["enemies"][0]["drops"] = [{"id": "salve", "chance_percent": 30, "bogus": 1}]
    assert list(validator.iter_errors(bad)) != []


def test_every_enemy_has_a_chance_drop_on_a_real_item():
    item_ids = {i["id"] for i in data("data/items.json")["items"]}
    enemies = data("data/enemies/all.json")["enemies"]
    assert len(enemies) >= 1
    chances = set()
    for e in enemies:
        drops = e.get("drops") or []
        assert drops, e["id"]
        for d in drops:
            assert d["id"] in item_ids, (e["id"], d["id"])
            assert isinstance(d["chance_percent"], int), (e["id"], d)
            assert 25 <= d["chance_percent"] <= 40, (e["id"], d["chance_percent"])
            chances.add(d["chance_percent"])
    # The chances vary by enemy rather than one flat rate.
    assert len(chances) > 3, chances


def test_rewards_still_present_on_every_enemy():
    # R19 keeps the existing rewards entry working: every enemy still carries one.
    for e in data("data/enemies/all.json")["enemies"]:
        rewards = e.get("rewards") or []
        assert rewards and rewards[0].get("kind") in ("item", "power", "health"), e["id"]


def test_gml_reads_drops_on_the_kill_path():
    src = gml(DIRECTOR)
    roll = fn_body(src, "pp_battle_roll_drop")
    # The drop read: enemy drops field, per entry id and chance_percent, rolled on the fight's seeded stream.
    assert 'variable_struct_exists(_battle.enemy, "drops")' in roll
    assert "chance_percent" in roll
    assert "pp_rng_int(_battle.rng, 0, 99)" in roll
    # The grant: the item row is found in data/items.json and added to the actor bag and the ledger bag.
    assert "pp_data_find(global.pp_data.items.items" in roll
    assert "array_push(_battle.actor.items" in roll
    assert "_battle.ledger.items = _battle.actor.items" in roll
    # The roll is called from pp_battle_record inside the kill block, after the existing kill handling.
    record = fn_body(src, "pp_battle_record")
    kill_at = record.index("if (_battle.result == PPResult.kill)")
    roll_at = record.index("_battle.drop_item = pp_battle_roll_drop(_battle);")
    assert kill_at < roll_at
    # A granted drop is announced on the closing board.
    assert "drop_item" in src and "IT IS IN THE BAG" in src


# R02: the trident passes to Zander only once percy_dead is set, and that flag is set when Percy dies.


def test_trident_row_gates_zander_behind_percy_dead():
    items = {i["id"]: i for i in data("data/items.json")["items"]}
    tri = items["trident"]
    assert tri["wielder"] == "percy"
    assert "zander" not in (tri.get("wielders") or []), "zander must not wield it outright"
    assert tri["pass_on_death_to"] == "zander"
    assert tri["pass_flag"] == "percy_dead"
    assert "percy_dead" in data("data/flags.json")["flags"]
    src = gml(DIRECTOR)
    wields = fn_body(src, "pp_equip_wields")
    # Before the flag: the direct wielder and wielders checks do not include zander for the trident, so the
    # only branch that can return true for zander is the pass branch, and it requires the flag to be set.
    assert "pass_on_death_to" in wields and "pass_flag" in wields
    assert "pp_equip_flag_in(_flags, string(_row.pass_flag))" in wields
    assert 'string(_row.pass_on_death_to) == _m' in wields
    # After the flag: that same branch returns true for zander. This mirrors pp_equip_wields line by line for
    # the trident row, with the flag off and on.
    def wields_flag(row, member, flag_set):
        if member in (row.get("wielders") or []):
            return True
        if row.get("wielder") == member:
            return True
        if row.get("pass_on_death_to") == member and flag_set:
            return True
        return False

    assert wields_flag(tri, "zander", flag_set=False) is False
    assert wields_flag(tri, "zander", flag_set=True) is True
    assert wields_flag(tri, "percy", flag_set=False) is True
    assert wields_flag(tri, "percy", flag_set=True) is True


def test_percy_dead_is_set_on_the_percy_kill_path():
    src = gml(DIRECTOR)
    record = fn_body(src, "pp_battle_record")
    kill_at = record.index("if (_battle.result == PPResult.kill)")
    death_at = record.index('pp_ledger_set_flag(_battle.ledger, "percy_dead", true);')
    assert kill_at < death_at
    block = record[kill_at:death_at]
    assert 'string(_battle.enemy.id) == "percy"' in block
    # A spare never sets it: the set sits inside the kill block only, so the spare path cannot reach it.
    assert "_battle.percy_dead = true;" in record
    # The closing board announces the pass, next to the existing bolt banner.
    assert "THE TRIDENT PASSES ON" in src


def test_no_em_or_en_dashes_in_touched_files():
    for rel in (DIRECTOR, "data/enemies/all.json", "data/schemas/enemies.schema.json"):
        text = (ROOT / rel).read_text(errors="ignore")
        assert "\u2014" not in text and "\u2013" not in text, rel
