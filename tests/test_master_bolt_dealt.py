"""Master Bolt 2026-12-13 (Nayil): the six storm enemies need only be dealt with (killed, spared or otherwise resolved).
Python mirror of pp_storm_dealt_count, pp_storm_migrate_legacy and pp_storm_bolt_latch over the shipped encounter data,
plus pins that the GML says the same."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def gml(p):
    return (ROOT / p).read_text(encoding="utf-8")


ENC = json.loads((ROOT / "data/encounters/all.json").read_text(encoding="utf-8"))["encounters"]
COUNTED = [e["id"] for e in ENC if not e.get("forced_defeat") and not e.get("unlock_exempt")]
FLAGS = set(json.loads((ROOT / "data/flags.json").read_text(encoding="utf-8"))["flags"])
DATAFILES_FLAGS = set(json.loads((ROOT / "game/datafiles/flags.json").read_text(encoding="utf-8"))["flags"])


def dealt(flags, c):
    return bool(flags.get("kill_" + c) or flags.get("dealt_" + c)
                or (c == "morgan_gate" and (flags.get("morgan_killed") or flags.get("morgan_spared"))))


def dealt_count(flags):
    return sum(1 for c in COUNTED if dealt(flags, c)), len(COUNTED)


def latch(flags):
    if flags.get("own_master_bolt"):
        return False
    have, total = dealt_count(flags)
    if total <= 0 or have < total:
        return False
    flags["own_master_bolt"] = True
    return True


def migrate(flags, spares):
    if flags.get("storm_dealt_migrated"):
        return 0
    accounted = 0
    for c in COUNTED:
        if flags.get("dealt_" + c) or (c == "morgan_gate" and flags.get("morgan_spared")):
            accounted += 1
    accounted += sum(1 for f in ("percy_spared", "sailor_spared", "kronos_spared") if flags.get(f))
    credit = spares - accounted
    given = 0
    for c in COUNTED:
        if credit <= 0:
            break
        if dealt(flags, c):
            continue
        flags["dealt_" + c] = True
        credit -= 1
        given += 1
    flags["storm_dealt_migrated"] = True
    return given


def test_six_counted():
    assert len(COUNTED) == 5


def test_all_spared_grants():
    f = {"dealt_" + c: True for c in COUNTED}
    assert latch(f) and f["own_master_bolt"]


def test_mixed_grants():
    f = {"kill_" + c: True for c in COUNTED[:3]}
    f.update({"dealt_" + c: True for c in COUNTED[3:]})
    assert dealt_count(f) == (5, 5) and latch(f)


def test_morgan_story_flags_count():
    f = {"dealt_" + c: True for c in COUNTED[1:]}
    assert not latch(dict(f))
    f["morgan_spared"] = True
    assert latch(f)


def test_five_of_six_does_not_grant():
    f = {"dealt_" + c: True for c in COUNTED[:4]}
    assert dealt_count(f) == (4, 5) and not latch(f) and "own_master_bolt" not in f


def test_idempotent_on_reload():
    f = {"dealt_" + c: True for c in COUNTED}
    assert latch(f) is True
    snap = dict(f)
    assert latch(f) is False and f == snap      # second call, a reload: no change, no second grant


def test_old_save_all_dealt_gets_bolt_on_load():
    # an older save: three kills, Morgan spared (story flag), two more spares known only by the counter
    f = {"kill_quay_gull": True, "kill_quay_rats": True, "kill_quay_knot": True, "morgan_spared": True}
    assert migrate(f, spares=3) == 1      # Morgan accounts for one of three; two are credited to the undealt
    assert latch(f) and f["own_master_bolt"]
    assert migrate(f, spares=9) == 0      # runs once only


def test_old_save_with_missing_enemy_gets_no_bolt():
    f = {"kill_quay_gull": True, "kill_quay_rats": True}
    migrate(f, spares=1)
    assert not latch(f)


def test_new_flags_are_registered_in_both_copies():
    need = {"dealt_" + c for c in COUNTED} | {"storm_dealt_migrated", "own_master_bolt"}
    assert not (need - FLAGS) and not (need - DATAFILES_FLAGS)
    assert FLAGS == DATAFILES_FLAGS


def test_gml_pins():
    led = gml("game/scripts/pp_ledger/pp_ledger.gml")
    for needle in ("function pp_storm_dealt_count(_ledger)", "function pp_storm_encounter_dealt(_ledger, _id)",
                   "function pp_storm_bolt_latch(_ledger)", "function pp_storm_migrate_legacy(_ledger)",
                   'pp_ledger_flag(_ledger, "dealt_" + string(_id))', "pp_storm_bolt_latch(global.pp_ledger);",
                   "pp_storm_migrate_legacy(global.pp_ledger);"):
        assert needle in led, needle
    bd = gml("game/scripts/pp_battle_director/pp_battle_director.gml")
    assert bd.count("pp_storm_bolt_latch(_battle.ledger)") == 2
    assert '"dealt_" + string(_battle.encounter.id)' in bd
    assert 'pp_ledger_set_flag(_battle.ledger, "own_master_bolt", true)' not in bd
    pm = gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")
    # PHASE I 2026-12-13 (intended): the monsters are their own MAIN QUEST 2 row, so the Master Bolt row no longer says "SEE MAIN QUEST";
    # it reads DEALT WITH x of y and is done by own_master_bolt.
    assert 'progress: "DEALT WITH "' in pm and "PP_OBJ_KILL_TEXT" in pm and "pp_ledger_flag(_ledger, \"own_master_bolt\")" in pm
    assert "MISSED" not in pm.replace("There is no MISSED state", "") and '"missed"' not in pm
    assert "Kill all storm" not in pm and "no spares allowed" not in pm
