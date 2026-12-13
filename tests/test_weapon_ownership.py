"""Bug fix 2026-12-12 (Nayil playtest: Percy's turn says he holds dad's good knife while Zander does too).

Root cause: party.json gave Percy the weapon dads_good_knife, the knife row listed Percy as a wielder, and the battle
build and commit copied that row into his save record. Fix: Percy's own weapon is the trident (data), the knife is
Zander's only, and one rule (pp_equip_resolve) keeps unique weapons single and every member on a weapon they can wield.
This file holds the data and GML pins (static) and mirrors the rule in Python so the cases are run, including the
save repair cases. No long dashes appear in this file.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gml(p):
    return (ROOT / p).read_text(encoding="utf-8-sig").replace("\r\n", "\n")


DIR = gml("game/scripts/pp_battle_director/pp_battle_director.gml")
SAVE = gml("game/scripts/pp_save/pp_save.gml")
PARTY = json.loads((ROOT / "data/characters/party.json").read_text(encoding="utf-8-sig"))
ITEMS = json.loads((ROOT / "data/items.json").read_text(encoding="utf-8-sig"))["items"]
WEAPONS = [r for r in ITEMS if r.get("kind") == "weapon"]
BY_ID = {r["id"]: r for r in WEAPONS}
CHAR = {r.get("member", r["id"]): r for r in PARTY["characters"]}


# ---------------------------------------------------------------- Python mirror of the GML rules

def wields(row, member, flags):
    if member in row.get("wielders", []) or row.get("wielder") == member:
        return True
    return row.get("pass_on_death_to") == member and bool(flags.get(row.get("pass_flag", ""), 0))


def owned(row, flags):
    return ("own_flag" not in row) or bool(flags.get(row["own_flag"], 0))


def unique(row):
    return bool(row.get("unique")) or "own_flag" in row


def default_id(member, flags):
    c = CHAR.get(member)
    if c and c.get("weapon") in BY_ID:
        r = BY_ID[c["weapon"]]
        if wields(r, member, flags) and owned(r, flags):
            return r["id"]
    for r in WEAPONS:
        if "wielder" in r and not unique(r) and wields(r, member, flags) and owned(r, flags):
            return r["id"]
    return ""


def resolve(recs, flags, keeper=""):
    notes = []
    for r in recs:
        w = r.get("weapon") or ""
        if not w:
            continue
        row = BY_ID.get(w)
        if row is None or not wields(row, r["id"], flags) or not owned(row, flags):
            r["weapon"] = default_id(r["id"], flags)
            notes.append(r["id"] + " cannot hold " + w)
    for row in WEAPONS:
        if not unique(row):
            continue
        holders = [i for i, r in enumerate(recs) if (r.get("weapon") or default_id(r["id"], flags)) == row["id"]]
        if len(holders) < 2:
            continue
        keep = holders[0]
        for i in holders:
            if recs[i]["id"] == row.get("wielder"):
                keep = i
                break
        for i in holders:
            if keeper and recs[i]["id"] == keeper:
                keep = i
                break
        for i in holders:
            if i != keep:
                d = default_id(recs[i]["id"], flags)
                recs[i]["weapon"] = "" if d == row["id"] else d
                notes.append(recs[i]["id"] + " shared " + row["id"])
    return notes


def current(recs, member, flags):
    r = next((x for x in recs if x["id"] == member), None)
    if r and r.get("weapon"):
        row = BY_ID.get(r["weapon"])
        if row and wields(row, member, flags) and owned(row, flags):
            return row["id"]
    return default_id(member, flags)


def equip_set(recs, member, wid, flags):
    row = BY_ID[wid]
    if not owned(row, flags) or not wields(row, member, flags):
        return False
    next(r for r in recs if r["id"] == member)["weapon"] = wid
    resolve(recs, flags, member)
    return True


FLAGS_GUN = {"own_percys_flintlock": 1}


# ---------------------------------------------------------------- data

def test_percy_default_is_his_trident_and_zander_default_is_the_knife():
    assert CHAR["percy"]["weapon"] == "trident"
    assert CHAR["zander"]["weapon"] == "dads_good_knife"
    assert default_id("percy", {}) == "trident"
    assert default_id("zander", {}) == "dads_good_knife"


def test_the_knife_is_zanders_alone_and_every_single_copy_is_unique():
    knife = BY_ID["dads_good_knife"]
    assert not wields(knife, "percy", {"percy_dead": 1})
    assert wields(knife, "zander", {})
    for wid in ("dads_good_knife", "percys_flintlock", "trident"):
        assert unique(BY_ID[wid]), wid


def test_percy_trident_row_has_the_menu_fields_of_a_weapon():
    t = BY_ID["trident"]
    for k in ("name", "description", "damage_min", "damage_max", "sprite", "equip_blurb", "wielder"):
        assert k in t, k
    assert t["wielder"] == "percy"


def test_no_default_is_another_members_signature_weapon():
    for m, c in CHAR.items():
        row = BY_ID[c["weapon"]]
        assert wields(row, m, {}), (m, c["weapon"])


# ---------------------------------------------------------------- rule mirror

def test_zander_and_percy_both_on_the_knife_is_fixed():
    recs = [{"id": "zander", "weapon": "dads_good_knife"}, {"id": "percy", "weapon": "dads_good_knife"}]
    notes = resolve(recs, {})
    assert recs[0]["weapon"] == "dads_good_knife" and recs[1]["weapon"] == "trident" and notes


def test_flintlock_held_by_percy_alone_stays_with_him_and_zander_has_the_knife():
    recs = [{"id": "zander", "weapon": ""}, {"id": "percy", "weapon": "percys_flintlock"}]
    assert resolve(recs, FLAGS_GUN) == []
    assert current(recs, "zander", FLAGS_GUN) == "dads_good_knife"
    assert current(recs, "percy", FLAGS_GUN) == "percys_flintlock"


def test_flintlock_on_both_is_held_once_and_the_loser_gets_their_own_default():
    recs = [{"id": "zander", "weapon": "percys_flintlock"}, {"id": "percy", "weapon": "percys_flintlock"}]
    resolve(recs, FLAGS_GUN)
    assert recs[0]["weapon"] == "percys_flintlock" and recs[1]["weapon"] == "trident"


def test_flintlock_moving_between_members_returns_each_to_their_own_default():
    recs = [{"id": "zander", "weapon": ""}, {"id": "percy", "weapon": ""}]
    assert equip_set(recs, "zander", "percys_flintlock", FLAGS_GUN)
    assert current(recs, "zander", FLAGS_GUN) == "percys_flintlock" and current(recs, "percy", FLAGS_GUN) == "trident"
    assert equip_set(recs, "percy", "percys_flintlock", FLAGS_GUN)
    assert current(recs, "percy", FLAGS_GUN) == "percys_flintlock"
    assert current(recs, "zander", FLAGS_GUN) == "dads_good_knife"
    assert equip_set(recs, "zander", "percys_flintlock", FLAGS_GUN)
    assert current(recs, "percy", FLAGS_GUN) == "trident"


def test_percy_cannot_equip_the_knife_and_an_unowned_gun_is_refused():
    recs = [{"id": "zander", "weapon": ""}, {"id": "percy", "weapon": ""}]
    assert not equip_set(recs, "percy", "dads_good_knife", {})
    assert not equip_set(recs, "zander", "percys_flintlock", {})


def test_after_percy_dies_zander_may_take_the_trident_once():
    flags = {"percy_dead": 1}
    recs = [{"id": "zander", "weapon": ""}]
    assert equip_set(recs, "zander", "trident", flags)
    recs2 = [{"id": "zander", "weapon": "trident"}, {"id": "percy", "weapon": "trident"}]
    resolve(recs2, flags)
    assert recs2[0]["weapon"] == "trident" or recs2[1]["weapon"] == "trident"
    assert sum(1 for r in recs2 if (r["weapon"] or default_id(r["id"], flags)) == "trident") == 1


# ---------------------------------------------------------------- save fix (document level, as pp_save_repair and the loader do)

def load_party_rows(rows, flags):
    rows = [dict(r) for r in rows]
    notes = resolve(rows, flags)
    return rows, notes


def test_saved_party_with_both_on_the_knife_loads_fixed_and_logs():
    rows = [{"id": "zander", "weapon": "dads_good_knife"}, {"id": "percy", "weapon": "dads_good_knife"}]
    fixed, notes = load_party_rows(rows, {"percy_recruited": 1})
    assert [r["weapon"] for r in fixed] == ["dads_good_knife", "trident"] and len(notes) == 1


def test_saved_party_with_the_flintlock_on_either_member_loads_fixed():
    for holder in ("zander", "percy"):
        rows = [{"id": "zander", "weapon": "percys_flintlock" if holder == "zander" else "dads_good_knife"},
                {"id": "percy", "weapon": "percys_flintlock" if holder == "percy" else "dads_good_knife"}]
        fixed, _ = load_party_rows(rows, FLAGS_GUN)
        got = {r["id"]: r["weapon"] for r in fixed}
        assert got[holder] == "percys_flintlock"
        other = "percy" if holder == "zander" else "zander"
        assert got[other] == ("trident" if other == "percy" else "dads_good_knife"), got


def test_a_clean_save_is_left_alone():
    rows = [{"id": "zander", "weapon": "dads_good_knife"}, {"id": "percy", "weapon": "trident"}]
    fixed, notes = load_party_rows(rows, {})
    assert fixed == rows and notes == []


# ---------------------------------------------------------------- static GML pins

def test_one_ownership_helper_is_used_by_every_path():
    assert "function pp_equip_resolve(_recs, _flags, _keeper" in DIR
    assert "function pp_equip_enforce(_ledger" in DIR
    assert "function pp_equip_default_id(_member" in DIR
    assert "function pp_equip_unique(_row)" in DIR
    set_body = DIR[DIR.index("function pp_equip_set("):DIR.index("/// The attack stat line for a menu")]
    assert "pp_equip_enforce(global.pp_ledger, _who)" in set_body
    assert "_olist[0]" not in DIR
    build = DIR[DIR.index("function pp_battle_members_build("):DIR.index("/// How many members are still standing.")]
    assert "pp_equip_enforce(_ledger)" in build and "pp_battle_member_weapon(_id)" in build
    commit = DIR[DIR.index("function pp_battle_members_commit("):DIR.index("/// Build a fight.")]
    assert "pp_equip_enforce(_battle.ledger)" in commit
    assert 'pp_equip_enforce(_ledger, "", "load slot "' in SAVE
    assert 'pp_equip_enforce(_ledger, "", "write fix")' in SAVE
    assert "pp_equip_resolve(_prow, _d.flags)" in SAVE


def test_the_default_comes_first_in_every_members_list_and_no_file_path_is_absolute():
    lst = DIR[DIR.index("function pp_equip_list("):DIR.index("/// The weapon this member swings")]
    assert "array_insert(_out, 0" in lst
    assert not re.search(r'file_\w+\("[A-Za-z]:', SAVE)
