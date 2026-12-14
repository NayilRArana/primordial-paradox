"""Phase P item 2 (2026-12-13): calm, Sky Splitter and Master Bolt state across Percy's recruit or kill, in both orders and through
save then Continue. The ledger rules are mirrored from pp_ledger.gml over the real data; the save filter is mirrored from
pp_save_flag_allowed and pp_save_snapshot_flags (only the flags it accepts survive a write or a load)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = {k: json.loads((ROOT / "data" / v).read_text(encoding="utf-8")) for k, v in
        (("enc", "encounters/all.json"), ("flags", "flags.json"))}
KNOWN = set(DATA["flags"]["flags"])
MONSTERS = [e["id"] for e in DATA["enc"]["encounters"] if e.get("tier") == "monster"]


def allowed(n):
    """pp_save_flag_allowed, flag name shapes only (no scene_ or trig_ names are used here)."""
    return (n in KNOWN or n.startswith(("trig_", "kill_", "nhs_", "dealt_", "corrupt_seen_", "wanted_kill_"))
            or (len(n) > 7 and n.endswith(("_killed", "_spared"))))


def save_roundtrip(flags):
    return {k: v for k, v in flags.items() if v and allowed(k)}


def gone(f, i):
    return f.get("kill_" + i) or f.get("dealt_" + i)


def evaluate(f):
    """pp_calm_evaluate: the latches, in the engine's order."""
    if all(gone(f, i) for i in MONSTERS):
        f["own_master_bolt"] = True
        f["all_encounters_killed"] = True
    percy_out = f.get("percy_killed") or f.get("kill_percy") or f.get("percy_spared") or f.get("percy_resolved")
    if f.get("all_encounters_killed") and percy_out:
        f["world_calm"] = True
    return f


def play(order, percy):
    f = {}
    steps = {"monsters": lambda: [f.__setitem__("kill_" + i, True) for i in MONSTERS],
             "percy": lambda: f.update({"percy_resolved": True, "percy_recruited": True, "own_percys_flintlock": True} if percy == "recruit"
                                       else {"percy_resolved": True, "percy_killed": True, "percy_dead": True, "own_percys_flintlock": True})}
    for step in order:
        steps[step]()
        evaluate(f)
    return f


def test_monsters_then_percy_and_percy_then_monsters_end_in_the_same_state_after_continue():
    for percy in ("recruit", "kill"):
        a = play(("monsters", "percy"), percy)
        b = play(("percy", "monsters"), percy)
        for f in (a, b):
            assert f["own_master_bolt"] and f["all_encounters_killed"] and f["world_calm"], (percy, f)
            reloaded = evaluate(save_roundtrip(f))
            for key in ("own_master_bolt", "all_encounters_killed", "world_calm", "percy_resolved"):
                assert reloaded.get(key), (percy, key)
        assert save_roundtrip(a) == save_roundtrip(b)


def test_every_flag_the_battle_and_latches_write_survives_a_write_and_a_load():
    names = {"dealt_" + i for i in MONSTERS} | {"kill_" + e["id"] for e in DATA["enc"]["encounters"]} | {"corrupt_seen_1", "corrupt_seen_3"}
    names |= {"wanted_kill_%d" % b for b in (1, 2, 4, 8, 16, 32, 64)} | {"ped_landlord_spared", "police_riot_spared", "mollie_dunn_spared"}
    names |= {"nhs_mollie_dunn", "percy_dead", "own_master_bolt", "all_encounters_killed", "world_calm"}
    lost = sorted(n for n in names if not allowed(n))
    assert lost == []


def test_the_credits_save_latches_the_calm_first_and_the_save_filter_has_the_shapes():
    src = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8-sig")
    body = src[src.index("function pp_flow_credits_start"):]
    assert body.index("pp_calm_evaluate()") < body.index("pp_save_write(")
    save = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
    for shape in ('"dealt_"', '"corrupt_seen_"', '"wanted_kill_"', '"_spared"', '"kill_"', '"nhs_"'):
        assert shape in save, shape
