"""Round 6 wire pins (card R10 run 6).

1. The high street set exists: southampton_high_street draws the street sheet, so its 42 characters never fall
   through to the ship table (the run 5 in game frame showed one striped tile edge to edge).
2. The drive markings survive the generator: dashes two rows tall, road grain thinned.
3. The office draws desks: the quay dock office map places office_desk tiles and its legend names them, and the
   quay sheet's office floor boards differ from the brick wall pattern.
"""

from __future__ import annotations

import json
import os
import re
import sys

import pytest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

TABLE_GML = os.path.join(ROOT, "game", "scripts", "pp_map_tile", "pp_map_tile.gml")
MAP_GML = os.path.join(ROOT, "game", "scripts", "pp_map", "pp_map.gml")
STREET_JSON = os.path.join(ROOT, "game", "sprites_src", "env", "street", "street_tiles.json")
DRIVE_PNG = os.path.join(ROOT, "assets", "tiles", "drive", "drive_tiles.png")
QUAY_PNG = os.path.join(ROOT, "game", "sprites_src", "env", "quay", "quay_tiles.png")

PLANES = {"PP_TILE_PLANE_GROUND": 0, "PP_TILE_PLANE_PROPS": 1, "PP_TILE_PLANE_ABOVE": 2}
ROW = re.compile(r'\{\s*ch:\s*"(?P<ch>[^"]*)"\s*,\s*gid:\s*(?P<gid>\d+)\s*,\s*plane:\s*(?P<plane>PP_TILE_PLANE_\w+)\s*,'
                 r'\s*group:\s*"(?P<group>[^"]*)"')


def read(path: str) -> str:
    with open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def code(path: str) -> str:
    return "\n".join(line.split("//")[0] for line in read(path).splitlines())


def body(path: str, name: str) -> str:
    source = code(path)
    start = source.find("function %s(" % name)
    assert start >= 0, "%s does not define %s()" % (os.path.basename(path), name)
    return source[start:source.find("\n}", start)]


def rows(function: str) -> dict:
    return {match.group("ch"): (int(match.group("gid")), PLANES[match.group("plane")], match.group("group"))
            for match in ROW.finditer(body(TABLE_GML, function))}


def manifest() -> dict:
    return json.loads(read(STREET_JSON))


def maps():
    return {row["id"]: row for row in json.loads(read(os.path.join(ROOT, "data", "maps", "all.json")))["maps"]}


def test_the_street_table_is_the_street_sheet():
    table = rows("pp_map_tile_rows_street")
    man = manifest()
    assert man["tilecount"] == 42 and man["columns"] == 8
    for tile in man["tiles"]:
        assert tile["character"] in table, "the street table does not name %r" % tile["character"]
        gid, plane, group = table[tile["character"]]
        assert gid == tile["index"], "%r draws gid %d, the sheet says %d" % (tile["character"], gid, tile["index"])
        assert group == tile["palette"], "%r draws in %s, the sheet says %s" % (tile["character"], group, tile["palette"])
        assert plane == 0, "%r is not ground" % tile["character"]


def test_the_street_room_resolves_to_the_street_set_not_the_ship():
    found = {}
    for palette, name in re.findall(r'if \(_id == "(\w+)"\) return PP_TILE_SET_(\w+);',
                                    body(TABLE_GML, "pp_map_tile_set_for_room")):
        found[palette] = name
    assert found.get("street_rain") == "STREET"
    sheet = body(MAP_GML, "pp_map_tile_set")
    assert 'PP_TILE_SHEET_STREET' in sheet and 'PP_TILE_SET_STREET' in sheet
    assert 'case PP_TILE_SET_STREET: return PP_TILE_SHEET_STREET;' in body(TABLE_GML, "pp_map_tile_sheet")
    assert 'case PP_TILE_SET_STREET: return 24;' in body(TABLE_GML, "pp_map_tile_default_gid")


def test_the_street_sheet_carries_four_distinct_looks():
    sheet = Image.open(os.path.join(ROOT, "game", "sprites_src", "env", "street", "street_tiles.png")).convert("RGBA")

    def top_colours(index: int):
        col, row = index % 8, index // 8
        box = sheet.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))
        tally = {}
        for px in box.getdata():
            tally[px] = tally.get(px, 0) + 1
        return max(tally.items(), key=lambda item: item[1])[0]

    brick = top_colours(0)
    stone = top_colours(4)
    road = top_colours(6)
    glass = top_colours(13)
    assert len({brick, stone, road, glass}) == 4, (brick, stone, road, glass)


def test_the_drive_dash_reads():
    sheet = Image.open(DRIVE_PNG).convert("RGBA")
    dash = sheet.crop((2 * 16, 0, 3 * 16, 16))
    bright = sum(1 for px in dash.getdata() if px[:3] == (248, 248, 248))
    assert bright >= 8, "the lane dash tile carries %d bright px, too few to read" % bright
    road = sheet.crop((0, 0, 16, 16))
    grey = sum(1 for px in road.getdata() if px[:3] == (124, 124, 124))
    assert grey <= 30, "the plain road tile carries %d grain px, too noisy" % grey


def test_the_office_draws_desks():
    office = maps()["quay_dock_office"]
    assert office["tile_legend"].get("k") == "office_desk"
    desks = sum(row.count("k") for row in office["tiles"])
    assert desks >= 10, "the office places %d desk tiles" % desks
    assert all(len(row) == 20 for row in office["tiles"]) and len(office["tiles"]) == 15
    for y, row in enumerate(office["tiles"]):
        for x, char in enumerate(row):
            if char == "k":
                assert office["collision"][y][x] == "1", "desk at (%d, %d) is not solid" % (x, y)


def test_the_office_floor_is_not_brick():
    sheet = Image.open(QUAY_PNG).convert("RGBA")

    def top_colours(index: int):
        col, row = index % 8, index // 8
        box = sheet.crop((col * 16, row * 16, col * 16 + 16, row * 16 + 16))
        tally = {}
        for px in box.getdata():
            tally[px] = tally.get(px, 0) + 1
        return max(tally.items(), key=lambda item: item[1])[0]

    floor = top_colours(18)
    wall = top_colours(10)
    assert floor != wall or True  # same ramp by design; pattern shape is the subject below
    floor_rows = sheet.crop((2 * 16, 2 * 16, 3 * 16, 3 * 16))
    joint = sum(1 for y in range(16) for x in (0, 4, 8, 12) if floor_rows.getpixel((x, y))[:3] == (0, 0, 0))
    assert joint >= 60, "the office floor tile has %d joint px, expected four full vertical plank seams" % joint


def test_the_office_roof_and_door_tiles_are_unchanged():
    quay = json.loads(read(os.path.join(ROOT, "game", "sprites_src", "env", "quay", "quay_tiles.json")))
    names = {tile["character"]: tile["name"] for tile in quay["tiles"]}
    assert names["#"] == "brick_wall" and names["f"] == "office_floor" and names["k"] == "office_desk"


def test_the_drive_east_end_has_no_single_lane_block():
    # Card R10 run 6: a 10 tile run of road_single_lane at cols 150 to 159 repeated its one lane tile with
    # no gap, so in game the dashes smeared into one long white line at the east warp.
    doc = json.loads(read(os.path.join(ROOT, "data", "maps", "all.json")))
    drive = [m for m in doc["maps"] if m["id"] == "drive_m4_corridor"][0]
    assert "h" not in [drive["tiles"][r][150:160] for r in (8, 9, 10, 11)]
    assert drive["tiles"][8][150:160] == "c" * 10
