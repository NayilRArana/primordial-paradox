"""G6: kill route rewards and Percy's loss. Mirrors the GML rules in Python (no window, no build)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


ITEMS = {r["id"]: r for r in load("data/items.json")["items"]}
FLAGS = set(load("data/flags.json")["flags"])
PARTY = load("data/characters/party.json")
SCENES = {s["id"]: s for s in load("data/scenes/all.json")["scenes"]}
DIALOGUE = {d["id"]: d for d in load("data/dialogue/all.json")["dialogue"]}
DIRECTOR = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
SAVE = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8")
BOT = (ROOT / "game/scripts/pp_bot/pp_bot.gml").read_text(encoding="utf-8")


def wields(row, member, flags):
    if member in (row.get("wielders") or []):
        return True
    if row.get("wielder") == member:
        return True
    return row.get("pass_on_death_to") == member and bool(flags.get(row.get("pass_flag", "")))


def owned(row, flags):
    if "own_flag" not in row:
        return "own_kill_tier" not in row
    return bool(flags.get(row["own_flag"]))


def usable(row_id, member, flags):
    row = ITEMS[row_id]
    return owned(row, flags) and wields(row, member, flags)


def joined(member, flags):
    for row in PARTY["roster"]:
        if row["member"] != member:
            continue
        if row.get("lost_flag") and flags.get(row["lost_flag"]):
            return False
        if member == "percy" and (flags.get("percy_dead") or flags.get("percy_killed")):
            return False
        if "recruit_flag" not in row:
            return True
        return bool(flags.get(row["recruit_flag"]))
    return True


def flat_lines(dlg):
    out = []
    for page in dlg.get("pages", []):
        out.extend(page.get("lines", []))
    out.extend(dlg.get("lines", []))
    return out


def kill_flags_from_sources():
    """Flags a kill save carries: battle record sets them, the kill scenes set them again."""
    flags = {}
    for needle in ('"percy_dead"', '"percy_lost"', '"own_trident"', '"own_percys_flintlock"'):
        assert needle in DIRECTOR, needle
    for sid in ("quay_percy_kill", "percy_aftermath_kill"):
        for cmd in SCENES[sid]["commands"]:
            if cmd["cmd"] == "setflag":
                flags[cmd["name"]] = True
    flags["percy_killed"] = True
    flags["percy_resolved"] = True
    return flags


def test_kill_route_save_holds_both_weapons_for_zander():
    flags = kill_flags_from_sources()
    assert flags["percy_lost"] and flags["percy_dead"]
    assert flags["own_percys_flintlock"]
    assert "percy_lost" in FLAGS and "own_trident" in FLAGS and "equip_trident" in FLAGS
    assert usable("trident", "zander", flags)
    assert usable("percys_flintlock", "zander", flags)
    assert ITEMS["trident"]["action"] == "thrust" and ITEMS["trident"]["action_name"] == "THRUST"
    assert ITEMS["percys_flintlock"]["action"] == "reticle" and ITEMS["percys_flintlock"]["action_name"] == "AIM"
    assert ITEMS["trident"]["equip_flag"] == "equip_trident"
    assert ITEMS["trident"]["pass_flag"] == "percy_dead" and ITEMS["trident"]["pass_on_death_to"] == "zander"
    for sprite in (ITEMS["trident"]["sprite"], ITEMS["percys_flintlock"]["sprite"]):
        assert sprite.startswith("spr_pp_")


def test_zander_cannot_wield_trident_before_the_kill():
    assert not usable("trident", "zander", {})
    assert not usable("percys_flintlock", "zander", {})


def test_percy_lost_is_permanent_in_party_and_save_size():
    flags = kill_flags_from_sources()
    # Even a crafted save that also sets the recruit flag must not bring him back.
    crafted = {**flags, "percy_recruited": True}
    assert joined("percy", flags) is False
    assert joined("percy", crafted) is False
    assert joined("zander", crafted) is True
    # Old saves with only the legacy kill flags stay lost too.
    assert joined("percy", {"percy_killed": True, "percy_recruited": True}) is False
    assert joined("percy", {"percy_dead": True, "percy_recruited": True}) is False
    # Spare route still recruits him.
    assert joined("percy", {"percy_recruited": True}) is True
    # The GML doors refuse him: joined check, heal guard, save size, bot set_party.
    assert '"lost_flag"' in DIRECTOR and "percy_lost" in DIRECTOR
    assert 'variable_struct_remove(_battle.ledger.members, "percy")' in DIRECTOR
    assert '"lost_flag"' in SAVE
    assert 'string(_members[_bi]) != "percy"' in BOT and "percy_lost" in BOT


def test_kill_text_exists_and_agrees():
    for dlg_id in ("quay_percy_win_kill", "percy_win_kill", "percy_epilogue_kill", "quay_percy_after_kill", "percy_gun_get"):
        assert dlg_id in DIALOGUE, dlg_id
        text = " ".join(flat_lines(DIALOGUE[dlg_id]))
        assert "\u2014" not in text and "\u2013" not in text, dlg_id
    for dlg_id in ("quay_percy_win_kill", "percy_win_kill", "percy_epilogue_kill", "quay_percy_after_kill"):
        text = " ".join(flat_lines(DIALOGUE[dlg_id]))
        assert "Zander takes the trident." in text and "And the flintlock." in text, dlg_id
        assert all(len(line) <= 28 for line in flat_lines(DIALOGUE[dlg_id])), dlg_id
    assert "Percy is gone for good." in " ".join(flat_lines(DIALOGUE["quay_percy_after_kill"]))
    assert "falls first" in " ".join(flat_lines(DIALOGUE["quay_percy_win_kill"]))
    assert "lies in two" not in " ".join(flat_lines(DIALOGUE["percy_epilogue_kill"]))
    assert "* HE DOES NOT GET UP." in DIRECTOR
    assert "* THE TRIDENT PASSES ON." in DIRECTOR
    zline = ITEMS["percys_flintlock"]["attack_line_by_member"]["zander"]
    assert "It is his now." in zline


def test_kill_scenes_reference_existing_dialogue():
    for sid in ("quay_percy_kill", "percy_aftermath_kill"):
        for cmd in SCENES[sid]["commands"]:
            if cmd["cmd"] == "say":
                assert cmd["id"] in DIALOGUE, (sid, cmd["id"])
