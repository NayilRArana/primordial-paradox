"""TEAM G7 post credits systems: data validation and pure logic mirrors.

Mirrors pp_postcredits.gml (fine cost, Master Bolt counts, step timed effect
apply and expire) and the heat and roster rules in data/project.json plus
pp_police.gml, the same mirror style as tests/test_police.py. No windows.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


POST = load("data/postcredits.json")
PROJECT = load("data/project.json")
HEAT = PROJECT["heat"]
MAPS = {m["id"]: m for m in load("data/maps/all.json")["maps"]}
ENCOUNTERS = {e["id"]: e for e in load("data/encounters/all.json")["encounters"]}
ENEMIES = {e["id"]: e for e in load("data/enemies/all.json")["enemies"]}
ITEMS = {i["id"]: i for i in load("data/items.json")["items"]}
STATUSES = {s["id"]: s for s in load("data/status_effects.json")["status_effects"]}
SHOP = {s["id"]: s for s in load("data/shop.json")["shops"]}
DIALOGUE = {d["id"]: d for d in load("data/dialogue/all.json")["dialogue"]}
FLAGS = set(load("data/flags.json")["flags"])


def gml(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def dialogue_lines(row):
    out = []
    for line in row.get("lines", []):
        out.append(line)
    for page in row.get("pages", []):
        out.extend(page.get("lines", []))
    return out


# ---- wanted mirror (data/project.json heat, pp_police.gml) ----

def stars(kills):
    s = 0
    for i, t in enumerate(HEAT["star_kills"]):
        if kills >= t:
            s = i + 1
    return s


def heat_of(kills, calm_steps):
    return max(0, stars(kills) - calm_steps // HEAT["decay_steps"])


def roster_type(heat_, slot, total, van_done=False, inspector_done=False):
    """Mirror of pp_police_type_for including the G7 van slot."""
    vb = HEAT.get("van_boss")
    if vb and heat_ >= vb["heat"] and slot == 0 and not van_done:
        return vb["id"]
    det = HEAT["detective"]
    if heat_ >= det["heat"] and slot == total - 1 and total >= 3 and not inspector_done:
        return det["id"]
    army = HEAT.get("army", {})
    slots = army.get("slots", {}).get(str(heat_), [])
    if 0 <= slot < len(slots):
        return slots[slot]
    tier = min(max(heat_ - slot, 1), len(HEAT["types"]))
    return HEAT["types"][tier - 1]["id"]


def fine_cost(star_count):
    table = POST["wanted"]["fine_gold_by_star"]
    return table[min(max(star_count, 0), len(table) - 1)]


def pay_fine(gold, kills):
    """Mirror of pp_postcredits_pay_fine without the world roster clear."""
    s = stars(kills)
    if s <= 0:
        return "none", gold, kills
    cost = fine_cost(s)
    if gold < cost:
        return "poor", gold, kills
    return "ok", gold - cost, 0


# ---- NPCs ----

def test_npcs_are_data_driven_and_placed_on_free_tiles():
    assert POST["active_flag"] == "postcredits"
    placed = [n for n in POST["npcs"] if not n.get("existing_actor")]
    assert len(placed) >= 10
    for npc in placed:
        m = MAPS[npc["map"]]
        coll = m["collision"]
        assert coll[npc["y"]][npc["x"]] == "0", npc["id"]
        actors = m.get("actors", [])
        row = next(a for a in actors if a["id"] == npc["id"])
        assert (row["x"], row["y"]) == (npc["x"], npc["y"])
        assert row.get("postcredits") is True
        assert row["dialogue"] == npc["dialogue"]
        assert 8 <= npc["look"] <= 29
        spawns = {(v["x"], v["y"]) for v in m.get("spawns", {}).values()}
        assert (npc["x"], npc["y"]) not in spawns


def test_npc_lines_exist_and_fit_the_box():
    for npc in POST["npcs"]:
        for did in filter(None, [npc["dialogue"], npc.get("spared_dialogue")]):
            assert did in DIALOGUE, did
            lines = dialogue_lines(DIALOGUE[did])
            assert lines
            assert all(len(line) <= 28 for line in lines), (did, lines)
            for page in DIALOGUE[did].get("pages", []):
                assert len(page.get("lines", [])) <= 3, did


def test_npc_fights_are_existing_pedestrian_encounters():
    for npc in POST["npcs"]:
        enc_id = npc.get("fight_encounter", "")
        if not enc_id:
            continue
        enc = ENCOUNTERS[enc_id]
        assert enc.get("pedestrian") is True, enc_id
        assert enc["enemies"] == [npc["enemy"]], enc_id
        assert npc["enemy"] in ENEMIES


def test_percy_never_appears_when_lost_on_the_kill_route():
    percy = next(n for n in POST["npcs"] if n["id"] == "pc_percy_after")
    assert percy["requires_not_flag"] == "percy_dead"
    row = next(a for a in MAPS[percy["map"]]["actors"] if a["id"] == "pc_percy_after")
    assert row["condition"] == "!percy_dead"
    code = gml("game/scripts/pp_postcredits/pp_postcredits.gml")
    assert '"percy_dead"' in code and '"percy_lost"' in code


def test_spared_variants_stand_down_instead_of_vanishing():
    for npc in POST["npcs"]:
        if not npc.get("enemy") or npc.get("existing_actor"):
            continue
        m = MAPS[npc["map"]]
        sv = next(a for a in m["actors"] if a["id"] == npc["id"] + "_spared")
        assert sv["condition"] == npc["enemy"] + "_spared"
        assert "fight_encounter" not in sv


# ---- wanted ----

def test_kill_raises_wanted_by_star_thresholds():
    assert [heat_of(k, 0) for k in (0, 1, 2, 3, 4, 6, 9)] == [0, 1, 2, 3, 4, 5, 5]


def test_wanted_decays_one_star_per_calm_window():
    decay = HEAT["decay_steps"]
    assert heat_of(6, decay - 1) == 5
    assert heat_of(6, decay) == 4
    assert heat_of(6, 2 * decay) == 3
    assert heat_of(1, decay) == 0


def test_counts_by_heat_grow_to_the_van_and_the_boss():
    assert HEAT["count_by_heat"] == [0, 1, 2, 2, 3, 4]
    # heat 5: van first, army slots next, inspector last until done
    got = [roster_type(5, slot, 4) for slot in range(4)]
    assert got[0] == "police_armoured_van"
    assert got[-1] == "police_inspector"
    # once the van is done the old army slot returns
    assert roster_type(5, 0, 4, van_done=True) == "police_army_tank"
    # heat 4 opens with the army squad, lower heats climb the police types
    assert roster_type(4, 0, 3) == "police_army_squad"
    assert roster_type(1, 0, 1) == "police_pcso"
    assert roster_type(3, 0, 2) == "police_dog_unit"
    assert roster_type(3, 1, 2) == "police_constable"


def test_armoured_van_boss_data():
    assert HEAT["van_boss"]["id"] == "police_armoured_van"
    assert HEAT["van_boss"]["done_flag"] == "police_armoured_van_done"
    van = ENEMIES["police_armoured_van"]
    car = ENEMIES["police_army_car"]
    assert van["max_hp"] > car["max_hp"]
    assert van["patterns"] == car["patterns"]
    enc = ENCOUNTERS["police_armoured_van"]
    assert enc["police"] is True
    assert enc["enemies"] == ["police_armoured_van"]
    assert "police_armoured_van_done" in enc["flags_on_kill"]
    assert "police_armoured_van_done" in enc["flags_on_spare"]


def test_fine_table_and_payment_reset():
    table = POST["wanted"]["fine_gold_by_star"]
    assert table[0] == 0 and len(table) == 6
    assert all(b > a for a, b in zip(table, table[1:]))
    assert pay_fine(1000, 4) == ("ok", 1000 - fine_cost(4), 0)
    assert pay_fine(0, 0) == ("none", 0, 0)
    status, gold, kills = pay_fine(10, 6)
    assert status == "poor" and gold == 10 and kills == 6


def test_death_resets_wanted():
    # pp_postcredits_on_death clears the civilian kill count, same sink as a fine.
    assert stars(0) == 0
    code = gml("game/scripts/pp_postcredits/pp_postcredits.gml")
    assert "function pp_postcredits_on_death" in code
    assert "pp_police_reset_wanted" in code


# ---- Master Bolt mission ----

def mission_counts(flags):
    have = 0
    remaining = []
    for enc_id in POST["master_bolt_mission"]["monster_encounters"]:
        if "kill_" + enc_id in flags:
            have += 1
        else:
            remaining.append(enc_id)
    return have, remaining


def test_master_bolt_mission_unlock_condition():
    mission = POST["master_bolt_mission"]
    monsters = [e["id"] for e in ENCOUNTERS.values() if e.get("tier") == "monster"]
    assert sorted(mission["monster_encounters"]) == sorted(monsters)
    have, remaining = mission_counts(set())
    assert (have, remaining) == (0, mission["monster_encounters"])
    # dealt credit alone does not count: the mission wants kills
    have, _ = mission_counts({"dealt_" + m} for m in monsters)
    assert have == 0
    have, remaining = mission_counts({"kill_" + m for m in monsters})
    assert have == len(monsters) and remaining == []
    code = gml("game/scripts/pp_postcredits/pp_postcredits.gml")
    assert "pp_postcredits_master_bolt_counts" in code
    assert "pc_master_bolt_scene" in code


def test_master_bolt_remade_stats():
    item = ITEMS[POST["master_bolt_mission"]["reward_item"]]
    bolt = ITEMS["master_bolt"]
    assert item["own_flag"] == "own_master_bolt_remade"
    assert item["damage_max"] > bolt["damage_max"]
    assert item["crit_damage"] > bolt["crit_damage"]
    assert item["own_flag"] in FLAGS and item["equip_flag"] in FLAGS
    scene = DIALOGUE[POST["master_bolt_mission"]["scene_dialogue"]]
    assert dialogue_lines(scene)


# ---- Ye Olde Curiosities ----

def test_shop_stock_is_legal_sounding_and_effectful():
    shop = SHOP["ye_olde_curiosities"]
    assert shop["name"] == "Ye Olde Curiosities"
    stock = [row for row in shop["inventory"] if "service" not in row]
    assert 6 <= len(stock) <= 10
    service = [row for row in shop["inventory"] if row.get("service") == "pay_wanted_fine"]
    assert len(service) == 1
    assert service[0]["item"] in ITEMS
    banned = ("pill", "powder", "blotter", "shroom", "snow day", "roll-up", "roll_up")
    for row in stock:
        item = ITEMS[row["item"]]
        text = (item["name"] + " " + item["description"]).lower()
        assert not any(word in text for word in banned), item["id"]
        eff = item.get("inflicts") or item.get("also_inflicts")
        assert eff in STATUSES, item["id"]
        assert item["id"] in STATUSES[eff].get("applied_by", [])
        assert item.get("g7_shop") is True


class EffectMirror:
    """Mirror of pp_postcredits_apply, pp_postcredits_step and the getters."""

    def __init__(self):
        self.effects = {}

    def apply(self, effect_id):
        row = STATUSES.get(effect_id)
        if row is None:
            return False
        steps = row.get("duration_steps", 0)
        if steps > 0:
            self.effects[effect_id] = steps
        return True

    def step(self):
        expired = []
        for eid in list(self.effects):
            self.effects[eid] -= 1
            if self.effects[eid] <= 0:
                expired.append(eid)
                del self.effects[eid]
        return expired

    def active(self, field):
        return any(STATUSES[eid].get(field) for eid in self.effects)

    def money_mult(self):
        mult = 1.0
        for eid in self.effects:
            mult = max(mult, STATUSES[eid].get("money_multiplier_percent", 100) / 100)
        return mult


def test_each_shop_effect_applies_and_expires():
    items = [ITEMS[row["item"]] for row in SHOP["ye_olde_curiosities"]["inventory"] if "service" not in row]
    for item in items:
        eff_id = item.get("inflicts") or item.get("also_inflicts")
        row = STATUSES[eff_id]
        mirror = EffectMirror()
        assert mirror.apply(eff_id)
        steps = row.get("duration_steps", 0)
        if steps > 0:
            assert eff_id in mirror.effects
            for _ in range(steps - 1):
                assert mirror.step() == []
            assert mirror.step() == [eff_id]
            assert eff_id not in mirror.effects
        else:
            # battle only status: its turns field carries the duration instead
            assert row["duration_turns"] > 0


def test_step_timed_effect_flags():
    mirror = EffectMirror()
    assert mirror.apply("g7_backwards")
    assert mirror.active("reverse_controls_steps")
    assert mirror.apply("g7_palette")
    assert mirror.active("palette_swap")
    assert mirror.apply("g7_rhyming")
    assert mirror.active("rhyme_act_only")
    assert mirror.apply("g7_lucky")
    assert mirror.money_mult() == 2.0
    assert mirror.apply("g7_teleporty")
    assert STATUSES["g7_teleporty"]["teleport_on_expire"] is True
    assert STATUSES["g7_giggling"]["enemy_attack_multiplier_percent"] == 60
    for _ in range(STATUSES["g7_backwards"]["duration_steps"]):
        mirror.step()
    assert not mirror.active("reverse_controls_steps")
    assert mirror.money_mult() == 2.0
    for _ in range(STATUSES["g7_lucky"]["duration_steps"]):
        mirror.step()
    assert mirror.money_mult() == 1.0


def test_fine_row_and_gml_hooks():
    assert POST["wanted"]["fine_service"] == "pay_wanted_fine"
    shop_code = gml("game/scripts/pp_shop/pp_shop.gml")
    assert "pay_wanted_fine" in shop_code
    assert "pp_postcredits_money_mult" in shop_code
    police_code = gml("game/scripts/pp_police/pp_police.gml")
    assert "van_boss" in police_code
    assert 'pp_font_draw("*"' in police_code
    overworld = gml("game/scripts/pp_overworld/pp_overworld.gml")
    assert "pp_postcredits_begin" in overworld
    assert "pp_postcredits_actor_hidden" in overworld
    assert "pp_postcredits_battle_finished" in overworld
    assert "pp_postcredits_step" in overworld


def test_forbidden_territory_not_touched():
    # Menus are G1 and ACT and mercy are G2A: no postcredits wiring there.
    assert "pp_postcredits" not in gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")
    assert "pp_postcredits" not in gml("game/scripts/pp_battle_director/pp_battle_director.gml")
    assert not any(e.get("g7_shop") for e in ENCOUNTERS.values())


def test_flags_and_no_long_dashes():
    for flag in ("postcredits", "own_master_bolt_remade", "equip_master_bolt_remade",
                 "police_armoured_van_done", "master_bolt_mission_done", "wanted_fine_paid"):
        assert flag in FLAGS
    with open(os.path.join(ROOT, "data/postcredits.json"), encoding="utf-8") as fh:
        text = fh.read()
    assert "\u2014" not in text and "\u2013" not in text
    for npc in POST["npcs"]:
        for did in filter(None, [npc["dialogue"], npc.get("spared_dialogue")]):
            for line in dialogue_lines(DIALOGUE[did]):
                assert "\u2014" not in line and "\u2013" not in line
