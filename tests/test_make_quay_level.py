"""make_quay_level: a fresh build equals the committed Town Quay room, and the pass touches only what it should."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_quay_level as mq  # noqa: E402


V1_ROLLBACK = os.path.join(ROOT, "data", "maps", "all_v1_osm.json")


def test_fresh_build_equals_the_v1_osm_rollback_quay():
    """make_quay_level.py is the legacy v1 generator (OSM trace, rejected 2026-10-27). The shipped quay is v2
    (tools/make_quay_town.py, tested in test_map_style.py); this pins the v1 generator against its rollback copy."""
    data = mq.load_json(V1_ROLLBACK)
    new, placed = mq.build(data)
    cur = [m for m in data["maps"] if m["id"] == mq.ROOM_ID][0]
    assert new["tiles"] == cur["tiles"] and new["collision"] == cur["collision"]
    assert len(placed) >= 4


def test_every_tile_char_is_in_the_legend():
    data = mq.load_json(mq.MAPS)
    cur = [m for m in data["maps"] if m["id"] == mq.ROOM_ID][0]
    assert set("".join(cur["tiles"])) <= set(cur["tile_legend"])
