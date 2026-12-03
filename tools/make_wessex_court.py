#!/usr/bin/env python3
"""make_wessex_court.py: the S1 approach map, the courtyard outside Montefiore Halls.

Card PP-INTRO (t_def3d8fc). The intro is an overworld map, not a cutscene screen, and it has to read as a
real place: the halls at Wessex Lane, Southampton. The basis is checkable and sits beside the map source:

    data/maps/osm/wessex_lane_montefiore_area.json   Overpass extract, ODbL 1.0, fetched 2026-11-20
    data/maps/osm/wessex_refs/                       two Geograph photographs, CC BY-SA 2.0,
                                                     with each file's own Commons metadata JSON
    data/maps/osm/wessex_refs/REFERENCE.md           what was used for what, and what was not used

What the extract says about the site (Montefiore Hall, OSM way 165071026, landuse=residential, the
University of Southampton's site 64): a long strip of 22 to 35 m brick blocks laid in staggered rows
along Wessex Lane, with named blocks A to X, a laundrette, a boiler house and the Wessex Lane
Reception. The blocks are separated by paved courtyards and a private service road (Wessex Crescent).
The photographs give the colour: brown brick mass, grey concrete paving and grey tarmac, white window
frames, dark glass, and the massed green of the boundary hedges (measured on the 1600x1200 Geograph
photograph with PIL: the building band is 17.3 percent brick family and 57.6 percent grey family, and the
ground band is 93.3 percent grey).

What this tool draws, and how:

1. The layout is a 32 by 24 grid of 4 m tiles, written to tools/wessex_court_layout.txt. It is a
   redraw of the OSM order, not a rasterisation: the quay card's rule (LEVEL-PROVENANCE.json, v2) is
   that a room redraws the extract from the style guide at standard sizes, because a 4 m
   rasterisation of a 213 x 398 m site is a staircase, not a courtyard. Block C is drawn 11 tiles
   wide and 5 deep (44 x 20 m at 4 m a tile) against the OSM 28 x 32 m footprint; the courtyard, the
   service road, the bin store and the bike racks keep the order the extract gives them.
2. The frame is drawn ONCE, at 16 px a tile, and cut into 16 x 16 tiles. The tiles cannot drift from
   the place they came from: the cut is a partition, not a second drawing. Variants are hashed per
   cell so the ground has texture without a random scatter, and each unique cell becomes one tile.
3. Every pixel is a Ricoh 2C02 output (data/nes_palette.json). The cut refuses a cell that spends
   more than three colours besides the shared black backdrop, and the sheet refuses more than 25
   colours on screen, so the NES attribute rule is a build error and not a review note.

Outputs:

    tools/wessex_court_layout.txt                      the authored layout (created once, then read)
    game/sprites_src/env/halls/wessex_court_tiles.png  the sheet (mirrored into the build by sync_art)
    game/sprites_src/env/halls/wessex_court_tiles.json its manifest, glyph to index in the class file
    game/sprites_src/env/halls/WESSEX-COURT.md         the sheet's own page, every tile and its roles
    assets/tiles/wessex_court/wessex_court_tiles.png   the copy the class file points at
    data/tile_classes_wessex_court.json                glyph, name, solid, plane, under, per tile
    data/maps/all.json                                 the wessex_lane_montefiore_court row
    data/room_palettes.json                            the halls_court_day set, spliced by id (other sets kept)
    game/scripts/pp_map_tile/pp_map_tile.gml           the WESSEX-COURT-ROWS block
    output/wessex_court/frame_1x.png                   the whole map, composited, 1x
    output/wessex_court/frame_3x.png                   the same at 3x
    output/wessex_court/sheet_3x.png                   every unique tile at 3x
    output/wessex_court/report.json                    every number below

Usage:
    python tools/make_wessex_court.py            draw, write, and print the report
    python tools/make_wessex_court.py --check    exit 1 when a written file is stale
"""

from __future__ import annotations

import io
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILE = 16
MAP_ID = "wessex_lane_montefiore_court"
SHEET_NAME = "wessex_court_tiles"
ROOM_PALETTE = "halls_court_day"
CARD = "PP-INTRO (t_def3d8fc)"

SHEET_DIR = os.path.join(ROOT, "game", "sprites_src", "env", "halls")
SHEET = os.path.join(SHEET_DIR, SHEET_NAME + ".png")
SIDECAR = os.path.join(SHEET_DIR, SHEET_NAME + ".json")
PAGE = os.path.join(SHEET_DIR, "WESSEX-COURT.md")
COPY = os.path.join(ROOT, "assets", "tiles", "wessex_court", SHEET_NAME + ".png")
CLASSES = os.path.join(ROOT, "data", "tile_classes_wessex_court.json")
MAPS = os.path.join(ROOT, "data", "maps", "all.json")
ROOMS = os.path.join(ROOT, "data", "room_palettes.json")
GML = os.path.join(ROOT, "game", "scripts", "pp_map_tile", "pp_map_tile.gml")
LAYOUT = os.path.join(ROOT, "tools", "wessex_court_layout.txt")
OUT = os.path.join(ROOT, "output", "wessex_court")
BEGIN = "// WESSEX-COURT-ROWS BEGIN (generated by tools/make_wessex_court.py)"
END = "// WESSEX-COURT-ROWS END"

W, H = 32, 24

# The 2C02 entries this sheet spends, fifteen of them, which is the per screen cap (spec 13) minus the two roles the
# room palette set declares beyond the drawing (`text` and `dim`). A role name resolves to one entry, and the pair is
# written into the manifest so a reader audits the bridge instead of trusting it. Entries are the ones
# make_style_b_places.py and make_quay_tiles.py already use, plus the greens the site's own hedges and lawns measured.
#
# Card t_16be17dc: `sea_4` used to be a sixteenth entry, the pale glass of the second window variant, and it was the
# one entry no other part of the sheet reached. The set cannot carry fifteen sheet colours plus `text` and `dim`
# without going over the cap, so the pale glass is gone and the second window variant is drawn as a transom instead
# (see brick_window): one glass tone, two window tiles, one entry free for `dim`.
ROLE = {
    "ink": 15,        # $0F #000000, the shared backdrop
    "paper": 32,      # $20 #f8f8f8, window frames, white paint, the sign plate
    "grey_3": 45,     # $2D #787878, the tarmac and the shaded concrete
    "grey_4": 0,      # $00 #7c7c7c, the concrete in shadow
    "grey_5": 16,     # $10 #bcbcbc, the lit concrete and the kerb
    "sea_1": 12,      # $0C #004058, the deep shade: joints, glass in shadow, wet edges
    "sea_3": 33,      # $21 #3cbcfc, the sky in a window
    "blood_3": 7,     # $07 #881400, the dark brick and the sign border
    "blood_4": 23,    # $17 #e45c10, the brick face
    "stone_2": 8,     # $08 #503000, the mortar, dark wood, a bin base
    "moss_1": 10,     # $0A #006800, the darkest green: hedge shadow, bin body
    "moss_2": 26,     # $1A #00a800, the lawn
    "moss_3": 27,     # $1B #00a844, the lit leaf
    "gold_2": 24,     # $18 #ac7c00, the olive of painted metal
    "gold_4": 40,     # $28 #f8b800, the lit doorway and the sign lettering
}

# glyph, name, solid, legend role, plane, base (the glyph whose ground this tile paints under itself, or None)
# An above plane tile is drawn after the hero, so it has to be opaque: it paints its own ground first and the object
# on top of that. A transparent canopy would show the black backdrop wherever the object has a gap, and an `under`
# gid would paint paving under a tree that stands on grass.
GLYPHS = {
    "#": ("brick_wall", True, "wall", "ground", None),
    "w": ("brick_window", True, "wall", "ground", None),
    "D": ("entrance_door", False, "door", "ground", None),
    "^": ("roof", True, "wall", "ground", None),
    "R": ("roof_ridge", True, "wall", "ground", None),
    "e": ("eave", True, "wall", "ground", None),
    "H": ("hedge", True, "wall", "ground", None),
    "o": ("lawn", False, "floor", "ground", None),
    ":": ("pavement", False, "floor", "ground", None),
    ".": ("court_paving", False, "floor", "ground", None),
    ",": ("tarmac", False, "floor", "ground", None),
    "-": ("bay_line", False, "floor", "ground", None),
    "T": ("tree", True, "wall", "above", "o"),
    "L": ("lamp", True, "wall", "above", "o"),
    "S": ("sign_board", True, "wall", "above", "."),
    "s": ("sign_post", True, "wall", "ground", None),
    "b": ("bike_rack", True, "wall", "ground", None),
    "n": ("bin", True, "wall", "ground", None),
    "M": ("bin_store", True, "wall", "ground", None),
    "x": ("planter", True, "wall", "ground", None),
    "c": ("canopy", False, "floor", "above", "."),
    "f": ("fence", True, "wall", "ground", None),
    # ART-OSM-CARPARK: the car park's glyphs, appended after the court's tiles (see EXTRA_GLYPHS)
    "d": ("bay_divider", False, "floor", "ground", None),
    "G": ("gate_post", True, "wall", "ground", None),
    "I": ("gate_leaf", True, "wall", "ground", None),
    "B": ("bollard", True, "wall", "ground", None),
    "P": ("permit_sign", True, "wall", "ground", None),
    "+": ("tactile", False, "floor", "ground", None),
}
_CAR_NAMES = ("green_estate", "white_hatch", "red_hatch", "silver_saloon")
for _d, _chars in enumerate(("ghijkl", "mpqrtu", "vyzJKN", "OQUVWX")):
    for _i, _c in enumerate(_chars):
        GLYPHS[_c] = ("car_%s_%d_%d" % (_CAR_NAMES[_d], _i % 2, _i // 2), True, "wall", "ground", None)

VARIANT_CHANCE = {"#": 3, "w": 2, "^": 2, "R": 2, "e": 1, "H": 2, "o": 3, ":": 3, ".": 3, ",": 3,
                  "-": 1, "T": 2, "L": 1, "S": 1, "s": 1, "b": 1, "n": 1, "M": 1, "x": 1,
                  "c": 1, "f": 1, "D": 2,
                  "d": 1, "G": 1, "I": 1, "B": 1, "P": 1, "+": 1}
for _c in "ghijklmpqrtuvyzJKNOQUVWX":
    VARIANT_CHANCE[_c] = 1

CHARS = ("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
         ".,:;~*+=#%@&$?!^/|<>[]{}()-_`")


def read(path):
    with io.open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def nes():
    doc = json.loads(read(os.path.join(ROOT, "data", "nes_palette.json")))
    return [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in doc["colours"]]


def hsh(x, y, s=0):
    return (x * 73856093 ^ y * 19349663 ^ s * 83492791) & 0x7FFFFFFF


# ---------------------------------------------------------------------------------------------------
# Painters. Each returns a 16 by 16 grid of role names, or None for a transparent pixel.

def cell():
    return [[None] * TILE for _ in range(TILE)]


def box(g, x0, y0, x1, y1, role):
    for y in range(max(0, y0), min(TILE - 1, y1) + 1):
        for x in range(max(0, x0), min(TILE - 1, x1) + 1):
            g[y][x] = role


def hline(g, y, x0, x1, role):
    box(g, x0, y, x1, y, role)


def vline(g, x, y0, y1, role):
    box(g, x, y0, x, y1, role)


def dots(g, role, step=5, seed=1):
    for y in range(TILE):
        for x in range(TILE):
            if hsh(x, y, seed) % step == 0:
                g[y][x] = role


def ring(g, cx, cy, r, role, top_only=False):
    for y in range(TILE):
        for x in range(TILE):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if r * r - r <= d <= r * r + r:
                if top_only and y > cy:
                    continue
                g[y][x] = role


def brick(v):
    """A running bond wall: four courses of four pixels, joints on a fixed phase so one tile meets the next and the
    block reads as one wall instead of a patchwork. The variant only knocks a brick darker, it never shifts the bond."""
    g = cell()
    box(g, 0, 0, 15, 15, "blood_4")
    for course in range(4):
        y = course * 4
        hline(g, y + 3, 0, 15, "stone_2")
        hline(g, y + 2, 0, 15, "blood_3")
        off = (course * 4) % 16
        for joint in range(4):
            vline(g, (off + joint * 8) % 16, y, y + 2, "stone_2")
    if v:
        bx, by = hsh(v, 3, 7) % 13, hsh(v, 5, 11) % 12
        box(g, bx, (by // 4) * 4, bx + 3, (by // 4) * 4 + 2, "blood_3")
    return g


def brick_window(v):
    """A window in the brick front: a dark reveal, a white frame, the sky in the glass, and two mullions.

    The two variants differ by the transom across the glass rather than by a second glass tone. Card t_16be17dc: the
    pale glass `sea_4` was the one colour of the sheet no other glyph reached, so it was the colour that had to go for
    the room set to carry `text` and `dim` inside the 16 cap. Variant 1 is the plain window and is what the car park's
    own positions hash to, so its picture is unchanged; variant 0 gains the transom that keeps it a distinct tile.
    """
    g = cell()
    box(g, 0, 0, 15, 15, "blood_3")
    box(g, 2, 2, 13, 13, "paper")
    box(g, 4, 4, 11, 11, "sea_3")
    vline(g, 7, 4, 11, "paper")
    vline(g, 8, 4, 11, "paper")
    if not v:
        hline(g, 7, 4, 11, "paper")
    return g


def entrance_door(v):
    """A lit double door, deliberately unlike a window: a dark frame, a white reveal, and warm glass."""
    g = cell()
    box(g, 0, 0, 15, 15, "sea_1")
    box(g, 1, 1, 14, 14, "paper")
    box(g, 3, 3, 12, 13, "gold_4")
    vline(g, 7, 3, 13, "sea_1")
    vline(g, 8, 3, 13, "sea_1")
    hline(g, 13, 3, 12, "sea_1")
    if v:
        hline(g, 9, 3, 6, "paper")   # a push bar across the left leaf
        hline(g, 9, 9, 12, "paper")
    return g


def roof(v):
    """The roof plane seen from above: one flat grey, black slate specks, and nothing else.

    The pale ridge and the shadow under the eave are drawn once per building by the ridge and eave glyphs. Painting them
    into every roof tile turned a three row roof into three bright bands, which reads as blinds.
    """
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    # envart 2026-12-01: slate courses (a dark line every fourth row, staggered joints, a pale lip under each course)
    # instead of random black specks; the courses repeat every 4 rows so the three roof rows join without banding.
    for c in range(4):
        y = c * 4 + 3
        hline(g, y, 0, 15, "sea_1")
        if y - 1 >= 0:
            for x in range(0, 16, 2):
                g[y - 1][x] = "grey_4"
        for x in range((c % 2) * 4 + (v % 2) * 2 + 1, 16, 8):
            vline(g, x, y - 3, y - 1, "sea_1")
    return g


def roof_ridge(v):
    """The cap along the top edge of a roof: lit lead, a black line where it meets the slope, a little weathering."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_5")
    hline(g, 13, 0, 15, "sea_1")
    hline(g, 14, 0, 15, "sea_1")
    dots(g, "grey_3", 11, 6 + v)
    return g


def eave(v):
    g = cell()
    box(g, 0, 0, 15, 15, "paper")
    hline(g, 0, 0, 15, "grey_4")
    box(g, 0, 10, 15, 13, "grey_5")
    hline(g, 14, 0, 15, "grey_4")
    hline(g, 15, 0, 15, "grey_4")
    return g


def hedge(v):
    """A clipped hedge: dark base, two leaves, a lit top and a black bottom edge, broken every eight pixels so a run of
    hedge tiles reads as bushes standing in a row rather than one flat green band."""
    g = cell()
    box(g, 0, 0, 15, 15, "moss_1")
    for y in range(2, 14):
        for x in range(0, 16):
            k = hsh(x, y, 3 + v) % 9
            if k == 0:
                g[y][x] = "moss_3"
            elif k < 4:
                g[y][x] = "moss_2"
    hline(g, 0, 0, 15, "moss_3")
    hline(g, 1, 0, 15, "moss_2")
    hline(g, 15, 0, 15, "ink")
    for x in range(0, 16, 8):
        vline(g, x, 2, 14, "moss_1")
        vline(g, (x + 1) % 16, 3, 13, "ink")
    return g


def lawn(v):
    """Cut grass drawn as tufts (envart 2026-12-01): a lit blade over a two pixel shadow, a few per tile, instead of a
    random pixel scatter on every second row. Light from the top left."""
    g = cell()
    box(g, 0, 0, 15, 15, "moss_2")
    for i in range(3):
        x = 1 + hsh(i, v, 5) % 13
        y = 2 + hsh(v, i, 6) % 12
        g[y][x] = "moss_1"
        g[y + 1][x] = "moss_3"
        g[y + 1][x + 1] = "moss_3"
    # Mowing stripes: one lawn variant carries a cooler column every four pixels, so a wide lawn reads as cut grass
    # instead of a flat fill.
    if v == 2:
        for y in range(16):
            for x in range(0, 16, 4):
                if g[y][x] == "moss_2":
                    g[y][x] = "moss_1"
    return g


def pavement(v):
    g = cell()
    box(g, 0, 0, 15, 15, "grey_4")
    for fy in range(0, 16, 8):
        for fx in range(0, 16, 8):
            off = v * 2
            box(g, fx + 1, fy + 1, fx + 6 + off // 2, fy + 6, "grey_5" if (fx + fy) % 16 == 0 else "grey_4")
            hline(g, fy, 0, 15, "sea_1")
            vline(g, fx, 0, 15, "sea_1")
    return g


def court_paving(v):
    g = cell()
    box(g, 0, 0, 15, 15, "grey_5")
    for fy in range(0, 16, 8):
        for fx in range(0, 16, 8):
            hline(g, fy, 0, 15, "sea_1")
            vline(g, fx, 0, 15, "sea_1")
            box(g, fx + 1, fy + 1, fx + 7, fy + 1, "grey_4")
            if (fx + fy + v) % 3 == 0:
                box(g, fx + 4, fy + 4, fx + 6, fy + 5, "grey_4")
    return g


def tarmac(v):
    """Asphalt (envart 2026-12-01): a clean field with two light aggregate flecks and, on one variant in three, a short
    hairline crack, instead of the old black and grey dot noise across the whole lot."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    for i in range(2):
        x = hsh(i, v, 7) % 14
        y = hsh(v, i, 9) % 15
        g[y][x] = "grey_4"
        g[y][x + 1] = "grey_4"
    if v % 3 == 0:
        y = 5 + hsh(v, 3, 4) % 7
        x = 2 + hsh(3, v, 4) % 6
        for dx in range(4):
            g[y][x + dx] = "sea_1"
        g[y + 1][x + 4] = "sea_1"
    return g


def bay_line(v):
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    dots(g, "grey_4", 13, 11 + v)
    box(g, 0, 5, 9, 6, "paper")
    box(g, 2, 10, 15, 10, "paper")
    return g


def fence(v):
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    hline(g, 4, 0, 15, "grey_5")
    hline(g, 9, 0, 15, "grey_5")
    vline(g, 2, 2, 15, "sea_1")
    vline(g, 13, 2, 15, "sea_1")
    return g


def sign_post(v):
    g = cell()
    box(g, 0, 0, 15, 15, "grey_5")
    vline(g, 7, 3, 15, "grey_5")
    vline(g, 8, 3, 15, "grey_4")
    box(g, 5, 14, 10, 15, "stone_2")
    return g


def sign_board(v):
    """The block sign: a white plate with gold lettering and its own post stub, so it reads as mounted on the post tile
    below it rather than as a bench left in the courtyard."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_5")
    box(g, 1, 1, 14, 10, "ink")
    box(g, 2, 2, 13, 9, "paper")
    hline(g, 4, 4, 11, "gold_4")
    hline(g, 6, 4, 9, "gold_4")
    hline(g, 6, 10, 11, "gold_4")
    vline(g, 7, 10, 15, "ink")
    vline(g, 8, 10, 15, "ink")
    return g


def bike_rack(v):
    """Two Sheffield stands seen from above: black hoops on the paving, which is what a rack looks like and what a
    grate should not."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_5")
    for x0 in (2, 9):
        vline(g, x0, 3, 12, "ink")
        vline(g, x0 + 3, 3, 12, "ink")
        hline(g, 3, x0, x0 + 3, "ink")
        hline(g, 12, x0, x0 + 3, "ink")
        vline(g, x0 + 1, 4, 11, "grey_3")
        vline(g, x0 + 2, 4, 11, "grey_3")
    hline(g, 14, 1, 14, "grey_3")
    return g


def bin(v):
    g = cell()
    box(g, 0, 0, 15, 15, "grey_4")
    box(g, 3, 4, 12, 14, "moss_1")
    box(g, 2, 3, 13, 5, "grey_4")
    hline(g, 5, 3, 12, "moss_2")
    hline(g, 14, 2, 13, "ink")
    return g


def bin_store(v):
    """A steel bin store: a dark grey box with a lit lid, drawn against the wall it stands beside."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    box(g, 1, 1, 14, 4, "grey_4")
    box(g, 1, 5, 14, 14, "sea_1")
    hline(g, 4, 1, 14, "grey_4")
    vline(g, 15, 0, 15, "ink")
    vline(g, 0, 0, 15, "ink")
    hline(g, 15, 0, 15, "ink")
    return g


def planter(v):
    g = cell()
    box(g, 0, 0, 15, 15, "stone_2")
    box(g, 2, 2, 13, 10, "moss_2")
    for y in range(2, 11):
        for x in range(2, 14):
            if hsh(x, y, 6 + v) % 5 == 0:
                g[y][x] = "moss_3"
    hline(g, 11, 1, 14, "stone_2")
    hline(g, 15, 0, 15, "ink")
    return g


def tree(v):
    """A tree is drawn on the above plane and is opaque: it paints its own grass first, then the canopy over it.

    The base is one colour on purpose. A tile may spend three colours besides the backdrop, and a base with blades in it
    would cost the canopy a leaf tone.
    """
    g = cell()
    box(g, 0, 0, 15, 15, "moss_2")
    box(g, 7, 9, 8, 15, "stone_2")
    vline(g, 6, 12, 14, "stone_2")
    vline(g, 9, 12, 14, "stone_2")
    cx, cy = 8 - v, 5
    for y in range(TILE):
        for x in range(TILE):
            d = (x - cx) ** 2 + ((y - cy) * 1.05) ** 2
            if d < 46:
                g[y][x] = "moss_3"
            elif d < 62:
                g[y][x] = "moss_2" if (hsh(x, y, 9 + v) % 5) else "moss_3"
    ring(g, cx, cy, 8, "ink", top_only=True)
    return g


def lamp(v):
    """A lamp post, opaque on its own grass. The pole carries a black line and the head a black rim: without them a two
    pixel grey column disappears at this size and the white head reads as a floating T."""
    g = cell()
    box(g, 0, 0, 15, 15, "moss_2")
    vline(g, 6, 6, 15, "ink")
    vline(g, 7, 5, 14, "grey_5")
    vline(g, 8, 5, 14, "grey_5")
    box(g, 4, 1, 11, 4, "ink")
    box(g, 5, 2, 10, 4, "paper")
    vline(g, 7, 5, 14, "grey_5")
    return g


def canopy(v):
    """The entrance canopy: a white slab on its paving, with a shadow under the lip and three posts."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_5")
    box(g, 0, 2, 15, 5, "paper")
    hline(g, 6, 0, 15, "sea_1")
    hline(g, 7, 0, 15, "sea_1")
    for x in (1, 7, 13):
        vline(g, x, 8, 10, "grey_5")
    return g


# ---------------------------------------------------------------------------------------------------
# Card ART-OSM-CARPARK (2026-11-29): the car park's own glyphs, appended after the court's tiles on the same sheet.
# Source: OpenStreetMap, Montefiore halls car park (way 133410532), see knowledge/ART-OSM-CARPARK-2026-11-29.md.
# Only roles the car park room already spends (the 14 it measured) are used, so its palette set stays at sixteen
# names. Every tile is opaque and holds at most three colours besides the backdrop ink.

def bay_divider(v):
    """A white painted bay divider running the full tile height, on tarmac."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    dots(g, "grey_4", 13, 21)
    box(g, 7, 0, 8, 15, "paper")
    return g


def gate_post(v):
    """The swing gate's hanging post at its head, with the leaf running down: red and white bars (OSM node
    12037472793, barrier=swing_gate). Seen from above the leaf is a line across the opening."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    box(g, 5, 0, 10, 4, "ink")
    for y in range(5, 16):
        box(g, 6, y, 9, y, "paper" if (y // 3) % 2 == 0 else "blood_4")
    return g


def gate_leaf(v):
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    for y in range(0, 16):
        box(g, 6, y, 9, y, "paper" if (y // 3) % 2 == 0 else "blood_4")
    return g


def bollard(v):
    """A short steel bollard with a reflective gold band, on tarmac (OSM nodes 1639139390, 14287705542, 14287705543)."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_3")
    box(g, 4, 3, 11, 13, "ink")
    box(g, 5, 2, 10, 12, "grey_5")
    box(g, 5, 6, 10, 7, "gold_4")
    return g


def permit_sign(v):
    """The 'permit holders only' sign: a white plate with a gold band on a post, standing on the pavement."""
    g = cell()
    box(g, 0, 0, 15, 15, "grey_5")
    box(g, 3, 1, 12, 9, "ink")
    box(g, 4, 2, 11, 8, "paper")
    hline(g, 3, 5, 10, "gold_4")
    hline(g, 5, 5, 10, "ink")
    hline(g, 7, 5, 8, "ink")
    vline(g, 7, 10, 15, "ink")
    vline(g, 8, 10, 15, "ink")
    return g


def tactile(v):
    """Lowered kerb with buff tactile paving: a grid of raised studs (OSM node 1650528512)."""
    g = cell()
    box(g, 0, 0, 15, 15, "gold_4")
    for y in range(1, 16, 3):
        for x in range(1, 16, 3):
            g[y][x] = "grey_4"
    return g


# The four parked cars, each 2 tiles wide and 3 tall (32 x 48 px), nose to the north, in bays that sit perpendicular
# to the aisle. Roles: ground grey_3 (the tarmac), the body, glass, and ink for wheels, outline and lamps.
CARS = [
    # 0: the family green estate Konrad drives: long roof, roof rails, a small tailgate window
    {"name": "green_estate", "body": "moss_2", "glass": "sea_1", "x0": 4, "x1": 27, "y0": 2, "y1": 45,
     "wind": (11, 16), "rear": (38, 41), "kind": "estate"},
    # 1: a white hatchback, shorter and narrower
    {"name": "white_hatch", "body": "paper", "glass": "sea_1", "x0": 5, "x1": 26, "y0": 7, "y1": 42,
     "wind": (14, 19), "rear": (33, 36), "kind": "hatch"},
    # 2: a red hatchback with a sunroof
    {"name": "red_hatch", "body": "blood_4", "glass": "sea_1", "x0": 4, "x1": 27, "y0": 4, "y1": 45,
     "wind": (13, 18), "rear": (35, 38), "kind": "sunroof"},
    # 3: a silver saloon with a separate boot
    {"name": "silver_saloon", "body": "grey_5", "glass": "sea_1", "x0": 4, "x1": 27, "y0": 3, "y1": 46,
     "wind": (13, 18), "rear": (29, 32), "kind": "saloon"},
]
# layout characters: design -> the six tiles in reading order (tx 0..1 across, ty 0..2 down)
CAR_CHARS = ["ghijkl", "mpqrtu", "vyzJKN", "OQUVWX"]


def car_canvas(spec):
    cv = [["grey_3"] * 32 for _ in range(48)]
    x0, x1, y0, y1 = spec["x0"], spec["x1"], spec["y0"], spec["y1"]
    body = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    for dx, dy in ((0, 0), (1, 0), (0, 1)):          # rounded corners
        for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            body.discard((cx + sx * dx, cy + sy * dy))
    ring = set()
    for (x, y) in body:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in body:
                ring.add((nx, ny))
    for (x, y) in ring:
        cv[y][x] = "ink"
    for (x, y) in body:
        cv[y][x] = spec["body"]
    for wy in (y0 + 7, y1 - 12):                      # wheels poke out of the body line
        for y in range(wy, wy + 6):
            for x in (x0 - 2, x0 - 1, x1 + 1, x1 + 2):
                cv[y][x] = "ink"
    ya, yb = spec["wind"]
    yc, yd = spec["rear"]
    for y in range(ya, yb + 1):
        for x in range(x0 + 3, x1 - 2):
            cv[y][x] = spec["glass"]
    for y in range(yc, yd + 1):
        inset = 3 if spec["kind"] != "estate" else 3
        for x in range(x0 + inset, x1 - inset + 1):
            cv[y][x] = spec["glass"]
    for x in range(x0 + 3, x1 - 2):                   # frame lines above and below the screens
        cv[ya - 1][x] = "ink"
        cv[yb + 1][x] = "ink"
    for dx in (2, 3, 4):                              # head and tail lamps
        cv[y0 + 1][x0 + dx] = "ink"
        cv[y0 + 1][x1 - dx] = "ink"
        cv[y1 - 1][x0 + dx] = "ink"
        cv[y1 - 1][x1 - dx] = "ink"
    for y in (ya + 1, ya + 2):                        # side mirrors
        cv[y][x0 - 1] = "ink"
        cv[y][x1 + 1] = "ink"
    kind = spec["kind"]
    if kind == "estate":
        for y in range(yb + 3, yc - 1):
            cv[y][x0 + 3] = "ink"
            cv[y][x1 - 3] = "ink"
    elif kind == "sunroof":
        for y in range(23, 29):
            for x in range(x0 + 6, x1 - 5):
                cv[y][x] = spec["glass"]
    elif kind == "saloon":
        for x in range(x0 + 3, x1 - 2):
            cv[yd + 3][x] = "ink"
    return cv


def _car_painter(design, index):
    def painter(v):
        cv = car_canvas(CARS[design])
        ty, tx = divmod(index, 2)
        return [row[tx * 16:tx * 16 + 16] for row in cv[ty * 16:ty * 16 + 16]]
    return painter


EXTRA_GLYPHS = ["d", "G", "I", "B", "P", "+"] + [c for chars in CAR_CHARS for c in chars]


PAINTER = {
    "#": brick, "w": brick_window, "D": entrance_door, "^": roof, "R": roof_ridge, "e": eave, "H": hedge,
    "o": lawn, ":": pavement, ".": court_paving, ",": tarmac, "-": bay_line, "T": tree,
    "L": lamp, "S": sign_board, "s": sign_post, "b": bike_rack, "n": bin, "M": bin_store,
    "x": planter, "c": canopy, "f": fence,
    "d": bay_divider, "G": gate_post, "I": gate_leaf, "B": bollard, "P": permit_sign, "+": tactile,
}
for _d, _chars in enumerate(CAR_CHARS):
    for _i, _c in enumerate(_chars):
        PAINTER[_c] = _car_painter(_d, _i)


# ---------------------------------------------------------------------------------------------------
# The layout: a redraw of the OSM order. Rows run north (0) to south (23); the player arrives at the
# south, walks the spine north, and the Montefiore C entrance is the landmark ahead and to the left.

def build_layout():
    rows = [["H"] * W for _ in range(H)]

    def span(y, x0, x1, ch):
        for x in range(x0, x1 + 1):
            rows[y][x] = ch

    def put(y, x, ch):
        rows[y][x] = ch

    # Boundary: hedge along the north edge and down both flanks. The south edge is the lane, drawn below.
    for y in range(1, H - 1):
        put(y, 0, "H")
        put(y, W - 1, "H")

    # Two blocks north: C (the one Zander is in) west, D east, with the service alley between them.
    span(1, 1, 11, "R")
    span(1, 16, 26, "R")
    for y in (2, 3):
        span(y, 1, 11, "^")
        span(y, 16, 26, "^")
    span(4, 1, 11, "e")
    span(4, 16, 26, "e")
    # The grass east of D and the tree line that closes the sightline on that side.
    for y in (1, 2, 3, 4, 5):
        span(y, 27, 30, "o")
    put(3, 29, "T")
    put(2, 28, "T")
    # The facades: brick with windows; the entrance sits in C at x5.
    face_c = "#w#wD#w#w#w"       # eleven facade tiles, the door in the fifth, at x5
    for i, ch in enumerate(face_c):
        put(5, 1 + i, ch)
    face_d = "#w#w#w#w#w#"
    for i, ch in enumerate(face_d):
        put(5, 16 + i, ch)
    # The alley between the blocks: paving, the bin store and two bins.
    span(1, 12, 15, ":")
    span(2, 12, 15, ":")
    span(3, 12, 15, ":")
    span(4, 12, 15, ":")
    span(5, 12, 15, ":")
    put(2, 12, "M")
    put(2, 13, "n")
    put(3, 13, "n")
    put(0, 13, "f")              # the back gate in the north hedge, where the alley leaves the site

    # The courtyard: an open paved terrace two tiles deep in front of both blocks, then the lawn.
    span(6, 1, 30, ".")
    span(7, 1, 13, ".")
    span(7, 17, 26, ".")
    span(7, 14, 16, ".")         # the spine's mouth, so the walk south is not walled off
    span(7, 27, 30, "o")         # the grass east of D runs down to the terrace
    span(8, 1, 30, "o")
    span(6, 5, 6, "c")           # the canopy over the entrance, on the door tile and the one beside it
    span(6, 8, 10, "b")          # bike racks against C's wall
    put(6, 3, "S")               # the block sign, above the post
    put(7, 3, "s")
    put(7, 28, "L")
    # The spine: three tiles wide, from the terrace down to the pavement.
    for y in range(8, 22):
        span(y, 14, 16, ".")
    # Lawn either side of the spine, with the trees and lamps that frame it.
    for y in range(8, 18):
        span(y, 1, 13, "o")
        span(y, 17, 30, "o")
    put(10, 4, "T")
    put(13, 24, "T")
    put(9, 27, "L")
    # The south edge, in the order the site actually has it: the site's own footway, two rows of parking bays, the
    # footway along Wessex Lane, the lane itself, and the far footway. The spine crosses the bays and lands on a
    # dropped kerb, which is why the path does not simply stop at tarmac.
    span(18, 1, 30, ":")
    span(19, 1, 30, ",")
    span(20, 1, 30, ",")
    span(21, 1, 30, ":")
    span(22, 1, 30, ",")
    span(23, 1, 30, ":")
    span(19, 1, 13, "-")
    span(19, 17, 30, "-")
    span(19, 14, 16, ",")
    span(20, 14, 16, ",")
    span(22, 14, 16, ":")         # the dropped kerb where the path meets the lane
    return ["".join(r) for r in rows]


def load_layout():
    if os.path.exists(LAYOUT):
        rows = [line for line in read(LAYOUT).splitlines() if line.strip()]
        if len(rows) != H or any(len(r) != W for r in rows):
            raise SystemExit("wessex_court_layout.txt is not %d x %d" % (W, H))
        return rows
    return build_layout()


# ---------------------------------------------------------------------------------------------------
# The cut: paint the frame, refuse an illegal cell, dedupe cells into tiles.

def paint_frame(layout):
    frame = [[None] * W for _ in range(H)]
    for y, line in enumerate(layout):
        for x, glyph in enumerate(line):
            if glyph not in GLYPHS:
                raise SystemExit("layout glyph %r at (%d,%d) is not in the glyph table" % (glyph, x, y))
            variants = VARIANT_CHANCE[glyph]
            variant = hsh(x, y, 1) % variants if variants > 1 else 0
            frame[y][x] = (glyph, variant, PAINTER[glyph](variant))
    return frame


def verify_cells(frame):
    used = set()
    for y in range(H):
        for x in range(W):
            glyph, variant, g = frame[y][x]
            colours = {c for row in g for c in row if c is not None}
            used |= colours
            opaque = all(c is not None for row in g for c in row)
            if not opaque:
                raise SystemExit("glyph %r variant %d at (%d,%d) is not opaque: an above plane tile that lets the "
                                 "backdrop through draws a black hole over the walker" % (glyph, variant, x, y))
            if len(colours - {"ink"}) > 3:
                raise SystemExit("glyph %r variant %d at (%d,%d) spends %d colours besides the backdrop"
                                 % (glyph, variant, x, y, len(colours - {"ink"})))
    if len(used) > 25:
        raise SystemExit("the sheet spends %d colours, the cap is 25" % len(used))
    return sorted(used)


def verify_extras(tiles, used):
    """The appended car park tiles obey the same rules, and spend no colour the court's own set does not."""
    for glyph, variant, g in tiles:
        if glyph not in EXTRA_GLYPHS:
            continue
        colours = {c for row in g for c in row if c is not None}
        if any(c is None for row in g for c in row):
            raise SystemExit("extra glyph %r is not opaque" % glyph)
        if len(colours - {"ink"}) > 3:
            raise SystemExit("extra glyph %r spends %d colours besides the backdrop" % (glyph, len(colours - {"ink"})))
        if colours - set(used):
            raise SystemExit("extra glyph %r spends %s, which the court's set does not carry" % (glyph, sorted(colours - set(used))))


def cut(frame):
    """Unique cells, in scan order, as {key: (gid, glyph, variant)} and the map's tile rows."""
    order = {}
    tiles = []
    grid = []
    for y in range(H):
        row = []
        for x in range(W):
            glyph, variant, g = frame[y][x]
            key = tuple(tuple(r) for r in g)
            if key not in order:
                order[key] = len(tiles)
                tiles.append((glyph, variant, g))
            row.append(CHARS[order[key]])
        grid.append("".join(row))
    # ART-OSM-CARPARK: the car park's glyphs follow the court's own tiles, so every court gid is unchanged.
    for glyph in EXTRA_GLYPHS:
        g = PAINTER[glyph](0)
        key = tuple(tuple(r) for r in g)
        if key not in order:
            order[key] = len(tiles)
            tiles.append((glyph, 0, g))
    return tiles, grid, order


def rgb(role):
    return NES_CACHE[ROLE[role]]


NES_CACHE = nes()


def sheet_image(tiles):
    cols = 16
    rows = (len(tiles) + cols - 1) // cols
    im = Image.new("RGBA", (cols * TILE, rows * TILE), (0, 0, 0, 0))
    for i, (_glyph, _variant, g) in enumerate(tiles):
        ox, oy = (i % cols) * TILE, (i // cols) * TILE
        for y in range(TILE):
            for x in range(TILE):
                role = g[y][x]
                if role is None:
                    continue
                im.putpixel((ox + x, oy + y), rgb(role) + (255,))
    return im, cols, rows


def frame_image(frame):
    """The whole map composited: ground, then the courtyard paving under every above plane cell, then above."""
    im = Image.new("RGB", (W * TILE, H * TILE), rgb("ink"))
    under = None
    for y in range(H):
        for x in range(W):
            glyph, _variant, g = frame[y][x]
            if GLYPHS[glyph][3] == "above":
                continue
            for py in range(TILE):
                for px in range(TILE):
                    role = g[py][px]
                    if role is None:
                        continue
                    im.putpixel((x * TILE + px, y * TILE + py), rgb(role))
    for y in range(H):
        for x in range(W):
            glyph, variant, g = frame[y][x]
            if GLYPHS[glyph][3] == "above":
                if under is None:
                    under = PAINTER["."](0)
                for py in range(TILE):
                    for px in range(TILE):
                        role = under[py][px]
                        if role is not None:
                            im.putpixel((x * TILE + px, y * TILE + py), rgb(role))
    for y in range(H):
        for x in range(W):
            glyph, _variant, g = frame[y][x]
            if GLYPHS[glyph][3] != "above":
                continue
            for py in range(TILE):
                for px in range(TILE):
                    role = g[py][px]
                    if role is None:
                        continue
                    im.putpixel((x * TILE + px, y * TILE + py), rgb(role))
    return im


# ---------------------------------------------------------------------------------------------------
# The data files.

def classes_doc(tiles):
    cls = {}
    for i, (glyph, variant, _g) in enumerate(tiles):
        name, solid, _legend, plane, base = GLYPHS[glyph]
        cls[CHARS[i]] = {
            "index": i,
            "name": "%s_%d" % (name, variant),
            "solid": bool(solid),
            "walkable": not solid,
            "trigger": glyph == "D",
            "plane": plane,
            "under": -1,
            "base": GLYPHS[base][0] if base else "",
        }
    return {"format": 1, "kind": "tile_classes", "name": "wessex_court",
            "sheet": "assets/tiles/wessex_court/wessex_court_tiles.png", "columns": 16,
            "card": CARD, "glyphs": {g: {"name": v[0], "solid": v[1], "legend": v[2], "plane": v[3]}
                                     for g, v in GLYPHS.items()},
            "classes": cls}


def gml_block(tiles):
    lines = [BEGIN,
             "/// The Wessex Lane courtyard rows (the S1 approach map, card PP-INTRO t_def3d8fc): gid is the class",
             "/// index in data\\tile_classes_wessex_court.json. Every tile is opaque, the above plane included, so no under",
             "/// gid is needed: a tree paints its own grass and the sign its own paving, and the walker passes behind the",
             "/// object because the above plane draws after him. tests\\test_wessex_court.py pins these rows to the class file.",
             "function pp_map_tile_rows_wessex_court() {",
             "    return ["]
    for i, (glyph, variant, _g) in enumerate(tiles):
        name, _solid, _legend, plane, _base = GLYPHS[glyph]
        plane_macro = {"ground": "PP_TILE_PLANE_GROUND", "props": "PP_TILE_PLANE_PROPS",
                       "above": "PP_TILE_PLANE_ABOVE"}[plane]
        under_expr = "-1"
        lines.append('        { ch: "%s", gid: %d, plane: %s, group: "", under: %s }%s  // %s_%d'
                     % (CHARS[i].replace('"', '\\"'), i, plane_macro, under_expr,
                        "," if i < len(tiles) - 1 else " ", name, variant))
    lines += ["    ];", "}", END]
    return "\n".join(lines)


def halls_block():
    doc = json.loads(read(os.path.join(SHEET_DIR, "halls_tiles.json")))
    begin = "// HALLS-ROWS BEGIN (generated by tools/make_wessex_court.py from halls_tiles.json)"
    end = "// HALLS-ROWS END"
    lines = [begin,
             "/// The Montefiore room rows (wessex_lane_montefiore, ART-B-MAPS): gid is the tile index in",
             "/// game\\sprites_src\\env\\halls\\halls_tiles.json and every tile is opaque ground, because the room was",
             "/// drawn as one frame and cut. tests\\test_wessex_court.py pins these rows to the manifest.",
             "function pp_map_tile_rows_halls() {",
             "    return ["]
    tiles = doc["tiles"]
    for i, tile in enumerate(tiles):
        ch = tile["character"].replace("\\", "\\\\").replace('"', '\\"')
        lines.append('        { ch: "%s", gid: %d, plane: PP_TILE_PLANE_GROUND, group: "", under: -1 }%s  // %s'
                     % (ch, tile["index"], "," if i < len(tiles) - 1 else " ", tile["name"]))
    lines += ["    ];", "}", end]
    return "\n".join(lines)


def map_row(tiles, grid, layout):
    # The legend is keyed by the tile CHARACTER the cut assigned, because that is what the map's tile grid
    # carries: a legend keyed by the layout glyph would be a legend for a file nobody reads.
    legend = {CHARS[i]: GLYPHS[glyph][2] for i, (glyph, _variant, _g) in enumerate(tiles)}
    collision = []
    for y, line in enumerate(layout):
        collision.append("".join("1" if GLYPHS[g][1] else "0" for g in line))
    used = sorted({ROLE[c] for (_glyph, _variant, g) in tiles for row in g for c in row if c})
    return {
        "id": MAP_ID,
        "name": "S1 APPROACH: Montefiore Halls, Wessex Lane",
        "width": W,
        "height": H,
        "tileset": SHEET_NAME,
        "room_palette": ROOM_PALETTE,
        "music": "PP-05",
        "tile_legend": legend,
        "tiles": grid,
        "collision": collision,
        "palette_indices": used,
        "spawns": {"start": {"x": 15, "y": 21}, "from_room": {"x": 5, "y": 6}},
        "triggers": [
            {"x": 5, "y": 5, "kind": "map", "id": "wessex_lane_montefiore",
             "spawn": "from_court", "once": False, "condition": ""},
            # The walk onto the lawn: the second beat of the intro. s1_courtyard_play is written by
            # tools/wire_s1_approach.py; the map only names the scene and where it starts.
            {"x": 15, "y": 10, "kind": "scene", "id": "s1_courtyard_play",
             "once": True, "condition": ""}
        ],
        "actors": [],
    }


def palette_entries(used):
    """The room palette set this tool owns: exactly the roles the sheet spends, in declaration order, so the set and
    the sheet cannot disagree about a colour, plus the two roles the set must carry without drawing them.

    Card PP-CUTSCENE-REAL (t_83c3840b): `text`. A set that does not name it draws a dialogue box's words as
    PP_COLOUR_MISSING, and this set serves rooms that say lines.

    Card t_16be17dc: `dim`. `pp_map_kind_colour` draws the door and hatch fallback in it, and appearance only resolves
    if EVERY set names it, so every set carries it. Neither `text` nor `dim` is a sheet colour (the sheet paints no
    words and no fallback), so neither is in the map's `palette_indices`; declaring them is what the cap is spent on,
    and it is why the sheet itself now spends fifteen entries instead of sixteen.
    """
    roles = [role for role in ROLE if role in set(used)]
    for extra in ("text", "dim"):
        if extra not in roles:
            roles.append(extra)
    return [
        {"id": ROOM_PALETTE,
         "note": "the Montefiore courtyard in daylight: brown brick, grey concrete and tarmac, two greens "
                 "of hedge and lawn, the lit glass of the entrance and the gold of its sign",
         "roles": roles}
    ]


def splice_sets(text, entries):
    """Replace each set this tool owns by id and leave every set it does not own byte for byte alone.

    Card t_16be17dc: `halls_carpark_day` lives in the same file and is written by `tools/make_car_park.py`. A writer
    that rebuilt the list would delete it, and the car park's row would then name a set the file no longer carries, so
    the splice is per id. The last three lines are the guard: a text that lost a set it did not write is refused
    rather than written, because a `--check` that has quietly deleted another room's colours is worse than a divergence.
    """
    owned = set(entry["id"] for entry in entries)
    had = re.findall(r'\n      "id": "([a-z0-9_]+)"', text)
    out = text
    for entry in entries:
        out = splice_set(out, entry)
    now = set(re.findall(r'\n      "id": "([a-z0-9_]+)"', out))
    lost = sorted(set_id for set_id in had if set_id not in owned and set_id not in now)
    if lost:
        raise SystemExit("the palette splice lost sets it does not own: %s" % ", ".join(lost))
    return out


def page_text(tiles, used):
    lines = ["# WESSEX COURT TILES: the S1 approach sheet",
             "",
             "Drawn by `tools/make_wessex_court.py` for card %s. Do not edit by hand: rerun the tool." % CARD,
             "",
             "The sheet is `wessex_court_tiles.png`, %d cells of 16 x 16 on a 16 wide grid, %d tiles used."
             % (len(tiles), len(tiles)),
             "The layout it cuts is `tools/wessex_court_layout.txt`; the map is `%s`." % MAP_ID,
             "",
             "## Basis",
             "",
             "Footprints and order: OpenStreetMap contributors, ODbL 1.0, `data/maps/osm/wessex_lane_montefiore_area.json`",
             "(Overpass extract, 2026-11-20). Colours: `data/maps/osm/wessex_refs/`, two Geograph photographs under",
             "CC BY-SA 2.0, each with its Commons metadata; the bridge from their pixels to a 2C02 entry is below.",
             "",
             "Attribution, as the licence asks: *Montefiore halls of residence* by Hugh Venables (Geograph 1974863), and",
             "*University of Southampton Halls of Residence, Swaythling* by Robin Stott (Geograph 4771489), both",
             "CC BY-SA 2.0. Only their colours were measured; no pixel of either is in this sheet.",
             "",
             "## Colours are roles, not hex",
             "",
             "| role | 2C02 entry | hex | where it comes from |",
             "|---|---|---|---|"]
    why = {
        "ink": "the shared backdrop $0F", "paper": "window frames, white paint, the sign plate",
        "grey_3": "the tarmac, 93.3 percent of the photograph's ground band",
        "grey_4": "concrete in shadow", "grey_5": "lit concrete and the kerb",
        "sea_1": "the deep shade: joints, glass in shadow", "sea_3": "the sky in the glass of a window",
        "blood_3": "the dark brick around a window",
        "blood_4": "the brick face, 17.3 percent of the building band of the photograph",
        "stone_2": "the mortar and the dark wood", "moss_1": "hedge shadow and the bin body",
        "moss_2": "the lawn", "moss_3": "the lit leaf", "gold_2": "painted metal",
        "gold_4": "the lit doorway and the sign lettering",
    }
    for role in sorted(ROLE):
        entry = ROLE[role]
        lines.append("| `%s` | $%02X | %s | %s |" % (role, entry, "#%02x%02x%02x" % NES_CACHE[entry], why[role]))
    lines += ["", "The sheet spends %d of the 25 colours a screen may carry (spec 13)." % len(used), "",
              "## The tiles", "", "| # | char | name | plane | solid | roles |", "|---|---|---|---|---|---|"]
    for i, (glyph, variant, g) in enumerate(tiles):
        name, solid, _legend, plane, _base = GLYPHS[glyph]
        roles = sorted({c for row in g for c in row if c and c != "ink"})
        lines.append("| %d | `%s` | `%s_%d` | %s | %s | %s |"
                     % (i, CHARS[i], name, variant, plane, "yes" if solid else "no",
                        " ".join("`%s`" % r for r in roles)))
    lines += ["", "A tile draws at most three colours besides the backdrop; the cut refuses a fourth, so the",
              "NES attribute rule is a build error and not a review note.", ""]
    return "\n".join(lines)


def splice_room(text, room_id, room):
    """Replace one room object in the maps file by id, or append it, leaving every other byte alone."""
    pattern = re.compile(r',\s*\{\s*"id":\s*"%s".*?\n    \}' % re.escape(room_id), re.S)
    body = json.dumps(room, indent=2)
    body = "\n".join("    " + line for line in body.splitlines())
    match = pattern.search(text)
    if match:
        return text[:match.start()] + ",\n" + body + text[match.end():]
    end = text.rfind("\n  ]")
    if end < 0:
        raise SystemExit("maps file has no closing maps array")
    return text[:end] + ",\n" + body + text[end:]


def add_room_exit(text):
    """Give the Montefiore room its way back: a from_court spawn and a door at the door the room draws.

    The room row is ART-B-MAPS art and stays as it is. What this adds is the way through it, and it goes where the
    art puts the door: `tools/art/make_style_b_places.py` draws that door with `draw_halls_door(f, 112, 48, 48, 96)`,
    which is tiles x 7..9 and y 3..8, with a floor threshold strip at y 144..146, so the tile under the door is
    (8, 9). The trigger sits on that threshold and the arrival sits one tile inside it, at (8, 10), the same shape
    the courtyard uses (its door trigger is one tile from its `from_room` spawn).

    Card t_d7ed6d3e: the exit used to be a bare floor tile at (7, 14) on the room's bottom edge, which no player
    could find and which no door art marked, and the room's own drawn door led nowhere. The room's `tile_legend`
    now calls the door block `door` (make_style_b_places.map_row marks it), so the drawn door and the way out are
    the same tiles. Idempotent: a row that already carries both is left alone.
    """
    pattern = re.compile(r'("id": "wessex_lane_montefiore",.*?\n    \})', re.S)
    match = pattern.search(text)
    if not match:
        raise SystemExit("data/maps/all.json has no wessex_lane_montefiore room to give an exit")
    block = match.group(1)
    rows = []
    if '"from_court"' not in block:
        rows.append('        {\n          "x": 8,\n          "y": 9,\n          "kind": "map",\n'
                    '          "id": "wessex_lane_montefiore_court",\n          "spawn": "from_room",\n'
                    '          "once": false,\n          "condition": ""\n        }')
    if '"s1_room_play"' not in block:
        rows.append('        {\n          "x": 7,\n          "y": 12,\n          "kind": "scene",\n'
                    '          "id": "s1_room_play",\n          "once": true,\n          "condition": ""\n        }')
    new_block = block.replace(
        '"spawns": {\n        "start": {\n          "x": 7,\n          "y": 13\n        }\n      }',
        '"spawns": {\n        "start": {\n          "x": 7,\n          "y": 13\n        },\n'
        '        "from_court": {\n          "x": 8,\n          "y": 10\n        }\n      }')
    if rows:
        # Append the missing rows after the last trigger row, keeping the existing rows untouched.
        new_block, _n = re.subn(r'(\n        \}\n      \])', "\n        },\n" + ",\n".join(rows) + "\n      ]",
                           new_block, count=1)
        if _n != 1:
            raise SystemExit("wessex trigger append pattern not found")
    return text[:match.start()] + new_block + text[match.end():]


def splice_set(text, entry):
    """Replace the room palette set with this id, or append it. The set is generated, so a stale one is a bug."""
    body = json.dumps(entry, indent=2)
    body = "\n".join("    " + line for line in body.splitlines())
    pattern = re.compile(r'\n    \{\n      "id": "%s",.*?\n    \}' % re.escape(entry["id"]), re.S)
    match = pattern.search(text)
    if match:
        return text[:match.start(0)] + "\n" + body + text[match.end(0):]
    end = text.rfind("\n  ]")
    if end < 0:
        raise SystemExit("room palettes file has no closing sets array")
    return text[:end] + ",\n" + body + text[end:]


def splice_block(text, block, begin, end_marker):
    nl = "\r\n" if "\r\n" in text else "\n"
    block = block.replace("\n", nl)
    if begin in text:
        _new, _n = re.subn(re.escape(begin) + r".*?" + re.escape(end_marker), lambda m: block, text, flags=re.S)
        if _n != 1:
            raise SystemExit("wessex block replacement not found")
        return _new
    anchor = "/// Build one set's lookup"
    if anchor not in text:
        raise SystemExit("pp_map_tile.gml has no anchor comment to insert the rows before")
    return text.replace(anchor, block + nl + nl + anchor, 1)


def report(tiles, used, grid, collision):
    walkable = sum(row.count("0") for row in collision)
    return {
        "card": CARD, "map": MAP_ID, "size": [W, H], "tile_size": TILE,
        "world_pixels": [W * TILE, H * TILE],
        "tiles": len(tiles), "colours": len(used), "colours_entries": used,
        "walkable_tiles": walkable, "blocked_tiles": W * H - walkable,
        "spawn": {"x": 15, "y": 21}, "door": {"x": 5, "y": 5},
    }


def main():
    check = "--check" in sys.argv
    if "--relayout" in sys.argv:
        with io.open(LAYOUT, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(build_layout()) + "\n")
        print("make_wessex_court: layout rewritten from build_layout()")
        return 0
    layout = load_layout()
    frame = paint_frame(layout)
    used = verify_cells(frame)
    tiles, grid, order = cut(frame)
    verify_extras(tiles, used)
    sheet, cols, rows = sheet_image(tiles)
    doc_classes = classes_doc(tiles)
    room = map_row(tiles, grid, layout)
    frame_im = frame_image(frame)

    text_maps = read(MAPS)
    text_gml = read(GML)
    text_rooms = read(ROOMS)
    new_maps = splice_room(text_maps, MAP_ID, room)
    new_maps = add_room_exit(new_maps)
    new_rooms = splice_sets(text_rooms, palette_entries(used))
    new_gml = splice_block(text_gml, gml_block(tiles), BEGIN, END)
    new_gml = splice_block(new_gml, halls_block(), "// HALLS-ROWS BEGIN", "// HALLS-ROWS END")

    sidecar = {
        "format": 1, "kind": "tileset", "name": SHEET_NAME, "image": SHEET_NAME + ".png",
        "card": CARD + ": the Wessex Lane courtyard set, cut from one drawn frame by "
                        "tools/make_wessex_court.py, glyph to index in data/tile_classes_wessex_court.json",
        "columns": cols, "rows": rows, "frames": len(tiles), "frame_w": TILE, "frame_h": TILE,
        "imagewidth": cols * TILE, "imageheight": rows * TILE, "tilecount": len(tiles),
        "tile_size": TILE, "margin": 0, "spacing": 0,
        "backdrop": {"entry": ROLE["ink"], "hex": "#000000"},
        "role_entries": {role: ROLE[role] for role in ROLE if role in set(used)},
        "map": MAP_ID, "room_palette": ROOM_PALETTE,
        "rule": "NES: one shared backdrop $0F, a 16x16 area carries at most three colours besides it, at "
                "most 25 colours on screen; every pixel is a 2C02 output",
    }
    buf = io.BytesIO()
    sheet.save(buf, "PNG")
    png = buf.getvalue()
    texts = {
        CLASSES: json.dumps(doc_classes, indent=2) + "\n",
        SIDECAR: json.dumps(sidecar, indent=2) + "\n",
        PAGE: page_text(tiles, used),
        LAYOUT: "\n".join(layout) + "\n",
    }
    # The report is a preview, not a build input: output/ is gitignored, so a checkout has no copy of it and a --check
    # that demanded one would fail on every clean tree.
    previews = {os.path.join(OUT, "report.json"):
                json.dumps(report(tiles, used, grid, collision_check(layout)), indent=2) + "\n"}
    frame_3x = frame_im.resize((frame_im.width * 3, frame_im.height * 3), Image.NEAREST)
    sheet_3x = sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST)

    if check:
        stale = []
        have = open(SHEET, "rb").read() if os.path.exists(SHEET) else b""
        if have != png:
            stale.append("sheet")
        if os.path.exists(COPY) and open(COPY, "rb").read() != png:
            stale.append("copy")
        for path, body in texts.items():
            if not os.path.exists(path) or read(path) != body:
                stale.append(os.path.relpath(path, ROOT))
        if new_maps != text_maps:
            stale.append("data/maps/all.json")
        if new_rooms != text_rooms:
            stale.append("data/room_palettes.json")
        if new_gml != text_gml:
            stale.append("pp_map_tile.gml")
        print("STALE: " + ", ".join(stale) if stale else "wessex court is current")
        return 1 if stale else 0

    for path in (SHEET, COPY):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(png)
    os.makedirs(OUT, exist_ok=True)
    frame_im.save(os.path.join(OUT, "frame_1x.png"))
    frame_3x.save(os.path.join(OUT, "frame_3x.png"))
    sheet_3x.save(os.path.join(OUT, "sheet_3x.png"))
    if not os.path.exists(LAYOUT):
        with io.open(LAYOUT, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(layout) + "\n")
    for path, body in texts.items():
        if path == LAYOUT:
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(body)
    for path, body in previews.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(body)
    if new_maps != text_maps:
        with io.open(MAPS, "w", encoding="utf-8", newline="") as handle:
            handle.write(new_maps)
    if new_rooms != text_rooms:
        with io.open(ROOMS, "w", encoding="utf-8", newline="") as handle:
            handle.write(new_rooms)
    if new_gml != text_gml:
        with io.open(GML, "w", encoding="utf-8", newline="") as handle:
            handle.write(new_gml)
    print("make_wessex_court: %d tiles, %d colours, %d walkable of %d, map %s written"
          % (len(tiles), len(used), sum(row.count("0") for row in room["collision"]), W * H, MAP_ID))
    return 0


def collision_check(layout):
    return ["".join("1" if GLYPHS[g][1] else "0" for g in line) for line in layout]


if __name__ == "__main__":
    sys.exit(main())
