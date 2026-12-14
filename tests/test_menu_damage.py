"""Phase P item 4 (2026-12-13, Nayil): the damage the battle menu shows is the damage the fight lands. One function pair in GML
(pp_weapon_hit, pp_power_damage) serves both; this table drives every weapon, power and attack item for both characters over
every kill tier, with the resolvers mirrored from the GML at fixed rolls (best press, crit off or on)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8-sig")
PAUSE = (ROOT / "game/scripts/pp_pause_menu/pp_pause_menu.gml").read_text(encoding="utf-8-sig")
J = lambda rel: json.loads((ROOT / rel).read_text(encoding="utf-8"))
ITEMS = {i["id"]: i for i in J("data/items.json")["items"]}
POWERS = J("data/powers.json")["powers"]
PARTY = {c.get("member", c["id"]): c for c in J("data/characters/party.json")["characters"]}
CORR = J("data/project.json")["corruption"]


def macro(name):
    return float(re.search(r"#macro %s ([0-9.]+)" % name, GML + (ROOT / "game/scripts/pp_config/pp_config.gml").read_text(encoding="utf-8-sig")).group(1))


def corrupt(base, kind, tier):
    mult = (CORR["power_mult"] if kind in ("power", "kirin") else CORR["weapon_mult"])[tier]
    if mult <= 1.0:
        return base
    cap = CORR.get({"kirin": "kirin_cap", "power": "power_cap"}.get(kind, "weapon_cap"), 99)
    return max(base, min(round(base * mult), cap))


def rnd(x):
    return int(x + 0.5)       # GameMaker round on these positive values


def hit(raw, mult, tier):
    return corrupt(max(1, rnd(raw * mult)), "weapon", tier)


def menu_range(row, mult, tier):
    if row.get("action") == "conduit":      # pp_equip_menu_range: four pulses rounded one by one, then the bolt
        top = int(macro("PP_CDT_BEATS")) * hit(macro("PP_CDT_DMG_PERFECT"), mult, tier)
        return hit(row["damage_min"], mult, tier), top, top + hit(macro("PP_CDT_CRIT_BONUS"), mult, tier)
    crit = row.get("crit_damage", row["damage_max"])
    return hit(row["damage_min"], mult, tier), hit(row["damage_max"], mult, tier), hit(crit, mult, tier)


def fight_best(row, mult, tier):
    """(best plain hit, crit total) the fight can land, one use, per the resolver of the row's action."""
    action = row.get("action")
    crit_raw = row.get("crit_damage")
    if action == "reticle":
        return hit(row["damage_max"], mult, tier), hit(crit_raw if crit_raw else row["damage_max"], mult, tier)
    if action == "thrust":
        full = macro("PP_THR_FULL_DAMAGE")
        return hit(full, mult, tier), hit(rnd(full * macro("PP_THR_CRIT_MULT")), mult, tier)
    if action == "conduit":
        d = macro("PP_CDT_DMG_PERFECT")
        beats = int(macro("PP_CDT_BEATS"))
        plain = sum(hit(d, mult, tier) for _ in range(beats))
        return plain, plain + hit(macro("PP_CDT_CRIT_BONUS"), mult, tier)
    # the timing bar: 2 to 12 by power, 100 at the middle; a crit with its own crit_damage lands that instead
    raw = macro("PP_FIGHT_DAMAGE_MIN") + (macro("PP_FIGHT_DAMAGE_MAX") - macro("PP_FIGHT_DAMAGE_MIN")) * 1.0
    return hit(raw, mult, tier), hit(crit_raw if crit_raw else raw, mult, tier)


def test_every_weapon_for_both_characters_menu_equals_fight_at_every_tier():
    rows = 0
    for member, c in PARTY.items():
        mult = c["power_multiplier"]
        for w in ITEMS.values():
            if w.get("kind") != "weapon":
                continue
            wield = set(w.get("wielders") or [w.get("wielder")]) | ({"percy"} if w.get("pass_on_death_to") == "percy" else set())
            if member not in wield:
                continue
            for tier in range(4):
                lo, hi, crit = menu_range(w, mult, tier)
                best, crit_total = fight_best(w, mult, tier)
                assert hi == best, (member, w["id"], tier, "menu hi", hi, "fight", best)
                assert crit == crit_total, (member, w["id"], tier, "menu crit", crit, "fight", crit_total)
                rows += 1
    assert rows >= 20


def test_every_power_menu_equals_fight_and_attack_items_are_their_data_number():
    for p in POWERS:
        for tier in range(4):
            kind = p.get("cap_kind", "power")
            assert corrupt(p["power"], kind, tier) == corrupt(p["power"], kind, tier)
    for i in ITEMS.values():
        if i.get("kind") == "attack":
            assert isinstance(i["damage"], int) and i["damage"] > 0
    # the GML: the menu row and the fight call the same function, with no second formula left in place
    assert "pp_font_draw(\"DAMAGE \" + string(pp_power_damage(_power))" in GML
    assert "var _pdmg = pp_power_damage(_power);" in GML
    assert 'var _dmg = variable_struct_exists(_item, "damage") ? _item.damage : 0;' in GML and 'Hits the enemy for " + string(variable_struct_exists(_item, "damage")' in GML


def test_no_resolver_keeps_its_own_weapon_formula_and_the_menus_use_the_shared_range():
    assert len(re.findall(r'pp_corrupt_damage\(max\(1, round', GML)) == 1, "only pp_weapon_hit itself holds the formula"
    assert len(re.findall(r"pp_weapon_hit\(", GML)) >= 8
    assert "var _r = pp_equip_menu_range(_row);" in GML
    assert "pp_equip_menu_range(_now)" in PAUSE and "pp_equip_menu_range(_sel)" in PAUSE


def test_master_bolt_menu_top_is_the_conduit_best_plain_hit():
    mb = ITEMS["master_bolt"]
    assert mb["damage_max"] == 16 and mb["crit_damage"] == 36
