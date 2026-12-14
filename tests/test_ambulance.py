"""Phase O item 4 (Nayil's rule): a human NPC's sprite stays after a battle only if they took no damage at all.
Damaged then spared (the ambulance dialog) and killed both leave the map, and stay gone after a save and a Continue.
The placement rules are mirrored here from pp_overworld_actor_new and pp_overworld_marker_hidden and checked on the real data."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gml(rel):
    return (ROOT / rel).read_text(encoding="utf-8-sig", errors="ignore")


def data(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def flag_on(flags, name):
    neg = name.startswith("!")
    on = bool(flags.get(name.lstrip("!"), False))
    return (not on) if neg else on


def placed(actor, flags):
    """Mirror of pp_overworld_actor_new for the fields that matter here."""
    if actor.get("gone_flag") and flags.get(actor["gone_flag"]):
        return False
    fe = actor.get("fight_encounter", "")
    if fe and flags.get("nhs_" + fe):
        return False
    if actor.get("condition") and not flag_on(flags, actor["condition"]):
        return False
    if fe and (flags.get(fe + "_killed") or flags.get(fe + "_spared")):
        return False  # round 2 rule: the enemy id is the encounter id for Mollie Dunn
    return True


def mollie_visible(flags):
    quay = next(m for m in data("data/maps/all.json")["maps"] if m["id"] == "southampton_town_quay")
    return [a["id"] for a in quay["actors"] if a["id"].startswith("mollie_dunn") and a["id"] != "mollie_dunn_calm" and placed(a, flags)]


def after_battle(outcome, damaged):
    """The ledger flags a battle leaves, as pp_flow_battle_result and pp_overworld_spare_effect set them."""
    flags = {"mollie_1": True, "mollie_2": True, "mollie_3": True}
    if outcome == "kill":
        flags["mollie_dunn_killed"] = True
        flags["kill_mollie_dunn"] = True
    else:
        flags["mollie_dunn_spared"] = True
        if damaged:
            flags["nhs_mollie_dunn"] = True
    return flags


def survives_save(flags):
    """pp_save_flag_allowed: every flag the game wrote must be accepted, or the load drops it."""
    known = set(data("data/flags.json")["flags"])
    return {k: v for k, v in flags.items() if k in known or k.startswith(("kill_", "nhs_", "trig_")) or k.endswith("_killed")}


def test_mollie_undamaged_spare_stays_damaged_spare_and_kill_leave():
    assert mollie_visible(after_battle("spare", damaged=False)) == ["mollie_dunn_spared"]
    assert mollie_visible(after_battle("spare", damaged=True)) == []
    assert mollie_visible(after_battle("kill", damaged=False)) == []


def test_every_outcome_is_the_same_after_save_and_continue():
    for outcome, damaged in (("spare", False), ("spare", True), ("kill", False)):
        flags = after_battle(outcome, damaged)
        assert mollie_visible(survives_save(flags)) == mollie_visible(flags), (outcome, damaged)


def test_nhs_flag_registered_and_set_by_the_spare_effect():
    assert "nhs_mollie_dunn" in data("data/flags.json")["flags"]
    src = gml("game/scripts/pp_overworld/pp_overworld.gml")
    body = src[src.index("function pp_overworld_spare_effect"):src.index("function pp_overworld_trigger_seen")]
    assert "pp_ledger_set_flag(global.pp_ledger, pp_encounter_nhs_flag(_encounter_id), true)" in body
    assert body.index("pp_encounter_nhs_flag") < body.index('pp_dialogue_open("mercy_nhs")')
    assert "marker_off" in body.split("pp_encounter_nhs_flag")[1], "live markers leave at once"
    assert "pp_world_destroy_actor" in body.split("pp_encounter_nhs_flag")[1], "live actors leave at once"
    assert 'return "nhs_" + string(_encounter_id)' in gml("game/scripts/pp_ledger/pp_ledger.gml")


def test_placement_rules_read_the_nhs_flag():
    src = gml("game/scripts/pp_overworld/pp_overworld.gml")
    actor = src[src.index("function pp_overworld_actor_new"):]
    actor = actor[:actor.index("\n}\n")]
    assert "pp_encounter_nhs_flag(string(_a.fight_encounter))" in actor
    hidden = src[src.index("function pp_overworld_marker_hidden"):]
    hidden = hidden[:hidden.index("\n}\n")]
    assert "pp_encounter_nhs_flag(_enc)" in hidden and "pp_encounter_kill_flag(_enc)" in hidden


def test_save_accepts_the_per_encounter_flags():
    save = gml("game/scripts/pp_save/pp_save.gml")
    assert re.search(r'string_copy\(_name, 1, 5\) == "kill_" \|\| string_copy\(_name, 1, 4\) == "nhs_"', save)


def test_audit_every_actor_that_offers_a_fight_has_an_ambulance_exit():
    """Every map actor row that names a fight_encounter is hidden by the nhs flag (generic rule), and every row that
    stands for the same person after a spare names the flag as its gone_flag, so no variant of her can stay."""
    for m in data("data/maps/all.json")["maps"]:
        fights = {a["fight_encounter"] for a in m.get("actors", []) if a.get("fight_encounter")}
        for enc in fights:
            spared_rows = [a for a in m["actors"] if a.get("condition", "").endswith(enc + "_spared")]
            assert spared_rows, (m["id"], enc, "a spared variant is expected")
            for a in spared_rows:
                assert a.get("gone_flag") == "nhs_" + enc, (m["id"], a["id"])
            assert "nhs_" + enc in data("data/flags.json")["flags"]


def test_audit_police_leave_after_every_fight():
    """Police are chasers, not map people: the engaged officer is removed whatever the outcome (damaged or not)."""
    src = gml("game/scripts/pp_police/pp_police.gml")
    body = src[src.index("function pp_police_battle_finished"):]
    assert "array_delete(_world.police, _idx, 1)" in body.split("\n}\n")[0]
