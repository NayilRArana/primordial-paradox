"""Overworld presence of Percy and Morgan (Nayil laptop playtest, 2026-12-12).

Rule: Percy stands on the quay until the spare scene recruits him (percy_recruited); from then on, on a fresh play and when a
save with the flag loads, his map actor is not placed. Morgan is gone after ANY resolution (morgan_resolved, set by both the
kill and the spare) but still stands at his gate before it. While a scene runs nobody already placed is removed, so the
thanks and joining lines are not cut. This file holds a static check of the GML, a Python mirror of the rule, and a data check.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
MAPS = json.loads((ROOT / "data/maps/all.json").read_text(encoding="utf-8"))["maps"]
PARTY = json.loads((ROOT / "data/characters/party.json").read_text(encoding="utf-8"))
ENC = json.loads((ROOT / "data/encounters/all.json").read_text(encoding="utf-8"))
SCENES = {s["id"]: s for s in json.loads((ROOT / "data/scenes/all.json").read_text(encoding="utf-8"))["scenes"]}
FLAGS = set(json.loads((ROOT / "data/flags.json").read_text(encoding="utf-8"))["flags"])


def body(name):
    start = GML.index(f"function {name}")
    nxt = GML.find("\nfunction ", start + 1)
    return GML[start:nxt if nxt != -1 else len(GML)]


def actor(aid):
    quay = next(m for m in MAPS if m["id"] == "southampton_town_quay")
    return next(a for a in quay["actors"] if a["id"] == aid)


def placed(a, flags, scene_running=False, already_placed=True, roster=PARTY["roster"]):
    """Python mirror of pp_overworld_actor_new plus the scene guard in pp_overworld_actors_refresh."""
    gone = a.get("gone_flag", "")
    hidden = bool(gone) and gone in flags
    for row in roster:
        if str(row.get("actor", "")) == a["id"] and "recruit_flag" in row and row["recruit_flag"] in flags:
            hidden = True
    if hidden and scene_running and already_placed:
        return True  # a running scene does not take a placed actor away
    return not hidden


def test_gml_recruited_check_in_placement_and_scene_guard_in_refresh():
    new = body("pp_overworld_actor_new")
    assert "if (pp_party_actor_recruited(string(_a.id))) return undefined;" in new
    assert new.index("pp_party_actor_recruited") < new.index("gone_flag")
    refresh = body("pp_overworld_actors_refresh")
    assert re.search(r"is_undefined\(_live\) && _has && !pp_scene_running\(_world\.scene\)\) variable_struct_remove", refresh)
    # the scene loader uses the same door, so a load with the flag set places neither
    assert "pp_overworld_actor_new(_a)" in (ROOT / "game/scripts/pp_scene/pp_scene.gml").read_text(encoding="utf-8")


def test_no_party_follower_is_drawn_so_nothing_is_duplicated():
    for p in (ROOT / "game/scripts").rglob("*.gml"):
        assert "follower" not in p.read_text(encoding="utf-8").lower(), p


def test_percy_rule():
    percy = actor("percy")
    assert placed(percy, set())                                   # fresh, before the fight
    assert placed(percy, {"percy_spared"})                        # spared but not yet recruited: stays
    assert not placed(percy, {"percy_spared", "percy_recruited"}) # recruited, loaded from a save: gone
    assert not placed(percy, {"percy_resolved", "percy_recruited"}, scene_running=False)
    assert placed(percy, {"percy_recruited"}, scene_running=True) # the joining scene is not cut
    assert not placed(percy, {"percy_killed"})                    # killed: gone as before
    kill = SCENES["quay_percy_kill"]["commands"]
    assert not any(c.get("name") == "percy_recruited" for c in kill)


def test_morgan_rule():
    morgan = actor("morgan")
    assert morgan["gone_flag"] == "morgan_resolved"
    assert placed(morgan, set())                                   # the gate fight still reachable before resolution
    assert not placed(morgan, {"morgan_spared", "morgan_resolved"})  # the laptop save: spared
    assert not placed(morgan, {"morgan_killed", "morgan_resolved"})
    assert placed(morgan, {"morgan_resolved"}, scene_running=True)   # thanks scene finishes first
    assert "morgan_resolved" in ENC_MORGAN["flags_on_spare"] and "morgan_resolved" in ENC_MORGAN["flags_on_kill"]
    # before resolution the gate trigger and encounter exist, and the actor still carries its scene
    assert morgan["scene"] == "quay_morgan_encounter" and morgan["done_flag"] == "morgan_spared"
    assert any(c.get("id") == "morgan_gate" for c in SCENES["quay_morgan_encounter"]["commands"])


def test_flags_exist():
    for f in ("morgan_resolved", "morgan_spared", "morgan_killed", "percy_recruited"):
        assert f in FLAGS


def _find(obj):
    if isinstance(obj, dict):
        if obj.get("id") == "morgan_gate":
            yield obj
        for v in obj.values():
            yield from _find(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _find(v)


ENC_MORGAN = next(e for e in _find(ENC) if "flags_on_spare" in e)
