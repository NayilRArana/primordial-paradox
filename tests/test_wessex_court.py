"""The Wessex Lane courtyard: the S1 approach map, its sheet, and the door that leads to the room (card PP-INTRO).

The approach is drawn by one tool (tools/make_wessex_court.py) and described by three files that can drift apart:
the sheet's own manifest, data/tile_classes_wessex_court.json, and the GML rows the game reads. These tests pin all
three to each other and to the map row, then pin the two things a player would notice if they broke: that the walk
from the pavement to the door is possible, and that the game opens on this map and not somewhere else.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import make_wessex_court as court  # noqa: E402  the generator is the source of truth for the layout

TABLE_GML = os.path.join(ROOT, "game", "scripts", "pp_map_tile", "pp_map_tile.gml")
MAP_GML = os.path.join(ROOT, "game", "scripts", "pp_map", "pp_map.gml")
CONFIG_GML = os.path.join(ROOT, "game", "scripts", "pp_config", "pp_config.gml")
CLASSES = os.path.join(ROOT, "data", "tile_classes_wessex_court.json")
MAPS = os.path.join(ROOT, "data", "maps", "all.json")
SCENES = os.path.join(ROOT, "data", "scenes", "all.json")
DIALOGUE = os.path.join(ROOT, "data", "dialogue", "all.json")
NES = os.path.join(ROOT, "data", "nes_palette.json")
SHEET = os.path.join(ROOT, "game", "sprites_src", "env", "halls", "wessex_court_tiles.png")
SIDECAR = os.path.join(ROOT, "game", "sprites_src", "env", "halls", "wessex_court_tiles.json")
HALLS = os.path.join(ROOT, "game", "sprites_src", "env", "halls", "halls_tiles.json")
LAYOUT = os.path.join(ROOT, "tools", "wessex_court_layout.txt")
PLANES = {"PP_TILE_PLANE_GROUND": "ground", "PP_TILE_PLANE_PROPS": "props", "PP_TILE_PLANE_ABOVE": "above"}
ROW = re.compile(r'\{\s*ch:\s*(?P<ch>"[^"]*")\s*,\s*gid:\s*(?P<gid>\d+)\s*,\s*plane:\s*(?P<plane>PP_TILE_PLANE_\w+)\s*,'
                 r'\s*group:\s*"(?P<group>[^"]*)"\s*,\s*under:\s*(?P<under>-?\d+)\s*\}')


def read(path):
    with io.open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def load(path):
    return json.loads(read(path))


def code(path):
    return "\n".join(line.split("//")[0] for line in read(path).splitlines())


def rows_in(path, function):
    source = code(path)
    start = source.find("function %s(" % function)
    assert start >= 0, "%s is gone" % function
    end = source.find("}", source.find("];", start))
    return [{"ch": m.group("ch").strip('"'), "gid": int(m.group("gid")),
             "plane": PLANES[m.group("plane")], "group": m.group("group"), "under": int(m.group("under"))}
            for m in ROW.finditer(source[start:end])]


def room(map_id):
    return [m for m in load(MAPS)["maps"] if m["id"] == map_id][0]


def scene(scene_id):
    return [s for s in load(SCENES)["scenes"] if s["id"] == scene_id][0]


def line(scene_id):
    return [d for d in load(DIALOGUE)["dialogue"] if d["id"] == scene_id]


def frame():
    layout = court.load_layout()
    painted = court.paint_frame(layout)
    return layout, painted


def built():
    layout, painted = frame()
    colours = court.verify_cells(painted)
    tiles, grid, _order = court.cut(painted)
    under = {}
    for index, (glyph, _variant, _g) in enumerate(tiles):
        if glyph == "." and "court" not in under:
            under["court"] = index
    return layout, tiles, grid, colours, under


# --- the sheet ----------------------------------------------------------------------------------------------------

def test_the_sheet_is_the_size_its_manifest_claims():
    doc, classes = load(SIDECAR), load(CLASSES)
    image, cols, rows = court.sheet_image(built()[1])
    width, height = image.size
    assert doc["columns"] == classes["columns"] == 16 == cols
    assert doc["frames"] == doc["tilecount"] == len(classes["classes"]) == len(built()[1])
    assert (doc["imagewidth"], doc["imageheight"]) == (width, height) == (cols * 16, rows * 16)


def test_every_pixel_is_a_2c02_output_and_the_screen_stays_under_25():
    nes = set(c.upper() for c in load(NES)["colours"])
    image, _cols, _rows = court.sheet_image(built()[1])
    image = image.convert("RGBA")
    seen = set()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            if a == 0:
                continue
            hexed = "#%02x%02x%02x" % (r, g, b)
            assert hexed.upper() in nes, "%s is not a 2C02 output" % hexed
            seen.add(hexed.upper())
    assert len(seen) <= 25, "the sheet spends %d colours" % len(seen)
    assert seen == set(("#%02x%02x%02x" % court.NES_CACHE[e]).upper() for e in load(SIDECAR)["role_entries"].values())


def test_a_tile_spends_three_colours_besides_the_backdrop():
    for _glyph, name, grid in [(t[0], t[1], t[2]) for t in built()[1]]:
        colours = {c for row in grid for c in row if c and c != "ink"}
        assert len(colours) <= 3, "tile %s spends %d" % (name, len(colours))


# --- the map row --------------------------------------------------------------------------------------------------

def test_the_map_row_is_the_layout():
    layout, tiles, grid, _colours, under = built()
    row = room(court.MAP_ID)
    assert (row["width"], row["height"]) == (court.W, court.H)
    assert row["tiles"] == grid
    assert row["tileset"] == court.SHEET_NAME
    assert row["room_palette"] == court.ROOM_PALETTE
    # The collision grid is the glyph table's solid column, one character per cell.
    for y, cells in enumerate(layout):
        assert row["collision"][y] == "".join("1" if court.GLYPHS[g][1] else "0" for g in cells)


def test_the_legend_and_the_classes_cover_every_character_the_map_uses():
    _layout, tiles, grid, _colours, _under = built()
    classes = load(CLASSES)["classes"]
    row = room(court.MAP_ID)
    used = set("".join(grid))
    # ART-OSM-CARPARK: the sheet also carries the car park's appended tiles, which this room never uses.
    extras = {court.CHARS[i] for i, (g, _v, _p) in enumerate(tiles) if g in court.EXTRA_GLYPHS}
    assert used | extras == set(classes) == set(row["tile_legend"])
    assert not (used & extras)
    for y, cells in enumerate(grid):
        for x, ch in enumerate(cells):
            assert row["collision"][y][x] == ("1" if classes[ch]["solid"] else "0")


def test_the_class_file_is_the_sheet_the_map_row_names():
    _layout, tiles, _grid, _colours, _under = built()
    doc = load(CLASSES)
    assert doc["sheet"] == "assets/tiles/wessex_court/wessex_court_tiles.png"
    assert os.path.exists(os.path.join(ROOT, doc["sheet"]))
    assert doc["name"] == court.SHEET_NAME.replace("_tiles", "")
    assert load(SIDECAR)["name"] == court.SHEET_NAME
    for ch, cls in doc["classes"].items():
        glyph, variant, _g = tiles[cls["index"]]
        name, solid, legend, plane, under_kind = court.GLYPHS[glyph]
        assert cls["name"] == "%s_%d" % (name, variant)
        assert cls["solid"] is solid and cls["walkable"] is (not solid)
        assert cls["plane"] == plane
        assert cls["trigger"] is (glyph == "D")
        assert cls["under"] == -1, "an opaque tile needs no under gid"
        assert cls["base"] == (court.GLYPHS[under_kind][0] if under_kind else "")


def test_the_gml_rows_are_the_class_file():
    _layout, tiles, _grid, _colours, under = built()
    rows = rows_in(TABLE_GML, "pp_map_tile_rows_wessex_court")
    classes = load(CLASSES)["classes"]
    assert len(rows) == len(classes) == len(tiles)
    for row in rows:
        cls = classes[row["ch"]]
        assert row["gid"] == cls["index"]
        assert row["plane"] == cls["plane"]
        assert row["under"] == cls["under"]
    # An above plane tile is drawn after the hero, so it has to be opaque and paint its own ground: a transparent one
    # would put the black backdrop over him, and a paving under a tree on grass is a pale square on the lawn.
    for row, cls in ((r, classes[r["ch"]]) for r in rows):
        assert row["under"] == -1
        if row["plane"] == "above":
            assert cls["base"], "%s is above the hero with no ground of its own" % cls["name"]
            grid = tiles[cls["index"]][2]
            assert all(c is not None for line in grid for c in line)


def test_the_room_rows_are_the_halls_manifest():
    manifest = load(HALLS)
    rows = rows_in(TABLE_GML, "pp_map_tile_rows_halls")
    assert len(rows) == len(manifest["tiles"]) == manifest["frames"]
    for row, tile in zip(rows, manifest["tiles"]):
        assert row["ch"] == tile["character"]
        assert row["gid"] == tile["index"]
        assert row["plane"] == "ground" and row["under"] == -1


def test_the_two_sets_reach_the_draw():
    table, mapper = code(TABLE_GML), code(MAP_GML)
    for set_name, sheet, columns in (("PP_TILE_SET_WESSEX_COURT", "wessex_court_tiles", "PP_TILE_COLUMNS_WESSEX_COURT"),
                                     ("PP_TILE_SET_HALLS", "halls_tiles", "PP_TILE_COLUMNS_HALLS")):
        assert '#macro %s "' % set_name in table, "%s is not declared" % set_name
        assert '#macro PP_TILE_SHEET_%s "%s"' % (sheet.split("_tiles")[0].upper(), sheet) in table
        assert ("if (_set == %s) return %s;" % (set_name, columns)) in table
    assert "if (_set == PP_TILE_SET_WESSEX_COURT) _rows = pp_map_tile_rows_wessex_court();" in table
    assert "if (_set == PP_TILE_SET_HALLS) _rows = pp_map_tile_rows_halls();" in table
    assert "if (_map.tileset == PP_TILE_SHEET_WESSEX_COURT) return PP_TILE_SET_WESSEX_COURT;" in mapper
    assert "if (_map.tileset == PP_TILE_SHEET_HALLS) return PP_TILE_SET_HALLS;" in mapper


def test_the_palette_entries_are_the_colours_the_sheet_spends():
    palette = load(os.path.join(ROOT, "data", "room_palettes.json"))
    sets = [s for s in palette["sets"] if s["id"] == court.ROOM_PALETTE]
    assert len(sets) == 1
    roles = sets[0]["roles"]
    # Card PP-CUTSCENE-REAL (t_83c3840b): `text` is declared by the set but is not a sheet colour, because the car
    # park in the same set draws a dialogue box and the courtyard paints no words. The indices still have to match
    # the sheet exactly, so the comparison is over the roles the generator's own table can name, and the extra role
    # is proved against the runtime master instead.
    entries = sorted({court.ROLE[r] for r in roles if r in court.ROLE})
    assert entries == room(court.MAP_ID)["palette_indices"]
    assert len(entries) <= 16
    assert "text" in roles, "the car park in this set draws dialogue, so the set must declare text"
    master = load(os.path.join(ROOT, "data", "palette.json"))["roles"]
    assert "text" in master, "the set declares text, so the master palette must name it"


# --- the walk -----------------------------------------------------------------------------------------------------

def test_the_walk_from_the_pavement_reaches_the_door():
    row = room(court.MAP_ID)
    col, (w, h) = row["collision"], (row["width"], row["height"])
    start = (row["spawns"]["start"]["x"], row["spawns"]["start"]["y"])
    assert col[start[1]][start[0]] == "0", "the spawn is inside a wall"
    seen, queue = {start}, deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and col[ny][nx] == "0" and (nx, ny) not in seen:
                seen.add((nx, ny))
                queue.append((nx, ny))
    door = [(t["x"], t["y"]) for t in row["triggers"] if t["kind"] == "map"]
    assert len(door) == 1
    assert door[0] in seen, "the door cannot be walked to from the spawn"
    spawn = row["spawns"]["from_room"]
    assert (spawn["x"], spawn["y"]) in seen
    walkable = sum(r.count("0") for r in col)
    assert len(seen) == walkable, "%d walkable tiles cannot be reached" % (walkable - len(seen))


def test_the_door_and_the_room_are_wired_both_ways():
    court_row, hall = room(court.MAP_ID), room("wessex_lane_montefiore")
    door = [t for t in court_row["triggers"] if t["kind"] == "map"][0]
    assert door["id"] == "wessex_lane_montefiore"
    assert door["spawn"] in hall["spawns"]
    back = [t for t in hall["triggers"] if t["kind"] == "map"]
    assert len(back) == 1
    assert back[0]["id"] == court.MAP_ID and back[0]["spawn"] in court_row["spawns"]
    # The way out of the room is a walkable tile the hero can stand on.
    assert hall["collision"][back[0]["y"]][back[0]["x"]] == "0"
    spawn = hall["spawns"]["from_court"]
    assert hall["collision"][spawn["y"]][spawn["x"]] == "0"


def test_the_run_opens_in_the_courtyard():
    config = read(CONFIG_GML)
    assert '#macro PP_NEW_GAME_MAP "%s"' % court.MAP_ID in config
    assert '#macro PP_NEW_GAME_SCENE "s1_approach"' in config
    assert "scene: PP_NEW_GAME_SCENE" in read(os.path.join(ROOT, "game", "scripts", "pp_save", "pp_save.gml")), \
        "the new game request does not name the approach scene"
    approach = scene("s1_approach")
    assert approach["map"] == court.MAP_ID
    start = approach["start"]
    assert room(court.MAP_ID)["collision"][start["y"]][start["x"]] == "0"


def test_the_approach_says_what_it_means_and_no_more():
    """The run opens on the scene in pp_config, it says the approach boxes in order, and every line fits the box. The
    three beats are the card's three beats: approach, courtyard on the walk onto the lawn, room inside 4.12."""
    approach = scene("s1_approach")
    assert approach["map"] == court.MAP_ID
    said = [c["id"] for c in approach["commands"] if c["cmd"] == "say"]
    assert said, "the opening scene says nothing"
    assert said[0].startswith("s1_approach_lines_")
    for dialogue_id in said:
        rows = line(dialogue_id)
        assert len(rows) == 1, dialogue_id
        pages = rows[0]["pages"]
        assert 1 <= len(pages) <= 3, dialogue_id
        for page in pages:
            assert 1 <= len(page["lines"]) <= 3, "%s page holds %d lines" % (dialogue_id, len(page["lines"]))
            for text in page["lines"]:
                assert len(text) <= 28, "%r is %d characters" % (text, len(text))

    # The other two beats hang off walk-over triggers, so neither needs a debug key.
    court_triggers = [t for t in room(court.MAP_ID)["triggers"] if t["kind"] == "scene"]
    assert [t["id"] for t in court_triggers] == ["s1_courtyard_play"]
    assert scene("s1_courtyard_play")["map"] == court.MAP_ID
    room_triggers = [t for t in room("wessex_lane_montefiore")["triggers"] if t["kind"] == "scene"]
    assert [t["id"] for t in room_triggers] == ["s1_room_play"]
    assert scene("s1_room_play")["map"] == "wessex_lane_montefiore"

    boxes = sum(1 for name in ("s1_approach", "s1_courtyard_play", "s1_room_play")
                for command in scene(name)["commands"] if command["cmd"] == "say")
    assert boxes >= 3, "each beat says at least one box, got %d" % boxes


def test_the_room_is_reachable_and_the_move_in_stays_a_draft():
    """The courtyard's door leads into the room and the room leads back out. The room plays this card's own beat
    (s1_room_play); the authored S1 move-in still stays a draft, because PP-SCENES-WIRE owns that merge and
    tests/test_scenes_s1_s3.py exists to catch a draft compiled early."""
    hall = room("wessex_lane_montefiore")
    doors = [t for t in hall["triggers"] if t["kind"] == "map"]
    assert [(t["id"], t["spawn"]) for t in doors] == [(court.MAP_ID, "from_room")]
    assert scene("s1_approach")["map"] == court.MAP_ID
    assert not [s for s in load(SCENES)["scenes"] if s["id"] == "s1_move_in"]
    live = {row["id"] for row in load(DIALOGUE)["dialogue"]}
    for draft in ("s1_arrival", "s1_improvement", "s1_knife", "s1_departure"):
        assert draft not in live, "%s is the authored draft, not this card's" % draft


def test_the_generators_are_current():
    """Both writers are run in this process, not through a second interpreter: the gate's pytest is not the project's
    venv, and a subprocess there is a different python with a different import path."""
    import make_wessex_court
    import wire_s1_approach

    for module in (make_wessex_court, wire_s1_approach):
        out = io.StringIO()
        saved = sys.argv
        sys.argv = [module.__name__, "--check"]
        try:
            with contextlib.redirect_stdout(out):
                code = module.main()
        finally:
            sys.argv = saved
        assert code == 0, out.getvalue()
        assert "current" in out.getvalue()
