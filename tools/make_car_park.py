#!/usr/bin/env python3
"""make_car_park.py: the intro's car park, the reception forecourt outside Montefiore Halls.

Card PP-CUTSCENE-REAL (t_83c3840b). B1, B2 and B3 happen in a car park beside the halls, so the intro needs a
room that reads as one in the same overworld style the rest of Primordial Paradox ships in. It is drawn with the
S1 sheet that already exists (`game/sprites_src/env/halls/wessex_court_tiles.png`, painted by
`tools/make_wessex_court.py`), so the tile scale and the 2C02 colour discipline are not a second set of decisions:
this tool paints the same 22 glyphs with the same painters, at the same 16 px tile.

Card t_16be17dc: the room has a palette set of its own, `halls_carpark_day`, and it is measured rather than copied.
The courtyard's set was spent on the courtyard's sheet colours, and a set can only carry sixteen names, so `text`
(the dialogue box) and `dim` (the door and hatch fallback) could not both fit beside fifteen of them. `dim` has to be
in every set, because `pp_map_kind_colour` draws the door fallback in it, so the sheet gave up `sea_4`: the pale glass
no glyph but the window reached. The sheet now spends fourteen colours, this room's cells paint fourteen of them, and
both sets hold fourteen sheet roles plus `text` and `dim`: sixteen names, exactly the cap. The two sets read the same
today, which is a measurement and not a copy: each is generated from its own room's drawing, so tomorrow's added glyph
moves the set of the room that paints it and leaves the other room's cap alone.

What this tool owns:

    tools/halls_car_park_layout.txt               the authored layout (created once, then read)
    data/maps/all.json                            the `halls_car_park` row
    data/room_palettes.json                       the `halls_carpark_day` set, spliced by id (others kept)
    output/halls_car_park/frame_1x.png            the whole room composited, 1x (preview, gitignored)
    output/halls_car_park/frame_3x.png            the same at 3x (preview, gitignored)

How the tiles are chosen, and why it is not a second cut: the shipped sheet is indexed by the court's own cut,
so a cell of this room is drawn by the court's painter for its glyph and then MATCHED BY PIXELS against the
35 tiles that sheet holds. The map row carries the court's character for that tile, which is why one sheet can
serve two rooms without the rows in `pp_map_tile.gml` moving. A cell whose pixels are not on the sheet is
refused, and a glyph variant the court's layout never happened to use falls back to the variant of the same
glyph that is on the sheet.

Usage:
    python tools/make_car_park.py            write the layout, the map row and the previews
    python tools/make_car_park.py --check    exit 1 when the committed map row is stale
"""

from __future__ import annotations

import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import make_wessex_court as court  # noqa: E402  the painters, the glyph table and the sheet's own cut

MAP_ID = "halls_car_park"
MAP_NAME = "B1 CAR PARK: Montefiore Halls reception forecourt"
W, H = court.W, court.H          # 32 x 24, the same room size and tile scale as the courtyard
LAYOUT = os.path.join(HERE, "halls_car_park_layout.txt")
MAPS = os.path.join(ROOT, "data", "maps", "all.json")
ROOMS = os.path.join(ROOT, "data", "room_palettes.json")
PREVIEW_DIR = os.path.join(ROOT, "output", "halls_car_park")
CARD = "PP-CUTSCENE-REAL (t_83c3840b)"

# Card t_16be17dc: the room's own palette set, apart from the courtyard's `halls_court_day`. The roles are measured from
# this room's cells, not copied from the courtyard, and the two non drawing roles are the ones every set must answer.
ROOM_PALETTE = "halls_carpark_day"
SET_NOTE = ("the reception forecourt in daylight: brick and the grey of tarmac, paving and roof, the two greens of "
            "the lawn and the hedge and the gold of the entrance, plus text for the box and dim for the door edges")

# The room's music. PP-02 is the drive cue (London to Southampton), which is the music the two of them were in
# the car to, and a car park is the end of that drive. The engine and the doors are effects, not music.
MUSIC = "PP-02"

SPAWN_START = {"x": 15, "y": 14}     # the pair beside the bays, where B1 opens
SPAWN_DOOR = {"x": 15, "y": 7}       # the lawn in front of the reception doors, where B3 finds them again


def read(path):
    with io.open(path, "r", encoding="utf-8-sig", newline="") as handle:
        return handle.read()


def build_layout():
    """The room, row by row. Reception along the north wall, two banks of bays, the exit lane, the lawn.

    The building is x 5 to 26: a ridge band, two roof bands, the eave, and a brick wall band with a two tile
    entrance door in the middle of the front, which is the door B1 walks toward and B3 comes back through.
    """
    rows = [["H"] * W for _ in range(H)]

    def span(y, x0, x1, glyph):
        for x in range(x0, x1 + 1):
            rows[y][x] = glyph

    span(0, 0, W - 1, "H")
    span(1, 5, 26, "R")          # ridge: one line across the top of the building
    span(1, 1, 4, "o")
    span(1, 27, 30, "o")
    for y in (2, 3):
        span(y, 5, 26, "^")
        span(y, 1, 4, "o")
        span(y, 27, 30, "o")
    span(4, 5, 26, "e")          # eave: the shadow line over the wall band
    span(4, 1, 4, "o")
    span(4, 27, 30, "o")
    rows[4][1] = "T"
    rows[4][30] = "T"

    # The front wall: brick with windows, and the two tile entrance door centred on the building.
    span(5, 1, 4, "o")
    span(5, 5, 26, "#")
    for x in range(5, 27, 2):
        rows[5][x] = "w"
    rows[5][15] = "D"
    rows[5][16] = "D"
    span(5, 27, 30, "o")

    # The apron in front of reception, then the verge with the lamps and the sign.
    span(6, 1, 30, ":")
    span(6, 0, 0, "H")
    span(6, 31, 31, "H")
    rows[6][11] = "n"            # a bin by the wall, out of the line of the door
    rows[6][18] = "S"            # the sign board right of the door, on the door row's own side

    span(7, 1, 30, "o")
    span(7, 0, 0, "H")
    span(7, 31, 31, "H")
    rows[7][6] = "L"
    rows[7][25] = "L"
    rows[7][2] = "T"
    rows[7][29] = "T"

    # The car park itself: two banks of bays either side of a driving aisle, on tarmac.
    for y in (8, 10, 11, 12, 14, 15):
        span(y, 1, 30, ",")
        span(y, 0, 0, "H")
        span(y, 31, 31, "H")
    for y in (9, 13):
        span(y, 1, 30, ",")
        span(y, 0, 0, "H")
        span(y, 31, 31, "H")
        for x in range(1, 31):
            if (x - 1) % 3 == 0:
                rows[y][x] = "-"     # a bay divider every three tiles

    # The exit lane along the south edge, open to the road through the hedge at the west end.
    for y in (16, 17):
        span(y, 0, 30, ":")
        span(y, 31, 31, "H")

    # The lawn below the lane, with the boundary planting and a bin nobody empties.
    for y in range(18, 23):
        span(y, 1, 30, "o")
        span(y, 0, 0, "H")
        span(y, 31, 31, "H")
    for (x, y) in ((3, 18), (10, 19), (22, 18), (28, 20), (16, 21)):
        rows[y][x] = "T"
    rows[21][6] = "n"
    span(23, 0, W - 1, "H")
    return ["".join(r) for r in rows]


def load_layout():
    if os.path.exists(LAYOUT):
        rows = [line for line in read(LAYOUT).splitlines() if line.strip()]
        if len(rows) != H or any(len(r) != W for r in rows):
            raise SystemExit("halls_car_park_layout.txt is not %d x %d" % (W, H))
        return rows
    return build_layout()


def sheet_index():
    """Pixel key to (character, gid) for every tile the shipped sheet holds, from the court's own cut."""
    tiles, _grid, _order = court.cut(court.paint_frame(court.load_layout()))
    index = {}
    by_glyph = {}
    for i, (glyph, variant, g) in enumerate(tiles):
        key = tuple(tuple(r) for r in g)
        index[key] = (court.CHARS[i], i)
        by_glyph.setdefault(glyph, []).append((variant, key))
    return index, by_glyph


def paint(layout, index, by_glyph):
    """The map's tile rows and collision rows, every cell matched to a tile the sheet actually carries."""
    grid, collision, missing = [], [], []
    for y, line in enumerate(layout):
        chars, solid = [], []
        for x, glyph in enumerate(line):
            if glyph not in court.GLYPHS:
                raise SystemExit("layout glyph %r at (%d,%d) is not in the glyph table" % (glyph, x, y))
            variants = court.VARIANT_CHANCE[glyph]
            variant = court.hsh(x, y, 1) % variants if variants > 1 else 0
            g = court.PAINTER[glyph](variant)
            key = tuple(tuple(r) for r in g)
            if key not in index:
                # The court's layout never stood this glyph at a position that drew this variant. The pixels are
                # still the same painter, so the tile of the same glyph that IS on the sheet is the honest
                # stand-in; say so, because the picture is one variant away from what the hash asked for.
                fallback = None
                for alt_variant, alt_key in by_glyph.get(glyph, []):
                    fallback = (alt_variant, alt_key)
                    break
                if fallback is None:
                    raise SystemExit("glyph %r has no tile on the shipped sheet" % glyph)
                missing.append((glyph, variant, x, y, fallback[0]))
                key = fallback[1]
            chars.append(index[key][0])
            solid.append("1" if court.GLYPHS[glyph][1] else "0")
        grid.append("".join(chars))
        collision.append("".join(solid))
    return grid, collision, missing


def roles_spent(layout):
    """Every role this room's own cells paint, measured from the painters rather than assumed from the courtyard's set.

    Card t_16be17dc: this is the measurement the room's palette set is built from. A role the room never paints would
    be a colour its set claims and its picture never spends; a role it paints and its set does not name draws
    PP_COLOUR_MISSING. Measuring the painters instead of copying the courtyard's list keeps both out.
    """
    spent = set()
    for y, line in enumerate(layout):
        for x, glyph in enumerate(line):
            variants = court.VARIANT_CHANCE[glyph]
            variant = court.hsh(x, y, 1) % variants if variants > 1 else 0
            g = court.PAINTER[glyph](variant)
            spent |= {c for row in g for c in row if c}
    return spent


def palette_entry(spent):
    """The room's own palette set: the roles its cells paint, in the sheet's declaration order, plus `text` and `dim`.

    `text` is the dialogue box's ink and `dim` is the door and hatch fallback's colour; neither is a role the drawing
    paints, and both have to be named or the room draws them as PP_COLOUR_MISSING. Sixteen names at most, which is the
    cap (spec 13), and this set reaches sixteen exactly.
    """
    roles = [role for role in court.ROLE if role in spent]
    for extra in ("text", "dim"):
        if extra not in roles:
            roles.append(extra)
    return {"id": ROOM_PALETTE, "note": SET_NOTE, "roles": roles}


def map_row(grid, collision, spent):
    # The legend is the shipped sheet's own: character to class name, exactly as the courtyard row carries it,
    # because both rooms draw the same tiles from the same class file. The colours are this room's, though: the set it
    # names is its own and the indices are the entries that set resolves to, which is what the palette rule compares.
    court_row = [m for m in json.loads(read(MAPS))["maps"] if m["id"] == court.MAP_ID][0]
    return {
        "id": MAP_ID,
        "name": MAP_NAME,
        "width": W,
        "height": H,
        "tileset": court.SHEET_NAME,
        "room_palette": ROOM_PALETTE,
        "music": MUSIC,
        "tile_legend": dict(court_row["tile_legend"]),
        "tiles": grid,
        "collision": collision,
        "palette_indices": sorted({court.ROLE[role] for role in spent if role in court.ROLE}),
        "spawns": {"start": dict(SPAWN_START), "from_reception": dict(SPAWN_DOOR)},
        "triggers": [],
        "actors": [],
    }


SHEET_CLASSES = os.path.join(ROOT, "data", "tile_classes_wessex_court.json")


def preview(layout):
    """The room composited, for the eye check: written under output/, which is gitignored."""
    frame = court.paint_frame(layout)
    image = court.frame_image(frame)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    paths = []
    image.save(os.path.join(PREVIEW_DIR, "frame_1x.png"))
    paths.append(os.path.join(PREVIEW_DIR, "frame_1x.png"))
    big = image.resize((image.width * 3, image.height * 3), resample=0)
    big.save(os.path.join(PREVIEW_DIR, "frame_3x.png"))
    paths.append(os.path.join(PREVIEW_DIR, "frame_3x.png"))
    return paths


def main():
    check = "--check" in sys.argv
    layout = load_layout()
    index, by_glyph = sheet_index()
    grid, collision, missing = paint(layout, index, by_glyph)
    spent = roles_spent(layout)
    room = map_row(grid, collision, spent)
    entry = palette_entry(spent)

    text_maps = read(MAPS)
    new_maps = court.splice_room(text_maps, MAP_ID, room)
    json.loads(new_maps)
    text_rooms = read(ROOMS)
    new_rooms = court.splice_sets(text_rooms, [entry])
    json.loads(new_rooms)

    if check:
        stale = []
        if new_maps != text_maps:
            stale.append("data/maps/all.json")
        if new_rooms != text_rooms:
            stale.append("data/room_palettes.json")
        print("STALE: " + ", ".join(stale) if stale else "the car park row and set are current")
        return 1 if stale else 0

    write = {}
    if not os.path.exists(LAYOUT):
        write[LAYOUT] = "\n".join(layout) + "\n"
    if new_maps != text_maps:
        write[MAPS] = new_maps
    if new_rooms != text_rooms:
        write[ROOMS] = new_rooms
    for path, body in write.items():
        with io.open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(body)

    paths = preview(layout)
    walkable = sum(row.count("0") for row in collision)
    print("make_car_park: %s %dx%d, %d walkable of %d, %d tile characters"
          % (MAP_ID, W, H, walkable, W * H, len(set("".join(grid)))))
    print("make_car_park: spawns start %d,%d and from_reception %d,%d, music %s"
          % (SPAWN_START["x"], SPAWN_START["y"], SPAWN_DOOR["x"], SPAWN_DOOR["y"], MUSIC))
    print("make_car_park: room set %s, %d sheet roles plus text and dim, %d palette indices"
          % (ROOM_PALETTE, len(entry["roles"]) - 2, len(room["palette_indices"])))
    for glyph, variant, x, y, alt in missing:
        print("make_car_park: glyph %r variant %d at %d,%d is not on the sheet, drew variant %d"
              % (glyph, variant, x, y, alt))
    for path in paths:
        print("make_car_park: preview %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
