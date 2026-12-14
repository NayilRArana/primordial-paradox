"""PARTY-INDEPENDENCE 2026-12-12 (Nayil's playtest: Zander and Percy's turns seemed linked).

Each party member has their own hp, will, equipped weapon and status effects; turns alternate by slot and skip a downed
member; the enemy answers one living member; the fight is lost only when everyone is down; the save carries a `party`
list and an old save (no such key) migrates. This file holds the GML to those names (static) and mirrors the rules in
Python so the numbers are checked by running them. See knowledge/PARTY-INDEPENDENCE-2026-12-12.md. No dashes of the
long kind appear in this file.
"""
import copy
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gml(p):
    return (ROOT / p).read_text(encoding="utf-8-sig").replace("\r\n", "\n")


DIR = gml("game/scripts/pp_battle_director/pp_battle_director.gml")
SAVE = gml("game/scripts/pp_save/pp_save.gml")
LEDGER = gml("game/scripts/pp_ledger/pp_ledger.gml")
PAUSE = gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")
OVER = gml("game/scripts/pp_overworld/pp_overworld.gml")
PARTY = json.loads((ROOT / "data/characters/party.json").read_text(encoding="utf-8-sig"))
ITEMS = json.loads((ROOT / "data/items.json").read_text(encoding="utf-8-sig"))["items"]
POWERS = json.loads((ROOT / "data/powers.json").read_text(encoding="utf-8-sig"))["powers"]
ITEM_BY_ID = {r["id"]: r for r in ITEMS}


# ---------------------------------------------------------------- data

def test_each_member_has_a_character_row_with_own_stats():
    rows = {r.get("member", r["id"]): r for r in PARTY["characters"]}
    assert {"zander", "percy"} <= set(rows)
    for m in ("zander", "percy"):
        r = rows[m]
        assert r["max_hp"] >= 1 and r["will_max"] >= 1
        assert ITEM_BY_ID[r["weapon"]]["kind"] == "weapon"
        for p in r["starting_powers"]:
            assert any(x["id"] == p and x.get("wielder") == m for x in POWERS), (m, p)
    assert rows["percy"]["max_hp"] != rows["zander"]["max_hp"] or rows["percy"]["will_max"] != rows["zander"]["will_max"]


def test_roster_names_every_character_row():
    roster = {r["member"] for r in PARTY["roster"]}
    for r in PARTY["characters"]:
        assert r.get("member", r["id"]) in roster or r["id"] == "hero"


# ---------------------------------------------------------------- static GML pins

def test_battle_has_a_record_per_member_and_actor_is_a_reference():
    for token in ["actor: _members[0],", "party: _members,", "party_index: 0,", "target: -1,",
                  "function pp_battle_members_build(", "function pp_battle_set_actor(",
                  "function pp_battle_pick_target(", "function pp_battle_members_commit(",
                  "function pp_battle_party_alive(", "function pp_party_heal_all("]:
        assert token in DIR, token
    assert "_battle.actor = _battle.party[_i];" in DIR
    assert "_battle.actor_effects = _battle.actor.effects;" in DIR


def test_turn_skips_downed_and_enemy_picks_a_target_and_loss_needs_everyone_down():
    assert "if (_battle.party[k].hp <= 0) continue;" in DIR
    assert "pp_battle_pick_target(_battle);\n        pp_battle_phase_set(_battle, PPBattlePhase.telegraph);" in DIR
    assert "if (pp_battle_party_alive(_battle) <= 0) {" in DIR
    assert "KNOCKED OUT status" in DIR   # Phase N replaced the old "is down!" line with the status
    assert "pp_battle_members_commit(_battle);" in DIR


def test_equipment_is_per_member():
    assert "pp_equip_set(_list[_battle.equip_cursor], string(pp_battle_active_slot(_battle).id));" in DIR
    assert "pp_equip_set(_list[_menu.eq_cursor], _members[_menu.eq_member]);" in PAUSE
    assert "function pp_equip_flag_weapon(" in DIR
    assert "members: {}" in LEDGER
    assert "pp_party_heal_all(global.pp_ledger);" in OVER


def test_save_carries_party_rows_and_migrates():
    assert '"fight_exits", "gold", "party"' in SAVE
    assert 'return ["fight_exits", "gold", "party"];' in SAVE
    for token in ["function pp_save_party_problem(", "function pp_save_snapshot_party(", "function pp_save_migrate_party(",
                  "party: pp_save_snapshot_party(_ledger),", "pp_save_migrate_party(_ledger, _d.hp);"]:
        assert token in SAVE, token
    assert re.search(r"#macro PP_SAVE_FORMAT 1\b", gml("game/scripts/pp_config/pp_config.gml"))
    assert "pp_save_area_path" in SAVE and "pp_save_migrate_old" in SAVE


def test_no_absolute_paths_in_new_save_code():
    for m in re.finditer(r"file_[a-z_]+\(\s*\"([^\"]*)\"", SAVE):
        assert not re.match(r"^[A-Za-z]:|^/", m.group(1)), m.group(0)


# ---------------------------------------------------------------- python mirror of the rules

CH = {r.get("member", r["id"]): r for r in PARTY["characters"]}
LEAD = "zander"


def default_weapon(member):
    # Bug fix 2026-12-12: a member's own default is the weapon their party.json row names (Percy: the trident).
    for c in PARTY["characters"]:
        if c.get("member", c["id"]) == member and c.get("weapon") in ITEM_BY_ID and wields(ITEM_BY_ID[c["weapon"]], member):
            return c["weapon"]
    for r in ITEMS:
        if r.get("kind") == "weapon" and (r.get("wielder") == member or member in r.get("wielders", [])):
            if "own_flag" not in r:
                return r["id"]
    return ""


class Ledger:
    def __init__(self):
        self.hp = None
        self.flags = {}
        self.members = {}


def wields(row, member):
    return row.get("wielder") == member or member in row.get("wielders", [])


def owned(row, led):
    return "own_flag" not in row or led.flags.get(row["own_flag"], False)


def equip_list(led, member):
    rows = [r for r in ITEMS if r.get("kind") == "weapon" and wields(r, member) and owned(r, led)]
    d = default_weapon(member)
    return sorted(rows, key=lambda r: 0 if r["id"] == d else 1)  # the member's own default leads


def flag_weapon(led, member):
    if member != LEAD:
        return ""
    for r in ITEMS:
        if r.get("kind") == "weapon" and "equip_flag" in r and wields(r, member) and led.flags.get(r["equip_flag"]):
            return r["id"]
    return ""


def member_hp(led, m):
    mx = CH[m]["max_hp"]
    st = led.members.get(m)
    if st and "hp" in st:
        return max(0, min(st["hp"], mx))
    if m == LEAD and led.hp is not None:
        return max(0, min(led.hp, mx))
    return mx


def current_weapon(led, m):
    lst = equip_list(led, m)
    st = led.members.get(m)
    if st is not None and "weapon" in st:
        for r in lst:
            if r["id"] == st["weapon"]:
                return r["id"]
    elif m == LEAD:
        fw = flag_weapon(led, m)
        if fw:
            return fw
    return lst[0]["id"] if lst else ""


def ensure(led, m):
    if m in led.members:
        return led.members[m]
    c = CH[m]
    st = {"hp": member_hp(led, m), "max_hp": c["max_hp"], "will": c["will_max"], "will_max": c["will_max"]}
    w = flag_weapon(led, m)
    if w:
        st["weapon"] = w
    led.members[m] = st
    return st


def equip_set(led, m, row_id):
    row = ITEM_BY_ID[row_id]
    if not owned(row, led) or not wields(row, m):
        return False
    ensure(led, LEAD)
    st = ensure(led, m)
    for other, o in led.members.items():
        if other != m and "own_flag" in row and o.get("weapon") == row_id:
            lst = equip_list(led, other)
            o["weapon"] = lst[0]["id"] if lst else ""
    st["weapon"] = row_id
    lw = led.members[LEAD]
    for r in ITEMS:
        if r.get("kind") == "weapon" and "equip_flag" in r and wields(r, LEAD):
            led.flags[r["equip_flag"]] = lw.get("weapon") == r["id"]
    return True


class Battle:
    def __init__(self, led, joined, seed=1):
        self.led = led
        self.party = []
        for m in joined:
            c = CH[m]
            self.party.append({"id": m, "hp": member_hp(led, m), "max_hp": c["max_hp"], "will": c["will_max"],
                               "will_max": c["will_max"], "weapon": current_weapon(led, m), "effects": []})
        self.active = 0
        self.idx = 0
        self.rng = random.Random(seed)
        self.defeated = False

    @property
    def actor(self):
        return self.party[self.idx]

    def alive(self):
        return [i for i, p in enumerate(self.party) if p["hp"] > 0]

    def advance(self):
        for k in range(self.active + 1, len(self.party)):
            if self.party[k]["hp"] > 0:
                self.active = k
                self.idx = k
                return True
        self.active = self.alive()[0] if self.alive() else 0
        self.idx = self.active
        return False

    def pick_target(self):
        a = self.alive()
        if not a:
            return -1
        pick = a[0] if len(a) == 1 else self.rng.choice(a)
        self.idx = pick
        return pick

    def hit(self, dmg):
        self.actor["hp"] = max(0, self.actor["hp"] - dmg)
        if self.actor["hp"] <= 0 and not self.alive():
            self.defeated = True

    def commit(self):
        for p in self.party:
            st = ensure(self.led, p["id"])
            st["hp"] = max(1, min(p["hp"], p["max_hp"]))
            st["will"] = p["will_max"]
            st["weapon"] = p["weapon"]
            if p["id"] == LEAD:
                self.led.hp = st["hp"]


def test_hp_is_per_member():
    b = Battle(Ledger(), ["zander", "percy"])
    assert b.party[0]["max_hp"] == CH["zander"]["max_hp"] and b.party[1]["max_hp"] == CH["percy"]["max_hp"]
    b.idx = 1
    b.hit(5)
    assert b.party[1]["hp"] == CH["percy"]["max_hp"] - 5
    assert b.party[0]["hp"] == CH["zander"]["max_hp"]


def test_will_is_per_member():
    b = Battle(Ledger(), ["zander", "percy"])
    b.idx = 0
    b.actor["will"] -= 1
    assert b.party[1]["will"] == CH["percy"]["will_max"]
    assert b.party[0]["will"] == CH["zander"]["will_max"] - 1


def test_turns_alternate_and_skip_a_downed_member():
    b = Battle(Ledger(), ["zander", "percy"])
    order = [b.active]
    while b.advance():
        order.append(b.active)
    assert order == [0, 1] and b.active == 0
    b.party[0]["hp"] = 0
    b.active = b.alive()[0]  # end of round: the next round opens on the first member standing
    assert b.active == 1 and b.advance() is False and b.active == 1
    b.party[0]["hp"] = 10
    b.party[1]["hp"] = 0
    order = [b.active]
    while b.advance():
        order.append(b.active)
    assert b.active == 0


def test_enemy_hits_one_living_member_and_loss_needs_everyone_down():
    b = Battle(Ledger(), ["zander", "percy"], seed=7)
    hit_ids = set()
    for _ in range(40):
        b.party[0]["hp"] = b.party[0]["max_hp"]
        b.party[1]["hp"] = b.party[1]["max_hp"]
        t = b.pick_target()
        hit_ids.add(t)
        b.hit(1)
    assert hit_ids == {0, 1}
    b.party[0]["hp"] = 0
    b.party[1]["hp"] = 3
    assert b.pick_target() == 1
    b.hit(99)
    assert b.defeated
    b2 = Battle(Ledger(), ["zander", "percy"])
    b2.idx = 0
    b2.hit(999)
    assert not b2.defeated and b2.pick_target() == 1


def test_lone_member_draws_no_rng():
    b = Battle(Ledger(), ["zander"], seed=3)
    state = b.rng.getstate()
    b.pick_target()
    assert b.rng.getstate() == state


def test_weapons_are_per_member_and_one_gun_has_one_holder():
    led = Ledger()
    led.flags["own_percys_flintlock"] = True
    assert current_weapon(led, "zander") == "dads_good_knife" and current_weapon(led, "percy") == "trident"
    assert equip_set(led, "zander", "percys_flintlock")
    assert current_weapon(led, "zander") == "percys_flintlock"
    assert current_weapon(led, "percy") == "trident"
    assert led.flags["equip_percys_flintlock"] is True
    assert equip_set(led, "percy", "percys_flintlock")
    assert current_weapon(led, "percy") == "percys_flintlock"
    assert current_weapon(led, "zander") == "dads_good_knife"
    assert led.flags["equip_percys_flintlock"] is False
    assert not equip_set(led, "percy", "dads_good_knife"), "the knife is Zander's alone"
    assert not equip_set(led, "percy", "master_bolt")


def test_down_member_returns_at_one_hp_and_lead_mirrors_ledger():
    led = Ledger()
    b = Battle(led, ["zander", "percy"])
    b.party[1]["hp"] = 0
    b.party[0]["hp"] = 7
    b.commit()
    assert led.members["percy"]["hp"] == 1 and led.hp == 7 == led.members["zander"]["hp"]
    b2 = Battle(led, ["zander", "percy"])
    assert [p["hp"] for p in b2.party] == [7, 1]


# ---------------------------------------------------------------- python mirror of the save

def snapshot(led, joined):
    rows = []
    for m in joined:
        c = CH[m]
        st = led.members.get(m, {})
        rows.append({"id": m, "hp": member_hp(led, m), "max_hp": c["max_hp"],
                     "will": min(st.get("will", c["will_max"]), c["will_max"]), "will_max": c["will_max"],
                     "weapon": current_weapon(led, m)})
    return {"format": 1, "hp": member_hp(led, LEAD), "max_hp": CH[LEAD]["max_hp"], "flags": dict(led.flags), "party": rows}


def party_problem(rows):
    if not isinstance(rows, list):
        return "not a list"
    if len(rows) > 8:
        return "too many"
    seen = set()
    for r in rows:
        if not isinstance(r, dict) or any(k not in r for k in ("id", "hp", "max_hp", "will", "will_max", "weapon")):
            return "row"
        if r["id"] not in CH or r["id"] in seen:
            return "id"
        seen.add(r["id"])
        if not (1 <= r["max_hp"] <= 999) or not (0 <= r["hp"] <= r["max_hp"]):
            return "hp"
        if not (1 <= r["will_max"] <= 99) or not (0 <= r["will"] <= r["will_max"]):
            return "will"
        if not isinstance(r["weapon"], str) or (r["weapon"] and r["weapon"] not in ITEM_BY_ID):
            return "weapon"
    return ""


def apply(d):
    led = Ledger()
    led.flags = dict(d["flags"])
    led.hp = d["hp"]
    if "party" in d:
        for r in d["party"]:
            rec = {"hp": r["hp"], "max_hp": r["max_hp"], "will": r["will"], "will_max": r["will_max"]}
            if r["weapon"]:
                rec["weapon"] = r["weapon"]
            led.members[r["id"]] = rec
            if r["id"] == LEAD:
                led.hp = r["hp"]
    else:
        c = CH[LEAD]
        st = {"hp": max(0, min(d["hp"], c["max_hp"])), "max_hp": c["max_hp"], "will": c["will_max"], "will_max": c["will_max"]}
        w = flag_weapon(led, LEAD)
        if w:
            st["weapon"] = w
        led.members[LEAD] = st
    return led


def test_save_round_trip_zander_only():
    led = Ledger()
    b = Battle(led, ["zander"])
    b.party[0]["hp"] = 9
    b.commit()
    d = json.loads(json.dumps(snapshot(led, ["zander"])))
    assert party_problem(d["party"]) == "" and len(d["party"]) == 1
    led2 = apply(d)
    assert member_hp(led2, "zander") == 9 and led2.hp == 9


def test_save_round_trip_zander_and_percy_after_recruit():
    led = Ledger()
    led.flags.update({"own_percys_flintlock": True})
    b = Battle(led, ["zander", "percy"])
    b.party[0]["hp"] = 12
    b.party[1]["hp"] = 4
    b.commit()
    equip_set(led, "percy", "percys_flintlock")
    d = json.loads(json.dumps(snapshot(led, ["zander", "percy"])))
    assert party_problem(d["party"]) == ""
    led2 = apply(d)
    assert [member_hp(led2, m) for m in ("zander", "percy")] == [12, 4]
    assert current_weapon(led2, "percy") == "percys_flintlock"
    assert current_weapon(led2, "zander") == "dads_good_knife"
    assert led2.hp == 12


def test_old_save_without_party_migrates_shared_values():
    old = {"format": 1, "hp": 11, "max_hp": 20,
           "flags": {"own_percys_flintlock": True, "equip_percys_flintlock": True, "percy_recruited": True}}
    led = apply(old)
    assert member_hp(led, "zander") == 11
    assert current_weapon(led, "zander") == "percys_flintlock"
    assert member_hp(led, "percy") == CH["percy"]["max_hp"]
    assert current_weapon(led, "percy") == "trident"
    again = json.loads(json.dumps(snapshot(led, ["zander", "percy"])))
    assert party_problem(again["party"]) == ""


def test_validator_rejects_bad_party_rows_and_repair_target_is_clean():
    ok = {"id": "percy", "hp": 3, "max_hp": 26, "will": 1, "will_max": 4, "weapon": "dads_good_knife"}
    assert party_problem([ok]) == ""
    for bad in (dict(ok, id="nobody"), dict(ok, hp=99), dict(ok, will=9), dict(ok, weapon="nope"), dict(ok, max_hp=0)):
        assert party_problem([bad]) != ""
    assert party_problem([ok, copy.deepcopy(ok)]) != ""
