"""CORRUPT 2026-11-30: kill-tier corruption scaling, Zander's own lightning power, the knife as default weapon.

The gods' magic leaks into the one who kills (the Chara / Kris idea): weapon and power damage rise with pp_kill_tier,
tier 0 (every spare route) is always the base value, enemies never scale. The table lives in data/project.json.
"""
from __future__ import annotations

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return json.load(fh)


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


PROJECT = load("data", "project.json")
POWERS = {p["id"]: p for p in load("data", "powers.json")["powers"]}
ITEMS = {i["id"]: i for i in load("data", "items.json")["items"]}
DIALOGUE = {r["id"]: r for r in load("data", "dialogue", "all.json")["dialogue"]}
FLAGS = load("data", "flags.json")["flags"]
DIRECTOR = read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
LEDGER = read("game", "scripts", "pp_ledger", "pp_ledger.gml")
CORR = PROJECT["corruption"]


def corrupt(base, mult, cap):
    """Python mirror of pp_corrupt_damage."""
    if mult <= 1.0:
        return base
    return max(base, min(round(base * mult), cap))


def test_tables_have_four_tiers_and_ascend():
    for key in ("weapon_mult", "power_mult"):
        t = CORR[key]
        assert len(t) == 4 and t[0] == 1.0, "tier 0 is the base, always"
        assert all(a < b for a, b in zip(t, t[1:])), key + " must ascend"
    assert max(CORR["weapon_mult"]) <= 2.0 and max(CORR["power_mult"]) <= 2.0
    assert len(PROJECT["kill_tiers"]) == 3, "tiers 1 to 3 come from kill_tiers"


def test_helper_values_and_clamps():
    w, p = CORR["weapon_mult"], CORR["power_mult"]
    assert corrupt(12, w[0], CORR["weapon_cap"]) == 12, "spare route never gets the bonus"
    assert corrupt(8, p[0], CORR["power_cap"]) == 8
    assert [corrupt(12, m, CORR["weapon_cap"]) for m in w] == [12, 14, 16, 18]
    assert [corrupt(8, m, CORR["power_cap"]) for m in p] == [8, 10, 11, 14]
    assert corrupt(20, p[3], CORR["power_cap"]) == CORR["power_cap"], "Sky Splitter hits the cap, not 34"
    assert corrupt(30, 1.5, 18) == 30, "the cap never weakens a hit"
    assert CORR["weapon_cap"] < 40 and CORR["power_cap"] < 40, "no single blow takes Percy's 40 hp"


def test_gml_applies_scaling_to_every_player_damage_path():
    assert "function pp_corrupt_damage" in LEDGER and "function pp_corruption_weapon_mult" in LEDGER
    assert "return max(1.0, pp_corruption_value" in LEDGER, "multipliers never fall below 1.0"
    assert "if (pp_kill_tier() <= 0) return 1.0;" in LEDGER
    assert 'return pp_corrupt_damage(max(1, round(_raw * _battle.actor.power_multiplier)), "weapon")' in DIRECTOR
    assert DIRECTOR.count('pp_corrupt_damage(') >= 4, "bar, reticle crit, reticle shot and power"
    assert 'pp_corrupt_damage(_power.power, variable_struct_exists(_power, "cap_kind")' in DIRECTOR
    body = DIRECTOR[DIRECTOR.index("function pp_battle_hurt_enemy"):DIRECTOR.index("function pp_battle_say")]
    assert "pp_corrupt" not in body, "scaling happens before the hit, once"


def test_zander_has_his_own_lightning_and_tide_step_is_percys():
    jab = POWERS["static_jab"]
    assert jab["wielder"] == "zander" and jab["element"] == "storm" and jab["cost"] == 1
    assert 8 <= jab["power"] <= 9 and jab["power"] < POWERS["sky_splitter"]["power"]
    assert POWERS["tide_step"]["wielder"] == "percy"
    party = load("data", "characters", "party.json")
    hero = [c for c in party["characters"] if c["id"] == "hero"][0]
    assert hero["starting_powers"] == ["static_jab"]
    assert "tide_step" not in json.dumps(hero)


def test_power_selection_is_strongest_unlocked_and_never_a_foreign_power():
    body = DIRECTOR[DIRECTOR.index("function pp_battle_member_power"):DIRECTOR.index("function pp_battle_apply_fear") - 400]
    assert "_row.power > _best.power" in body and "pp_power_unlocked(_row)" in body
    assert 'variable_struct_exists(_p, "wielder")' in body, "the fallback skips another member's power"
    assert "powers[0]" not in body
    # mirror: before the unlock Zander gets Static Jab, after it Sky Splitter
    def pick(unlocked):
        rows = [p for p in POWERS.values() if p.get("wielder") == "zander" and "cap_kind" not in p and ("unlock_flag" not in p or unlocked)]
        return max(rows, key=lambda r: r["power"])["id"]
    assert pick(False) == "static_jab" and pick(True) == "sky_splitter"


def test_knife_is_zanders_default_and_master_bolt_follows_cruelty():
    knife, bolt = ITEMS["dads_good_knife"], ITEMS["master_bolt"]
    assert knife["wielder"] == "zander" and "own_flag" not in knife and "own_kill_tier" not in knife
    order = [i["id"] for i in load("data", "items.json")["items"] if i.get("kind") == "weapon" and i.get("wielder") == "zander"]
    assert order[0] == "dads_good_knife", "the first wielder row is the default"
    # R2: the Master Bolt is owned by its grant flag, read through the generic own_flag path.
    assert "own_flag" in DIRECTOR[DIRECTOR.index("function pp_equip_owned"):DIRECTOR.index("function pp_equip_list")]
    assert bolt["own_flag"] == "own_master_bolt" and "own_master_bolt" in FLAGS


def test_flavor_lines_fit_and_have_no_dashes():
    knife = ITEMS["dads_good_knife"]
    for key in ("attack_line_by_tier", "damage_line_by_tier"):
        assert len(knife[key]) == 3
    assert len(knife["description_by_tier"]) == 4
    texts = knife["attack_line_by_tier"] + knife["damage_line_by_tier"] + knife["description_by_tier"]
    for n in (1, 2, 3):
        row = DIALOGUE["corrupt_rise_%d" % n]
        assert len(row["lines"]) <= 3 and "corrupt_seen_%d" % n in FLAGS
        texts += row["lines"]
        for line in row["lines"]:
            assert len(line) <= 28, line
    for t in texts:
        assert "\u2014" not in t and "\u2013" not in t and " - " not in t, t
    assert "The knife is warm in your hand. It likes this." in knife["attack_line_by_tier"][1]
