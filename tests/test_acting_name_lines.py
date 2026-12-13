"""Phase H 2026-12-13 (Nayil: "Zander levels Percy's flintlock" when Percy fired it). Weapon lines name whoever acts,
through the {who} token, never a hardcoded member. Python mirror of pp_battle_line_fill and the per member override."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
ITEMS = {r["id"]: r for r in json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))["items"] if isinstance(r, dict)}


def attack(row, member, name):
    line = row["attack_line"]
    by = row.get("attack_line_by_member", {})
    if member in by:
        line = by[member]
    return line.replace("{who}", name.upper()).replace("{name}", row["name"])


def test_flintlock_names_whoever_fires_without_repeating():
    row = ITEMS["percys_flintlock"]
    assert attack(row, "percy", "Percy") == "* PERCY levels the flintlock."
    z = attack(row, "zander", "Zander")
    assert z.startswith("* ZANDER levels the flintlock.") and "Percy" not in z
    assert "PERCY" not in attack(row, "zander", "Zander").upper().replace("ZANDER", "")
    assert set(row["wielders"]) == {"zander", "percy"}


def test_no_weapon_line_hardcodes_a_member():
    for r in ITEMS.values():
        if r.get("kind") != "weapon":
            continue
        for k in ("attack_line", "damage_line", "crit_line"):
            assert not re.search(r"\b(ZANDER|PERCY|HADRIAN|KONRAD)\b", r.get(k, ""), re.I), (r["id"], k)
        assert "{who}" in r["attack_line"] or r["id"] == "dads_good_knife", r["id"]
    assert ITEMS["trident"]["attack_line"] == "* {who} raises the {name}."


def test_gml_fills_who_from_the_acting_member():
    for needle in ('string_replace_all(_out, "{who}", _who);', "string_upper(string(_battle.actor.name))",
                   "attack_line_by_member", "string(_battle.actor.id)"):
        assert needle in GML, needle
    assert not re.search(r'"\* (ZANDER|PERCY) ', GML)
