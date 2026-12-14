"""Phase P item 5 (2026-12-13, Nayil): Zander clipped into grates, plaques and trees. The feet box (10x8 at the bottom of the 16 px figure)
let the upper body walk into solid decor. pp_world_blocked now also keeps the body box (x 2 to 13, y 2 to 7) out of decor tiles
(pp_map_decor). This mirrors both rules over the real map data and sweeps every hero pixel position around every decor tile."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPS = json.loads((ROOT / "data/maps/all.json").read_text(encoding="utf-8"))["maps"]
T = 16
FEET = (3, 8, 12, 15)      # x1, y1, x2, y2 inside the figure: (16 - 10) / 2 .. +9, rows 8..15 (PP_HERO_FEET_W 10, PP_HERO_FEET_H 8)
BODY = (2, 2, 13, 7)       # PP_BODY_X1, Y1, X2, Y2
DECOR_KINDS = {"prop", "grate", "hatch", "pipe", "crate", "plaque"}
SIGN_WORDS = ("plaque", "sign", "grate")


def coll(m, tx, ty):
    if tx < 0 or ty < 0 or tx >= m["width"] or ty >= m["height"]:
        return 1
    return int(m["collision"][ty][tx])


def is_decor(m, tx, ty):
    if coll(m, tx, ty) == 0:
        return False
    row = m["tiles"][ty]
    ch = row[tx] if tx < len(row) else "#"       # the game reads a missing tile char as the wall glyph
    if m["tile_legend"].get(ch, "wall") in DECOR_KINDS:
        return True
    return any(t["x"] == tx and t["y"] == ty and t["kind"] == "say" and any(w in t["id"] for w in SIGN_WORDS) for t in m["triggers"])


def tiles_of(px, py, box):
    x1, y1, x2, y2 = box
    return [(tx, ty) for ty in range((py + y1) // T, (py + y2) // T + 1) for tx in range((px + x1) // T, (px + x2) // T + 1)]


def blocked_feet_only(m, px, py):
    return any(coll(m, tx, ty) for tx, ty in tiles_of(px, py, FEET))


def blocked(m, px, py):
    return blocked_feet_only(m, px, py) or any(is_decor(m, tx, ty) for tx, ty in tiles_of(px, py, BODY))


def test_the_maps_have_decor_to_collide_with():
    quay = next(m for m in MAPS if m["id"] == "southampton_town_quay")
    n = sum(is_decor(quay, x, y) for y in range(quay["height"]) for x in range(quay["width"]))
    assert n > 100, n
    assert is_decor(quay, 31, 25), "the Berners-Lee plaque tile is decor"
    assert any(is_decor(m, x, y) for m in MAPS if m["id"] == "ship_small" for y in range(m["height"]) for x in range(m["width"])), "grates on the ship"


def test_no_reachable_hero_position_has_the_body_inside_decor_and_the_old_rule_did():
    old_overlaps = 0
    for m in MAPS:
        decor = [(x, y) for y in range(m["height"]) for x in range(m["width"]) if is_decor(m, x, y)]
        seen = set()
        for dx, dy in decor:
            for px in range(dx * T - 20, dx * T + T + 8):
                for py in range(dy * T - 20, dy * T + T + 8):
                    if (px, py) in seen:
                        continue
                    seen.add((px, py))
                    body_in_decor = any(is_decor(m, tx, ty) for tx, ty in tiles_of(px, py, BODY))
                    if not blocked(m, px, py):
                        assert not body_in_decor, (m["id"], px, py)
                    if body_in_decor and not blocked_feet_only(m, px, py):
                        old_overlaps += 1
    assert old_overlaps > 500, "the feet-only rule really did let the body into decor, so this test bites"


def test_aligned_standing_spots_stay_open_and_walkable_floor_is_untouched():
    """A hero standing exactly on any floor tile is never newly blocked (the body of an aligned figure is inside its own tile)."""
    for m in MAPS:
        for y in range(m["height"]):
            for x in range(m["width"]):
                if coll(m, x, y) == 0:
                    assert not blocked(m, x * T, y * T) or blocked_feet_only(m, x * T, y * T), (m["id"], x, y)


def test_gml_has_the_rule_and_the_constants():
    ow = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8-sig")
    body = ow[ow.index("function pp_world_blocked"):]
    body = body[:body.index("\n}\n")]
    assert "pp_map_decor(_world.map, _hx, _hy)" in body and "PP_BODY_X1" in body and "PP_BODY_Y2" in body
    cfg = (ROOT / "game/scripts/pp_config/pp_config.gml").read_text(encoding="utf-8-sig")
    for line in ("#macro PP_BODY_X1 2", "#macro PP_BODY_X2 13", "#macro PP_BODY_Y1 2", "#macro PP_BODY_Y2 7"):
        assert line in cfg
    mp = (ROOT / "game/scripts/pp_map/pp_map.gml").read_text(encoding="utf-8-sig")
    assert "function pp_map_decor" in mp and '"plaque"' in mp and '"grate"' in mp
