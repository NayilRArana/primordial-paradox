"""Bug fix 2026-12-12: a save made after the Percy fight (kill or spare) must load, not read DAMAGED.

Cause: the Percy ending scenes put the walker on another map and the scene runner sets world.spawn_name to "". The
snapshot wrote that "" and pp_save_validate refuses a spawn the map does not have. pp_save_spawn_name now always names
a real spawn. No em dash or en dash in this file.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAVE = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
SCENE = (ROOT / "game/scripts/pp_scene/pp_scene.gml").read_text(encoding="utf-8-sig")
MAPS = json.loads((ROOT / "data/maps/all.json").read_text(encoding="utf-8-sig"))["maps"]


def spawn_name(spawns, name):
    """Python mirror of pp_save_spawn_name."""
    if isinstance(name, str) and name in spawns:
        return name
    if "start" in spawns:
        return "start"
    return next(iter(spawns), "")


def test_scene_map_change_leaves_an_empty_spawn_name_and_the_snapshot_repairs_it():
    assert '_world.spawn_name = "";' in SCENE
    assert "spawn: pp_save_spawn_name(_w)," in SAVE
    assert "spawn: _w.spawn_name," not in SAVE


def test_every_map_yields_a_spawn_the_validator_accepts_for_an_empty_name():
    for m in MAPS:
        for name in ("", "gone", None, "start"):
            got = spawn_name(m["spawns"], name)
            assert got in m["spawns"], (m["id"], name, got)


def test_kill_and_spare_endings_place_the_walker_on_real_maps():
    scenes = json.loads((ROOT / "data/scenes/all.json").read_text(encoding="utf-8-sig"))["scenes"]
    ids = {m["id"] for m in MAPS}
    for sid in ("quay_percy_kill", "quay_percy_spare"):
        row = next(s for s in scenes if s["id"] == sid)
        assert row["map"] in ids
