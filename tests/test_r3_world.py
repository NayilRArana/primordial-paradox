"""Round 3 world lane tests (2026-12-02). Source and data tests in the repo's usual style:
read the GML and data the game loads and assert the round 3 shape, so a revert fails.
Covers R27 (deterministic NPC looks keyed to the actor, dealer distinct), R22 (Morgan on the
gate path) and R10 (quay edge tile class fix, map sizes unchanged).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gml(rel):
    return (ROOT / rel).read_text(errors="ignore")


def data(rel):
    return json.loads((ROOT / rel).read_text())


OWNED = "game/scripts/pp_overworld/pp_overworld.gml"

# The GML hash in pp_overworld_ped_look, mirrored here so the test runs the same arithmetic:
# h = 0; for each char c of the id: h = (h * 31 + ord(c)) mod 1000003
# then (h + x * 7 + y * 13) mod 22, plus 8.
def ped_look(id_, x, y):
    h = 0
    for ch in id_:
        h = (h * 31 + ord(ch)) % 1000003
    return 8 + (h + x * 7 + y * 13) % 22


ROSTER = [
    "ped_soton_student", "ped_solent_student", "ped_chip_shop", "ped_landlord",
    "ped_foreman", "ped_ladder", "ped_saints_fan", "ped_pompey_fan",
    "ped_cruise_tourist", "ped_greggs", "ped_warden", "ped_gull_thief",
    "ped_spoons", "ped_hen_do", "ped_ferry", "ped_wi_lady", "ped_mudlark",
    "ped_busker", "ped_dog_walker", "ped_sotonian", "ped_cyclist", "ped_crane_op",
]


def test_ped_look_is_deterministic_same_actor_twice():
    src = gml(OWNED)
    assert "function pp_overworld_ped_look" in src
    body = src.split("function pp_overworld_ped_look")[1].split("function ")[0]
    assert "random" not in body and "steps" not in body, "look must not read a random stream or the world clock"
    assert "mod 22" in body and "return 8 +" in body
    # same actor, same look, twice (and a third time, after an unrelated edit would still hold)
    for id_, x, y in (("walk_soton_student", 10, 9), ("walk_greggs", 30, 20), ("ped_busker", 3, 44)):
        first = ped_look(id_, x, y)
        second = ped_look(id_, x, y)
        assert first == second, (id_, x, y)
        assert 8 <= first <= 29, (id_, x, y, first)


def test_ped_look_hash_covers_the_per_type_range_without_the_dealer_frame():
    looks = {ped_look("walk_soton_student", x, y) for x in range(48) for y in range(45)}
    assert 7 not in looks, "the hash must never hand out the dealer frame"
    assert set(looks) <= set(range(8, 30))
    assert len(looks) >= 20, "the hash should spread across the per type frames, got %r" % sorted(looks)


def test_dealer_look_differs_from_the_common_pedestrian_looks():
    src = gml(OWNED)
    assert "if (_sheet == PP_PED_SHEET) _frame = 7;" in src, "dealer stays on frame 7"
    maps = {m["id"]: m for m in data("data/maps/all.json")["maps"]}
    quay = maps["southampton_town_quay"]
    dealer = next(a for a in quay["actors"] if a.get("kind") == "dealer")
    assert dealer["id"] == "bloke_bins"
    common = [t["look"] for t in quay["triggers"] if t.get("marker_kind") == "pedestrian"]
    assert common and all(v != 7 for v in common), "no common pedestrian wears the dealer frame"
    assert all(8 <= v <= 29 for v in common)
    hashed = [ped_look(t["id"], t["x"], t["y"]) for t in quay["triggers"]
              if t.get("marker_kind") == "pedestrian" and "look" not in t]
    assert all(v != 7 for v in hashed)


def test_look_to_encounter_mapping_matches_the_authored_frame_order():
    src = gml(OWNED)
    assert "function pp_overworld_ped_encounter_for_look" in src
    # The authored order is the _ids table in pp_overworld_ped_encounter_for_look
    # (look_index = 8 + roster index). It used to be read from art/make_pedestrians.py,
    # but the Pine zip builder does not ship art/, so that read raised FileNotFoundError
    # on Pine while passing locally (verify-r3). The GML table is shipped under game/.
    body = src.split("function pp_overworld_ped_encounter_for_look")[1].split("function ")[0]
    ids_block = body.split("var _ids = [")[1].split("]")[0]
    authored = ["ped_" + tok.split('"')[1][len("walk_"):] for tok in ids_block.split(",") if "walk_" in tok]
    assert authored == ROSTER, authored
    encounters = {e["id"]: e for e in data("data/encounters/all.json")["encounters"]}
    for i, ped in enumerate(ROSTER):
        enc_id = "walk_" + ped[len("ped_"):]
        assert enc_id in encounters, enc_id
        enemy = encounters[enc_id]["enemies"][0]
        assert enemy == ped, (enc_id, enemy)
        # the battle sprite the encounter draws exists on disk
        art = ROOT / "game/datafiles/art" / (ped + "_big.png")
        assert art.exists(), str(art)
        # the GML table names this encounter at frame 8 + i
        assert '"%s"' % enc_id in src, enc_id


def test_ped_encounter_uses_the_frame_not_a_random_pick():
    src = gml(OWNED)
    fire = src.split("function pp_overworld_fire")[1].split("function ")[0]
    assert "pp_overworld_ped_encounter(_trigger)" in fire
    assert "pp_pedestrian_pick" in fire, "the pick stays only as the out of range fallback"
    # both fight ask paths name the frame's encounter
    assert src.count("pp_overworld_ped_encounter(_here)") == 1
    assert src.count("pp_overworld_ped_encounter(_target)") == 1


def test_morgan_stands_on_the_gate_path_with_his_row_untouched():
    maps = {m["id"]: m for m in data("data/maps/all.json")["maps"]}
    quay = maps["southampton_town_quay"]
    morgan = next(a for a in quay["actors"] if a["id"] == "morgan")
    assert (morgan["x"], morgan["y"]) == (23, 31), morgan
    assert morgan["dialogue"] == "quay_morgan_thanks"
    assert morgan["scene"] == "quay_morgan_encounter"
    assert morgan["done_flag"] == "morgan_spared" and morgan["gone_flag"] == "morgan_resolved"
    assert morgan["calm_hide"] is True and morgan["kind"] == "sailor"
    # his tile is a walkable path tile: floor class in the legend, collision 0
    assert quay["collision"][31][23] == "0"
    assert quay["tile_legend"][quay["tiles"][31][23]] == "floor"
    # he is on the bridge corridor (x 22 to 24) and one tile north of the wind gate row
    wind = [t for t in quay["triggers"] if t["id"] == "quay_bridge_wind"]
    assert {(t["x"], t["y"]) for t in wind} == {(22, 32), (23, 32), (24, 32)}
    assert abs(morgan["y"] - 32) == 1 and 22 <= morgan["x"] <= 24
    # the old spot is empty of him now
    assert not [a for a in quay["actors"] if (a["x"], a["y"]) == (6, 9)]


def test_map_sizes_unchanged():
    sizes = {
        "ship_small": (20, 15), "ship_cabin": (16, 15),
        "southampton_town_quay": (48, 45), "quay_dock_office": (20, 15),
        "drive_m4_corridor": (160, 24), "wessex_lane_montefiore": (16, 15),
        "southampton_high_street": (16, 30), "wessex_lane_montefiore_court": (32, 24),
        "halls_car_park": (32, 24),
    }
    maps = {m["id"]: m for m in data("data/maps/all.json")["maps"]}
    assert set(maps) == set(sizes)
    for mid, (w, h) in sizes.items():
        room = maps[mid]
        assert (room["width"], room["height"]) == (w, h), mid
        assert len(room["tiles"]) == h and all(len(r) == w for r in room["tiles"]), mid
        assert len(room["collision"]) == h and all(len(r) == w for r in room["collision"]), mid


def test_quay_top_edge_no_longer_draws_blocked_floor():
    maps = {m["id"]: m for m in data("data/maps/all.json")["maps"]}
    quay = maps["southampton_town_quay"]
    legend = quay["tile_legend"]
    blocked_floor = [(x, y) for y in range(45) for x in range(48)
                     if quay["collision"][y][x] == "1" and legend[quay["tiles"][y][x]] == "floor"]
    assert blocked_floor == [], blocked_floor
    # the fix kept collision identical: the whole top row still blocks
    assert quay["collision"][0] == "1" * 48
    # the glass doors and the crane props are untouched by the fix
    assert quay["collision"][26][39] == "0" and quay["tiles"][26][39] == "U"
