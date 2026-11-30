#!/usr/bin/env python3
"""make_style_b_places.py: the places of the new scenes, drawn in art direction B (late NES polish).

Card ART-B-MAPS (t_d0566ebc). Nayil picked direction B on 2026-10-26 19:00: bold dark outlines, three tone
shading lit from the top left, detailed tiles. The reference for line weight, shading and palette use is the B
frame of `tools/art/make_art_target.py`, `output/art_target/frame_B_256x240.png`, which is also the only
definition of what the Montefiore halls room looks like.

What this tool draws, and how:

1. Each place is drawn ONCE as a full frame of role names, at 16 px per tile, and then cut into 16x16 tiles.
   The frame is the art, so the tiles cannot drift from the place they came from: the cut is a partition, not a
   second drawing. Every tile carries the background palette of the cell it came from, and the cut REFUSES a
   cell whose roles are not inside one palette plus the shared backdrop, so the NES attribute rule is a build
   error and not a review note.
2. A tile is a name when it is unique in the frame. Repeated cells share one tile and one character, which is
   what keeps the sheet small and the map readable.

The two places this tool draws:

    wessex_lane_montefiore   the Montefiore halls room of scene s1_move_in, 16 x 15 tiles, one screen, built
                             from the B frame's own geometry (window at 16,32 and 160,32 of 80x72, door at
                             112,48 of 48x96, clock at 96,16, rug, boards) with the two legibility fixes of
                             knowledge/ART-STYLE.md section 7: the carton is two visibly different sized boxes
                             with a visible top face and a tape line, and the chair's uprights and legs are 2 px
                             solid.
    southampton_high_street  the walk south of scene s2_high_street, 16 x 30 tiles: brick frontage and shop
                             fronts on both sides, pavement, kerb, a wet road with lane dashes, lamps, puddles
                             and the rain the scene calls for.

The third place of the card, southampton_town_quay_storm, is NOT drawn here: its sheet is the quay's own twenty
tiles under the storm flag in tools/art/make_quay_tiles.py, and this tool only writes its map row (see STORM).

Outputs:

    game/sprites_src/env/halls/halls_tiles.png + .json + TILES.md
    game/sprites_src/env/street/street_tiles.png + .json + TILES.md
    data/maps/all.json                        the two drawn rows plus the storm row, appended or replaced by id
    data/room_palettes.json                   the three room palette sets, appended
    output/art_b/ART-B-MAPS/<place>_after_frame.png      the drawn frame at 1x
    output/art_b/ART-B-MAPS/<place>_after_sheet_3x.png   the unique tiles at 3x
    output/art_b/ART-B-MAPS/<place>_before_after_3x.png  before on top, after under it, labelled
    output/art_b/ART-B-MAPS/report.json                  every number below

Usage:
    python tools/art/make_style_b_places.py --report     measure and print, write nothing
    python tools/art/make_style_b_places.py              draw everything and write it
    python tools/art/make_style_b_places.py --check      exit 1 if a written PNG is stale
"""

from __future__ import annotations

import argparse
import json
import os
import string
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ENV_DIR = os.path.join(ROOT, "game", "sprites_src", "env")
MAPS_JSON = os.path.join(ROOT, "data", "maps", "all.json")
ROOM_PALETTES = os.path.join(ROOT, "data", "room_palettes.json")
OUT_DIR = os.path.join(ROOT, "output", "art_b", "ART-B-MAPS")
TILE = 16

CARD = "ART-B-MAPS (t_d0566ebc)"

# -----------------------------------------------------------------------------------------------------------------
# The palette bridge: role name -> the Ricoh 2C02 entry that reads as that role.
#
# data/palette.json names design colours by hue family and level; its hexes are NOT 2C02 outputs. The audit's
# authority on a colour is data/nes_palette.json, so every role this tool draws is resolved here to one entry of
# that file, and the bridge is written into every manifest so a reader can audit the mapping instead of trusting
# it. The first eleven rows are the bridge make_quay_tiles.py already carries for the quay set, unchanged, so the
# storm variant speaks the same language as the night set it replaces.

ROLE_ENTRY = {
    "ink": (15, "the canonical black $0F, the shared backdrop of every area"),
    "grey_4": (0, "$00 #7c7c7c, the one neutral mid grey in the 2C02: plaster in shade and wet stone"),
    "grey_5": (16, "$10 #bcbcbc, the lighter neutral: lit plaster and a wet slab's sheen"),
    "grey_3": (45, "$2D #787878, the darker neutral the road's tarmac spends"),
    "paper": (32, "$20 #f8f8f8, the white of a mullion, lane paint and a shirt"),
    "sea_1": (12, "$0C #004058, the darkest cool output: joints, shadow, deep water"),
    "sea_2": (28, "$1C #008888, the harbour's mid swell"),
    "sea_3": (33, "$21 #3cbcfc, azure: the shaded sky in a window"),
    "sea_4": (49, "$31 #a4e4fc, pale azure: the lit sky in a window"),
    "blood_3": (7, "$07 #881400, the dark brick face and iron after dark"),
    "stone_2": (8, "$08 #503000, the brown one step under brick: mortar, joints, dark wood"),
    "blood_4": (23, "$17 #e45c10, the brick face under the lamp and painted rail"),
    "gold_2": (24, "$18 #ac7c00, the olive gold of a board in the middle of its ramp"),
    "gold_4": (40, "$28 #f8b800, pale gold: a lit board and lamp glass"),
    "gold_5": (56, "$38 #f8d878, the hot core of a window and lit lettering"),
}

# The four background palettes of each place: three roles each, one shared backdrop. A tile draws from exactly
# one of them, so no 16x16 area can carry a fourth colour besides the backdrop.
#
# The halls room's door, in frame pixels: x, y, width, height. `draw_halls` draws it with this rectangle and
# `map_row` marks the tiles it covers as `door` in the map row, so the art and the way through cannot drift apart
# (card t_d7ed6d3e: they had, and the room's one drawn door led nowhere while the exit was a bare floor tile).
HALLS_DOOR = (112, 48, 48, 96)

PLACES = {
    "halls": {
        "map_id": "wessex_lane_montefiore",
        "name": "S1 MOVE-IN: Wessex Lane Halls, Montefiore",
        "room_palette": "halls_day",
        "set_note": "the Montefiore halls room in daylight: cold plaster, pale boards, the sky in two windows",
        "dir": "halls",
        "sheet": "halls_tiles",
        "width": 16,
        "height": 15,
        "frame": [16, 15],
        "groups": [
            ("bg0_hall_wall", ["grey_4", "grey_5", "paper"],
             "cold plaster, the dado rail, the skirting and the door: one grey ramp, lit from the top left"),
            ("bg1_hall_glass", ["sea_3", "sea_4", "paper"],
             "the window: the frame in paper, the lit sky in pale azure, the shaded sky in azure"),
            ("bg2_hall_floor", ["stone_2", "gold_2", "gold_4"],
             "the boards, the rug, the cartons and the chair: one warm ramp so the floor spends one group"),
        ],
        "set_roles": ["ink", "paper", "dim", "text", "grey_4", "grey_5", "sea_3", "sea_4",
                      "gold_2", "gold_4", "stone_2"],
        "music": "PP-05",
    },
    "street": {
        "map_id": "southampton_high_street",
        "name": "S2 HIGH STREET: Southampton, rain getting serious",
        "room_palette": "street_rain",
        "set_note": "the high street in the rain: wet stone, brick frontage, a wet road and two lit windows",
        "dir": "street",
        "sheet": "street_tiles",
        "width": 16,
        "height": 30,
        "frame": [16, 30],
        "groups": [
            ("bg0_street_stone", ["grey_4", "grey_5", "sea_1"],
             "wet paving and the kerb, with the puddles in the same cool ramp"),
            ("bg1_street_brick", ["blood_3", "stone_2", "blood_4"],
             "the brick frontage, its mortar, doors and the wood of a shop front"),
            ("bg2_street_glass", ["sea_3", "sea_4", "paper"],
             "shop windows and the sky above the roofline"),
            ("bg3_street_road", ["grey_3", "grey_5", "paper"],
             "the road: tarmac, wet kerb sheen and lane paint in paper"),
        ],
        "set_roles": ["ink", "paper", "dim", "text", "grey_3", "grey_4", "grey_5", "sea_1",
                      "blood_3", "blood_4", "stone_2", "sea_3", "sea_4"],
        "music": "PP-05",
    },
}

# The hurricane block is not drawn here: its sheet is the quay vocabulary under the storm flag, drawn by
# tools/art/make_quay_tiles.py, so the same twenty characters, indices and water animation already exist and the
# storm map is a copy of the surveyed grid rather than a second tile table. What this tool owns is its map row.
STORM = {
    "map_id": "southampton_town_quay_storm",
    "name": "S3 HURRICANE: Town Quay, the storm block",
    "room_palette": "quay_storm",
    "set_note": ("the Town Quay under the storm: no bright glint, whitecaps in the brightest teal, rain on "
                 "every outdoor tile, wind bent chain and a leaning lamp"),
    "dir": "quay_storm",
    "sheet": "quay_storm_tiles",
    "width": 53,
    "height": 56,
    "set_roles": ["ink", "paper", "dim", "text", "grey_4", "grey_5", "sea_1", "sea_2", "sea_4",
                  "blood_3", "blood_4", "stone_2", "gold_4", "gold_5"],
    "music": "PP-03",
    "drawn_by": "tools/art/make_quay_tiles.py",
}


class ArtError(Exception):
    """A rule of this tool failed. The message names the cell, so the fix is mechanical."""


# -----------------------------------------------------------------------------------------------------------------
# A frame of role names. The backdrop is the default fill.

class Frame:
    def __init__(self, width, height, fill="ink"):
        self.w = width
        self.h = height
        self.px = [[fill] * width for _ in range(height)]

    def put(self, x, y, role):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = role

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def rect(self, x0, y0, x1, y1, role):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.put(x, y, role)

    def hline(self, x0, x1, y, role):
        self.rect(x0, y, x1, y, role)

    def vline(self, x, y0, y1, role):
        self.rect(x, y0, x, y1, role)

    def frame_ring(self, x0, y0, x1, y1, role, thickness=1):
        for i in range(thickness):
            self.hline(x0 + i, x1 - i, y0 + i, role)
            self.hline(x0 + i, x1 - i, y1 - i, role)
            self.vline(x0 + i, y0 + i, y1 - i, role)
            self.vline(x1 - i, y0 + i, y1 - i, role)

    def box(self, x0, y0, x1, y1, pal, edge=1, lit=True):
        """A block of furniture: mid fill, a lit top and left edge, a dark bottom and right edge."""
        self.rect(x0, y0, x1, y1, pal["mid"])
        for i in range(edge):
            if lit:
                self.hline(x0 + i, x1 - i, y0 + i, pal["light"])
                self.vline(x0 + i, y0 + i, y1 - i, pal["light"])
            self.hline(x0 + i, x1 - i, y1 - i, pal["dark"])
            self.vline(x1 - i, y0 + i, y1 - i, pal["dark"])


def role_palette(groups, name):
    """The roles of one group as a dict with light, mid and dark, read off the explicit ramp table.

    The group lists are the palette's slot order, which is what the manifest and the GML table need; the ramp is
    the ORDER THE EYE READS, and the two are not the same list: the quay's stone group lists its darkest role
    third. So a ramp is named here rather than guessed from a position.
    """
    for group, roles, _note in groups:
        if group == name:
            dark, mid, light = GROUP_RAMP[name]
            return {"light": light, "mid": mid, "dark": dark, "roles": roles}
    raise ArtError("no group named %s" % name)


# dark, mid, light: the three tones of each group, in the order the shading is judged by.
GROUP_RAMP = {
    "bg0_hall_wall": ("grey_4", "grey_5", "paper"),
    "bg1_hall_glass": ("sea_3", "sea_4", "paper"),
    "bg2_hall_floor": ("stone_2", "gold_2", "gold_4"),
    "bg0_street_stone": ("sea_1", "grey_4", "grey_5"),
    "bg1_street_brick": ("stone_2", "blood_3", "blood_4"),
    "bg2_street_glass": ("sea_3", "sea_4", "paper"),
    "bg3_street_road": ("grey_3", "grey_5", "paper"),
    "bg0_storm_stone": ("sea_1", "grey_4", "grey_5"),
    "bg1_storm_water": ("sea_1", "sea_2", "paper"),
    "bg2_storm_brick": ("stone_2", "blood_3", "blood_4"),
    "bg3_storm_lamp": ("stone_2", "gold_4", "gold_5"),
}


# -----------------------------------------------------------------------------------------------------------------
# The Montefiore halls room, built from the B frame's geometry.

def draw_halls(width, height, groups):
    wall = role_palette(groups, "bg0_hall_wall")
    glass = role_palette(groups, "bg1_hall_glass")
    floor = role_palette(groups, "bg2_hall_floor")
    f = Frame(width, height)

    # The ceiling: a lit band, a mid field and one dark line where it meets the wall.
    f.rect(0, 0, width - 1, 7, wall["mid"])
    f.rect(0, 0, width - 1, 2, wall["light"])
    f.hline(0, width - 1, 3, wall["mid"])
    f.hline(0, width - 1, 7, wall["dark"])

    # The wall: one 16 px band per attribute row, lit along the top row of the band and dark along its last,
    # which is the three tone shading the direction asks for at tile scale.
    f.rect(0, 8, width - 1, 143, wall["mid"])
    for base in range(16, 144, 16):
        f.hline(0, width - 1, base, wall["light"])
        f.hline(0, width - 1, base + 15, wall["dark"])
    # A deliberate plaster stipple on the fixed 16 px lattice: one pixel per area, always the same pixel inside
    # the cell, so the wall repeats as a surface and never reads as noise (the dither count is measured and must
    # stay at zero, and a phase shifted stipple would also make every wall cell a different tile).
    for ay in range(1, 9):
        for ax in range(width // TILE):
            f.put(ax * TILE + 5, ay * TILE + 9, wall["dark"])
            f.put(ax * TILE + 11, ay * TILE + 4, wall["mid"])
    # The dado rail at hip height and the skirting at the floor line.
    f.rect(0, 112, width - 1, 119, wall["light"])
    f.hline(0, width - 1, 120, wall["dark"])
    f.hline(0, width - 1, 121, wall["mid"])
    f.rect(0, 136, width - 1, 141, wall["light"])
    f.hline(0, width - 1, 142, wall["dark"])
    f.hline(0, width - 1, 143, wall["dark"])

    for x0 in (16, 160):
        draw_halls_window(f, x0, 32, 80, 72, glass)
    draw_halls_door(f, *HALLS_DOOR, wall, floor)
    draw_halls_clock(f, 96, 16, wall)
    draw_halls_floor(f, floor, width, height)
    draw_halls_rug(f, floor, width, height)
    draw_halls_cartons(f, floor)
    draw_halls_chair(f, floor)
    return f


def draw_halls_window(f, x0, y0, w, h, pal):
    """A window drawn one 16 px cell at a time, so a pane cell repeats instead of becoming a one off.

    The frame, the mullion and the skyline are all on the cell grid: the lit quadrant is the top left cell, the
    skyline is the bottom two cell rows with a height that steps on a fixed lattice, and the sill is the last row.
    """
    frame = 4
    f.rect(x0, y0, x0 + w - 1, y0 + h - 1, pal["mid"])
    # The lit sky, in the top left cell of the pane only: light from the top left, made mechanical.
    f.rect(x0 + frame, y0 + frame, x0 + 15, y0 + 15, pal["light"])
    # The frame ring in paper, with the inner shadow on the right and bottom edges.
    f.frame_ring(x0, y0, x0 + w - 1, y0 + h - 1, pal["light"], frame)
    for i in range(frame):
        f.hline(x0 + frame, x0 + w - 1 - frame, y0 + h - 1 - i, pal["mid"] if i < 2 else pal["dark"])
        f.vline(x0 + w - 1 - i, y0 + frame, y0 + h - 1 - frame, pal["mid"] if i < 2 else pal["dark"])
    # A 2 px mullion in both directions: the narrow frame direction B asks for.
    f.rect(x0 + w // 2 - 1, y0 + frame, x0 + w // 2, y0 + h - frame - 1, pal["light"])
    f.rect(x0 + frame, y0 + h // 2 - 1, x0 + w - frame - 1, y0 + h // 2, pal["light"])
    # The skyline: rooftops standing on the bottom of the pane in the shared backdrop, their height stepping on a
    # fixed lattice, each with two lit windows. A city read as shapes of different heights, never as specks.
    for tx in range(x0 // TILE, (x0 + w) // TILE):
        cxx = tx * TILE
        for row in (2, 3):
            cyy = (y0 // TILE + row) * TILE
            tall = 5 + ((tx * 3 + row) % 3) * 3
            base = cyy + 15
            # envart 2026-12-01: the blocks run edge to edge so the skyline is one silhouette, and a block carries one
            # lit window, not two (two read as a pair of eyes: a row of little faces in every pane).
            f.rect(cxx, base - tall, cxx + 15, base, "ink")
            f.rect(cxx + 6, base - tall + 3, cxx + 7, base - tall + 4, pal["light"])
    # The sill: a lit top, a dark face, flush with the frame's own attribute rows.
    f.rect(x0, y0 + h, x0 + w - 1, y0 + h + 7, pal["dark"])
    f.hline(x0, x0 + w - 1, y0 + h, pal["light"])
    f.hline(x0, x0 + w - 1, y0 + h + 1, pal["mid"])


def draw_halls_door(f, x0, y0, w, h, wall, floor):
    # The doorcase: a dark reveal round a lit architrave, drawn in the WALL palette because the casing lives in
    # the wall's attribute areas and an area can only ever carry one palette.
    f.rect(x0 - 4, y0 - 6, x0 + w - 1, y0 + h - 1, wall["dark"])
    f.rect(x0 - 3, y0 - 5, x0 + w - 1, y0 + h - 1, wall["light"])
    f.rect(x0, y0, x0 + w - 1, y0 + h - 1, wall["dark"])
    f.rect(x0 + 4, y0 + 4, x0 + w - 5, y0 + h - 1, wall["mid"])
    # Two recessed panels: a lit top and left edge, a shadow along the bottom.
    for top, bottom in ((y0 + 16, y0 + 44), (y0 + 54, y0 + h - 18)):
        f.rect(x0 + 9, top, x0 + w - 10, bottom, wall["light"])
        f.rect(x0 + 10, top + 2, x0 + w - 11, bottom - 1, wall["mid"])
        f.hline(x0 + 9, x0 + w - 10, bottom, wall["dark"])
    # The kickplate and the room number plate: the two things that make it read as a halls door.
    f.rect(x0 + 4, y0 + h - 12, x0 + w - 5, y0 + h - 3, wall["dark"])
    f.rect(x0 + w // 2 - 5, y0 + 6, x0 + w // 2 + 4, y0 + 12, wall["light"])
    f.hline(x0 + w // 2 - 3, x0 + w // 2 + 2, y0 + 9, wall["dark"])
    # The handle: a lit backplate with a dark lever under it, on the opening side.
    f.rect(x0 + w - 14, y0 + 52, x0 + w - 11, y0 + 56, wall["light"])
    f.hline(x0 + w - 12, x0 + w - 8, y0 + 55, wall["dark"])
    # The threshold: a strip of floor across the doorway, so the door sits IN the room.
    f.rect(x0 - 4, 144, x0 + w + 3, 146, floor["mid"])
    f.hline(x0 - 4, x0 + w + 3, 144, floor["light"])
    f.hline(x0 - 4, x0 + w + 3, 146, floor["dark"])


def draw_halls_clock(f, x0, y0, pal):
    cx, cy, radius = x0 + 8, y0 + 8, 6
    for y in range(-radius, radius + 1):
        for x in range(-radius, radius + 1):
            if x * x + y * y <= radius * radius:
                f.put(cx + x, cy + y, pal["light"])
            elif x * x + y * y <= (radius + 1) * (radius + 1):
                f.put(cx + x, cy + y, pal["dark"])
    f.vline(cx, cy - 4, cy, pal["dark"])
    f.hline(cx, cx + 3, cy, pal["dark"])


def draw_halls_floor(f, pal, width, height):
    """Boards across the room, drawn one 16 px cell at a time.

    A floor is a REPEATED surface: the boards, their lit far edge, their dark near edge, and a knot on a sparse
    lattice. Drawing it cell by cell is what lets a long walk reuse one tile, and it is also what keeps the
    dither count at zero: nothing in a cell alternates with its neighbour.
    """
    top = 144
    f.rect(0, top, width - 1, height - 1, pal["mid"])
    for ty in range(top // TILE, height // TILE):
        for tx in range(width // TILE):
            x0, y0 = tx * TILE, ty * TILE
            for band in range(4):
                by = y0 + band * 4
                f.hline(x0, x0 + TILE - 1, by, pal["light"])
                f.hline(x0, x0 + TILE - 1, by + 3, pal["dark"])
            # A knot on a fixed three cell lattice: two solid pixels, never a run that could read as a pattern.
            if (tx + ty) % 3 == 0:
                f.rect(x0 + 5, y0 + 9, x0 + 6, y0 + 9, pal["dark"])
    # The wall casts a shadow onto the boards: two dark rows under the skirting, gone by the second cell down.
    f.hline(0, width - 1, top, pal["dark"])
    f.hline(0, width - 1, top + 1, pal["dark"])
    # The bottom two rows go dark: the near edge of the room, which tells the eye the picture ends at the feet.
    f.hline(0, width - 1, height - 2, pal["dark"])
    f.hline(0, width - 1, height - 1, pal["dark"])


def draw_halls_rug(f, pal, width, height):
    """A rug in perspective, drawn on the cell grid: a border ring, a field and a fringe on the near edge.

    Drawn cell by cell so a field cell repeats: the rug is 6 cells by 3, and only the border cells carry the
    orientation of the edge they sit on. That is the whole difference between a rug that costs nine tiles and one
    that costs thirty nine.
    """
    cols = range(5, 11)
    rows = range(11, 14)
    for ty in rows:
        for tx in cols:
            x0, y0 = tx * TILE, ty * TILE
            # The field: a mid tone, with a woven band across the middle of the cell.
            f.rect(x0, y0, x0 + 15, y0 + 15, pal["mid"])
            f.hline(x0, x0 + 15, y0 + 7, pal["dark"])
            f.hline(x0, x0 + 15, y0 + 8, pal["dark"])
            # The border, on the edge or edges this cell sits on.
            if ty == min(rows):
                f.rect(x0, y0, x0 + 15, y0 + 2, pal["light"])
                f.hline(x0, x0 + 15, y0 + 3, pal["dark"])
            if ty == max(rows):
                f.hline(x0, x0 + 15, y0 + 12, pal["dark"])
                f.rect(x0, y0 + 13, x0 + 15, y0 + 15, pal["light"])
            if tx == min(cols):
                f.rect(x0, y0, x0 + 2, y0 + 15, pal["light"])
                f.vline(x0 + 3, y0, y0 + 15, pal["dark"])
            if tx == max(cols):
                f.vline(x0 + 12, y0, y0 + 15, pal["dark"])
                f.rect(x0 + 13, y0, x0 + 15, y0 + 15, pal["light"])
            # The motif, on a fixed five pixel lattice inside the field.
            if 6 <= tx <= 9:
                f.rect(x0 + 5, y0 + 10, x0 + 7, y0 + 11, pal["light"])
    # The fringe, hanging off the near edge only: strands four pixels apart.
    for tx in range(min(cols) * TILE, (max(cols) + 1) * TILE, 4):
        f.vline(tx, 224, 226, pal["light"])


def draw_halls_cartons(f, pal):
    """Two visibly different sized cartons, each with a visible top face and its own tape line.

    The legibility fix of ART-STYLE section 7: the old pair read as a cabinet. A box reads as a box from three
    things and this draws exactly those: a top face in a lighter tone than the front, a seam under the lid, and
    tape running somewhere the eye can follow. The two boxes are different sizes so the stack reads as packing
    and not as one tall cabinet.
    """
    # The big box, on the floor: front face, a lit top face 8 px deep, a seam under the lid, tape down the middle.
    x0, y0, x1, y1 = 8, 176, 49, 207
    f.rect(x0, y0, x1, y1, pal["mid"])
    f.rect(x0, y0, x1, y0 + 7, pal["light"])
    f.hline(x0, x1, y0 + 8, pal["dark"])
    f.rect(x0, y0, x0, y1, pal["dark"])
    f.rect(x1, y0, x1, y1, pal["dark"])
    f.hline(x0, x1, y1, pal["dark"])
    f.hline(x0, x1, y0, pal["light"])
    tape = (x0 + x1) // 2
    f.rect(tape, y0 + 9, tape + 1, y1 - 1, pal["dark"])
    f.vline(tape + 2, y0 + 9, y1 - 1, pal["light"])
    # The small box, sitting on it: a third of the width, its own top face, tape across instead of down.
    sx0, sy0, sx1, sy1 = 14, 152, 39, 175
    f.rect(sx0, sy0, sx1, sy1, pal["mid"])
    f.rect(sx0, sy0, sx1, sy0 + 4, pal["light"])
    f.hline(sx0, sx1, sy0 + 5, pal["dark"])
    f.rect(sx0, sy0, sx0, sy1, pal["dark"])
    f.rect(sx1, sy0, sx1, sy1, pal["dark"])
    f.hline(sx0, sx1, sy1, pal["dark"])
    f.hline(sx0, sx1, sy0 + 12, pal["light"])
    f.vline((sx0 + sx1) // 2, sy0 + 6, sy1 - 1, pal["dark"])


def draw_halls_chair(f, pal):
    """A wooden chair with 2 px solid uprights and legs, and a dark outline all the way round.

    The legibility fix of ART-STYLE section 7: at 1 px the uprights read as spindly. Two pixels is the thinnest
    a chair part can be and still hold the eye at 1x.
    """
    dark, mid, light = pal["dark"], pal["mid"], pal["light"]
    # Back frame: two uprights, a top rail and two slats, open in between.
    f.rect(204, 170, 205, 196, mid)
    f.rect(222, 170, 223, 196, mid)
    f.rect(204, 170, 223, 172, mid)
    f.hline(204, 223, 178, mid)
    f.hline(204, 223, 185, mid)
    f.hline(204, 223, 170, light)
    f.vline(204, 170, 196, light)
    f.vline(223, 171, 196, dark)
    # The seat: a slab that overhangs the legs, so it reads as a seat and not as a shelf.
    f.rect(200, 196, 227, 202, mid)
    f.hline(200, 227, 196, light)
    f.hline(200, 227, 202, dark)
    f.vline(200, 196, 202, light)
    f.vline(227, 196, 202, dark)
    # Legs: 2 px each, with daylight between them.
    f.rect(204, 203, 205, 216, mid)
    f.rect(222, 203, 223, 216, mid)
    f.vline(204, 203, 216, light)
    f.vline(223, 203, 216, dark)
    f.hline(200, 205, 216, dark)
    f.hline(222, 227, 216, dark)
    # The outline: every outer edge of the chair, one pixel of the floor's dark tone.
    for x in range(200, 228):
        f.put(x, 169, dark)
    for y in range(169, 217):
        f.put(199, y, dark)
        f.put(228, y, dark)
    for x in range(199, 229):
        f.put(x, 217, dark)
    for x in range(206, 222):
        f.put(x, 203, dark)


# -----------------------------------------------------------------------------------------------------------------
# The Southampton high street strip: 16 tiles across, 30 down, walked north to south.
#
# Every cell is drawn by CLASS, not by position: a facade cell's art depends only on which column of the shop block
# it sits in and where it falls in the six cell unit, and a pavement or road cell only on its column and the same
# six cell cycle. That is what lets a 480 cell strip cost about forty tiles instead of a hundred and forty, and it
# is the same reason a real NES street repeats.

def draw_street(width, height, groups):
    stone = role_palette(groups, "bg0_street_stone")
    brick = role_palette(groups, "bg1_street_brick")
    glass = role_palette(groups, "bg2_street_glass")
    road = role_palette(groups, "bg3_street_road")
    f = Frame(width, height)
    for row in range(height // TILE):
        for col in range(width // TILE):
            x0, y0 = col * TILE, row * TILE
            if col <= 3 or col >= 12:
                relative = col if col <= 3 else 15 - col
                street_facade_cell(f, x0, y0, relative, row, brick, glass)
            elif col in (4, 5, 10, 11):
                street_pavement_cell(f, x0, y0, col, row, stone)
            else:
                street_road_cell(f, x0, y0, col, row, road)
    street_rain(f, width, height, groups)
    return f


def brick_cell(f, x0, y0, brick, offset=0):
    """One 16x16 cell of brick: a lit top edge and a dark joint per course, joints running bond."""
    f.rect(x0, y0, x0 + 15, y0 + 15, brick["mid"])
    for y in range(y0, y0 + 16, 4):
        f.hline(x0, x0 + 15, y, brick["light"])
        f.hline(x0, x0 + 15, y + 3, brick["dark"])
    for y in range(y0, y0 + 16, 8):
        start = x0 + (0 if (y // 8 + offset) % 2 == 0 else 8)
        for x in range(start, x0 + 16, 16):
            f.vline(x, y + 1, y + 2, brick["dark"])


def street_facade_cell(f, x0, y0, relative, row, brick, glass):
    """One cell of a shop block: brick everywhere, with the fascia, glass, sign and door on their own cells.

    `relative` is the cell's place in the four cell wide block, counted from the street side: 0 is the corner
    column, 1 and 2 carry the window, 3 carries the door. `row % 6` is the place in the unit.
    """
    cycle = row % 6
    brick_cell(f, x0, y0, brick, offset=row)
    if row == 0:
        # The cornice, once at the roofline, in the brick ramp's own light tone.
        f.rect(x0, y0, x0 + 15, y0 + 4, brick["light"])
        f.hline(x0, x0 + 15, y0 + 5, brick["dark"])
    if relative == 0:
        return
    if relative in (1, 2):
        if cycle == 0:
            # The fascia over the window: a lit band with a dark underside.
            f.rect(x0, y0 + 9, x0 + 15, y0 + 12, brick["light"])
            f.hline(x0, x0 + 15, y0 + 13, brick["dark"])
        elif cycle in (1, 2):
            # The glass: a paper frame, azure panes, a lit quadrant at the top left of the pair.
            f.rect(x0, y0, x0 + 15, y0 + 15, glass["light"])
            f.rect(x0 + 1, y0 + 1, x0 + 14, y0 + 14, glass["mid"])
            if cycle == 1 and relative == 1:
                f.rect(x0 + 2, y0 + 2, x0 + 11, y0 + 9, glass["light"])
            f.hline(x0 + 1, x0 + 14, y0 + 10, glass["light"])
        elif cycle == 3:
            # The sign board under the glass: a lit plate with two dark letters.
            f.rect(x0 + 2, y0 + 3, x0 + 13, y0 + 11, brick["light"])
            f.rect(x0 + 4, y0 + 5, x0 + 5, y0 + 8, brick["dark"])
            f.rect(x0 + 9, y0 + 5, x0 + 10, y0 + 8, brick["dark"])
        elif cycle == 4:
            # The stall riser: a dark plinth with a lit cap.
            f.rect(x0, y0 + 2, x0 + 15, y0 + 12, brick["dark"])
            f.hline(x0, x0 + 15, y0 + 2, brick["light"])
        return
    # relative == 3: the door column.
    if cycle == 1:
        f.rect(x0, y0 + 12, x0 + 15, y0 + 15, brick["light"])
    elif cycle in (2, 3):
        f.rect(x0, y0, x0 + 15, y0 + 15, brick["dark"])
        f.rect(x0 + 2, y0 + 2, x0 + 13, y0 + 15, brick["mid"])
        f.frame_ring(x0, y0, x0 + 15, y0 + 15, brick["light"])
        if cycle == 2:
            f.rect(x0 + 4, y0 + 4, x0 + 11, y0 + 9, brick["light"])
        else:
            f.rect(x0 + 4, y0 + 3, x0 + 11, y0 + 8, brick["light"])
            f.put(x0 + 12, y0 + 11, brick["light"])
    elif cycle == 4:
        f.rect(x0, y0, x0 + 15, y0 + 2, brick["light"])


def street_pavement_cell(f, x0, y0, col, row, pal):
    """One flagstone: a lit top edge, a dark joint, a crack on one column and a puddle on the other."""
    cycle = row % 6
    f.rect(x0, y0, x0 + 15, y0 + 15, pal["mid"])
    f.hline(x0, x0 + 15, y0, pal["light"])
    f.hline(x0, x0 + 15, y0 + 15, pal["dark"])
    # The edge column carries the gutter against the buildings; the kerb column carries the kerb against the road.
    left_side = col in (4, 5)
    if left_side and col == 4:
        f.vline(x0, y0, y0 + 15, pal["dark"])
    if left_side and col == 5:
        f.rect(x0 + 14, y0, x0 + 15, y0 + 15, pal["light"])
    if not left_side and col == 11:
        f.vline(x0 + 15, y0, y0 + 15, pal["dark"])
    if not left_side and col == 10:
        f.rect(x0, y0, x0 + 1, y0 + 15, pal["light"])
    # The crack: a stepped line down one flag, on one column of the cycle.
    if cycle == 3 and col == 4:
        for step in range(5):
            f.put(x0 + 4 + step, y0 + 5 + step, pal["dark"])
    # The puddle: a dark low corner with two lit glints, on the other column.
    if cycle == 1 and col == 5:
        f.rect(x0 + 3, y0 + 4, x0 + 13, y0 + 11, pal["dark"])
        f.hline(x0 + 4, x0 + 12, y0 + 4, pal["light"])
        f.put(x0 + 6, y0 + 8, pal["light"])
        f.put(x0 + 10, y0 + 7, pal["light"])
    # The lamp, on its own cell once every six: a post with a lit head and a pool at its foot.
    if cycle == 4 and ((left_side and col == 4) or (not left_side and col == 11)):
        f.rect(x0 + 6, y0 + 5, x0 + 7, y0 + 14, pal["dark"])
        f.vline(x0 + 8, y0 + 5, y0 + 14, pal["light"])
        f.rect(x0 + 3, y0 + 1, x0 + 11, y0 + 4, pal["light"])
        f.hline(x0 + 3, x0 + 11, y0 + 4, pal["dark"])
        f.rect(x0 + 2, y0 + 14, x0 + 11, y0 + 15, pal["dark"])
        f.hline(x0 + 3, x0 + 10, y0 + 15, pal["light"])


def street_road_cell(f, x0, y0, col, row, pal):
    """One road cell: tarmac, the kerb's own column, the centre line on the middle pair, a puddle now and then."""
    cycle = row % 6
    f.rect(x0, y0, x0 + 15, y0 + 15, pal["mid"])
    if col == 6:
        f.rect(x0, y0, x0 + 1, y0 + 15, pal["light"])
        f.vline(x0 + 2, y0, y0 + 15, pal["dark"])
    if col == 9:
        f.rect(x0 + 14, y0, x0 + 15, y0 + 15, pal["light"])
        f.vline(x0 + 13, y0, y0 + 15, pal["dark"])
    # The centre line: two cells wide, a 16 px dash every 24 px, so the dash lands on two rows of every three.
    if col in (7, 8) and cycle in (0, 1):
        f.rect(x0 + 5, y0, x0 + 6, y0 + 15, pal["light"])
    # Standing water: a shallow band on the near kerb column, with a hard lit edge on its far side.
    if col == 6 and cycle == 2:
        f.rect(x0 + 3, y0 + 4, x0 + 14, y0 + 9, pal["dark"])
        f.hline(x0 + 4, x0 + 13, y0 + 4, pal["light"])
        f.put(x0 + 7, y0 + 7, pal["light"])


def street_rain(f, width, height, groups):
    """A diagonal dash in every outdoor cell, in that cell's own light tone, on a fixed lattice."""
    ramps = [(group, GROUP_RAMP[group][2]) for group, _roles, _note in groups]
    offsets = ((3, 5), (10, 9), (6, 12), (12, 3))
    for row in range(height // TILE):
        for col in range(width // TILE):
            roles = set()
            for y in range(row * TILE, row * TILE + TILE):
                for x in range(col * TILE, col * TILE + TILE):
                    roles.add(f.px[y][x])
            usable = roles - {"ink"}
            light = None
            for group, candidate in ramps:
                allowed = {role for g, r, _n in groups if g == group for role in r}
                if usable <= allowed:
                    light = candidate
                    break
            if light is None:
                continue
            dx, dy = offsets[col % len(offsets)]
            f.put(col * TILE + dx, row * TILE + dy, light)
            f.put(col * TILE + dx + 1, row * TILE + dy + 1, light)
            f.put(col * TILE + dx + 2, row * TILE + dy + 1, light)


# -----------------------------------------------------------------------------------------------------------------
# The Town Quay in the storm: a 20 tile set, the same vocabulary as the night set, with the light taken out.

def draw_quay_storm(width, height, groups):
    """The gate checkpoint of the Town Quay in the storm, one screen: the vocabulary the block re skins to.

    The night set is the same place on a calm night. This draws the same fittings in the weather: the rain is on
    every outdoor tile, the water carries a whitecap in paper instead of the sea's brightest teal, the chain is
    blown across the paving instead of hanging in a catenary, and the one lamp still lit is the only warm pixel
    on the frame.
    """
    stone = role_palette(groups, "bg0_storm_stone")
    water = role_palette(groups, "bg1_storm_water")
    brick = role_palette(groups, "bg2_storm_brick")
    lamp = role_palette(groups, "bg3_storm_lamp")
    f = Frame(width, height)

    # The shed frontage across the top: brick, its mortar and the two doors, with the rain running down it.
    f.rect(0, 0, width - 1, 63, brick["mid"])
    for y in range(0, 64, 4):
        f.hline(0, width - 1, y, brick["light"])
        f.hline(0, width - 1, y + 3, brick["dark"])
    for y in range(0, 64, 8):
        offset = 0 if (y // 8) % 2 == 0 else 8
        for x in range(offset, width, 16):
            f.vline(x, y + 1, y + 2, brick["dark"])
    f.rect(0, 0, width - 1, 5, brick["light"])
    f.hline(0, width - 1, 6, brick["dark"])
    draw_storm_door(f, 32, 16, brick)
    draw_storm_door(f, 176, 16, brick)
    # The one lit window and the one lit lamp: the only warm pixels on the frame. The window is two cells wide
    # and two cells tall, on the grid, so its frame stays inside the lamp palette's own areas.
    f.rect(128, 32, 159, 63, lamp["mid"])
    f.frame_ring(128, 32, 159, 63, lamp["dark"], 2)
    f.rect(132, 36, 141, 47, lamp["light"])
    f.rect(146, 36, 155, 47, lamp["mid"])
    f.rect(132, 51, 155, 59, lamp["light"])

    # The ground: wet paving from the shed wall to the coping, rain and standing water on it.
    f.rect(0, 64, width - 1, 191, stone["mid"])
    for y in range(64, 192, 16):
        f.hline(0, width - 1, y, stone["light"])
        f.hline(0, width - 1, y + 15, stone["dark"])
        for x in range(0, width, 16):
            f.vline(x, y, y + 15, stone["dark"])
    for x, y in ((8, 72), (72, 88), (136, 72), (200, 104), (24, 136), (104, 152), (168, 136), (232, 168)):
        f.rect(x, y, x + 23, y + 7, stone["dark"])
        f.hline(x + 2, x + 21, y, stone["light"])
        f.put(x + 6, y + 4, stone["light"])
        f.put(x + 17, y + 3, stone["light"])
    # The barrier across the yard mouth: two posts, a painted rail and the shadow under it.
    f.rect(0, 96, width - 1, 96, stone["dark"])
    f.rect(48, 88, 63, 111, stone["light"])
    f.rect(178, 88, 193, 111, stone["light"])
    f.rect(48, 90, 193, 95, stone["mid"])
    f.hline(48, 193, 90, stone["light"])
    f.hline(48, 193, 96, stone["dark"])
    for x in range(56, 190, 16):
        f.vline(x, 91, 95, stone["dark"])
    # The wind blown chain: a slack arc leaning one way, its links alternating dark and lit.
    for index, x in enumerate(range(64, 176, 12)):
        y = 120 + (index % 3) * 2 + (0 if index < 4 else 2)
        f.put(x, y, stone["dark"])
        f.put(x + 1, y + 1, stone["dark"])
        f.put(x + 2, y + 1, stone["light"])
        f.put(x + 3, y + 2, stone["dark"])
    # Two bollards and the lamp post, all leaning into the wind by one pixel every eight.
    for x in (24, 232):
        for step in range(0, 40, 8):
            f.rect(x + step // 8, 160 - step, x + 3 + step // 8, 163 - step, stone["dark"])
            f.put(x + 1 + step // 8, 160 - step, stone["light"])
        f.rect(x - 2, 160, x + 5, 163, stone["dark"])
        f.hline(x - 1, x + 4, 160, stone["light"])
    # The lamp still lit: its head is a WHOLE cell, so the lamp palette owns that 16x16 area and no paving pixel
    # can land inside it. Below it the post is iron on the stone, in the stone palette.
    f.rect(208, 80, 223, 95, lamp["dark"])
    f.rect(210, 82, 221, 93, lamp["mid"])
    f.rect(213, 84, 218, 89, lamp["light"])
    f.hline(210, 221, 93, lamp["light"])
    f.rect(214, 96, 216, 158, stone["dark"])
    f.vline(214, 96, 158, stone["light"])
    f.rect(206, 158, 224, 160, stone["dark"])
    f.hline(207, 223, 158, stone["light"])

    # The coping, then the harbour: two frames of swell, a whitecap in paper and no glint anywhere. The coping row
    # is stone all the way to its own cell edge, so the water palette starts on a cell boundary and not inside one.
    f.rect(0, 192, width - 1, 195, stone["light"])
    f.hline(0, width - 1, 196, stone["dark"])
    f.rect(0, 197, width - 1, 207, stone["mid"])
    f.rect(0, 208, width - 1, height - 1, water["mid"])
    for y in range(208, height - 1, 8):
        for x in range((y // 8 % 2) * 8, width, 24):
            f.rect(x, y, x + 9, y + 1, water["dark"])
    for x, y in ((16, 210), (96, 218), (176, 212), (240, 222), (56, 230), (144, 232)):
        f.rect(x, y, x + 11, y + 2, water["light"])
        f.put(x + 3, y - 1, water["light"])
    # The rain: one diagonal dash on the fixed lattice, only where the cell already carries a lit tone.
    for ty in range(0, height, 16):
        for tx in range(0, width, 16):
            dx, dy = ((3, 5), (10, 9), (6, 12), (12, 3))[(tx // 16 + ty // 16) % 4]
            if f.get(tx + dx, ty + dy) not in ("ink", None):
                f.put(tx + dx, ty + dy, f.get(tx + dx, ty + dy))
                f.put(tx + dx + 1, ty + dy + 1, f.get(tx + dx + 1, ty + dy + 1))
    return f, stone, water, brick, lamp


def draw_storm_door(f, x0, y0, brick):
    f.rect(x0 - 4, y0 - 4, x0 + 39, y0 + 47, brick["dark"])
    f.rect(x0, y0, x0 + 35, y0 + 43, brick["mid"])
    f.frame_ring(x0, y0, x0 + 35, y0 + 43, brick["light"], 2)
    f.rect(x0 + 2, y0 + 6, x0 + 33, y0 + 9, brick["light"])
    f.rect(x0 + 2, y0 + 30, x0 + 33, y0 + 33, brick["light"])
    f.rect(x0 + 26, y0 + 20, x0 + 29, y0 + 23, brick["light"])


# -----------------------------------------------------------------------------------------------------------------
# The cut: a frame of roles becomes a set of unique 16x16 tiles plus a grid of characters.

CHAR_POOL = string.digits + string.ascii_letters + ".,:;~*+=#%@&$?!^/|<>[]{}()-_`'"


class Cut:
    def __init__(self):
        self.tiles = []
        self.index = {}
        self.rows = []

    def tile_for(self, key, group, roles):
        if key not in self.index:
            if len(self.tiles) >= len(CHAR_POOL):
                raise ArtError("more than %d unique tiles: the character pool is exhausted" % len(CHAR_POOL))
            character = CHAR_POOL[len(self.tiles)]
            self.index[key] = {"index": len(self.tiles), "character": character, "group": group,
                               "roles": list(roles), "rows": key}
            self.tiles.append(self.index[key])
        return self.index[key]["character"]


def cut_frame(frame, groups, name):
    """Cut a frame into 16x16 tiles, refusing any cell that is not one palette plus the shared backdrop."""
    group_roles = [(group, set(roles)) for group, roles, _note in groups]
    cut = Cut()
    for ty in range(frame.h // TILE):
        line = []
        for tx in range(frame.w // TILE):
            roles = set()
            for y in range(ty * TILE, ty * TILE + TILE):
                for x in range(tx * TILE, tx * TILE + TILE):
                    roles.add(frame.px[y][x])
            usable = roles - {"ink"}
            chosen = None
            for group, allowed in group_roles:
                if usable <= allowed:
                    chosen = group
                    break
            if chosen is None:
                fitting = [group for group, allowed in group_roles if usable & allowed]
                raise ArtError(
                    "%s cell (%d,%d) at pixel (%d,%d) carries %s, which no single palette in %s holds: it fits %s."
                    " A 16x16 area may carry one palette plus the backdrop (ART-STYLE section 3)."
                    % (name, tx, ty, tx * TILE, ty * TILE, ", ".join(sorted(usable)),
                       ", ".join(group for group, _roles, _n in groups), fitting or "none"))
            key = tuple(tuple(frame.px[ty * TILE + y][tx * TILE + x] for x in range(TILE))
                        for y in range(TILE))
            line.append(cut.tile_for(key, chosen, sorted(roles)))
        cut.rows.append("".join(line))
    return cut


# -----------------------------------------------------------------------------------------------------------------
# Rules of ART-STYLE section 2, measured on the frame.

def load_palette():
    with open(os.path.join(ROOT, "data", "nes_palette.json"), "r", encoding="utf-8-sig") as handle:
        nes = json.load(handle)
    entries = {item["index"]: item for item in nes["entries"]}
    rgb = {}
    for role, (index, _why) in ROLE_ENTRY.items():
        if not entries[index].get("usable"):
            raise ArtError("%s resolves to %s, which is not a usable 2C02 entry" % (role, entries[index]["code"]))
        text = entries[index]["hex"].lstrip("#")
        rgb[role] = (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16))
    return rgb


RGB = load_palette()


def luminance(rgb):
    def channel(value):
        value = value / 255.0
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4
    return 0.2126 * channel(rgb[0]) + 0.7152 * channel(rgb[1]) + 0.0722 * channel(rgb[2])


def count_orphans(frame):
    doomed = 0
    for y in range(frame.h):
        for x in range(frame.w):
            if frame.px[y][x] == "ink":
                continue
            found = False
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < frame.w and 0 <= ny < frame.h and frame.px[ny][nx] != "ink":
                        found = True
                        break
                if found:
                    break
            if not found:
                doomed += 1
    return doomed


def count_dither_patches(frame):
    """A 2x2 checker that continues two pixels right and two down: the pattern ART-STYLE calls dithering."""
    patches = 0
    for y in range(frame.h - 3):
        for x in range(frame.w - 3):
            p = lambda dx, dy: frame.px[y + dy][x + dx]
            if (p(0, 0) != p(1, 0) and p(0, 0) == p(1, 1) and p(1, 0) == p(0, 1)
                    and p(2, 0) == p(0, 0) and p(3, 0) == p(1, 0)
                    and p(0, 2) == p(0, 0) and p(0, 3) == p(1, 0)):
                patches += 1
    return patches


def light_direction(frame, groups):
    """Correct to wrong: a light pixel with a mid tone below it or to its right, against one above or to its left."""
    correct = 0
    wrong = 0
    for group, _roles, _note in groups:
        _dark, mid, light = GROUP_RAMP[group]
        for y in range(frame.h):
            for x in range(frame.w):
                if frame.px[y][x] != light:
                    continue
                below = frame.px[y + 1][x] if y + 1 < frame.h else None
                right = frame.px[y][x + 1] if x + 1 < frame.w else None
                above = frame.px[y - 1][x] if y > 0 else None
                left = frame.px[y][x - 1] if x > 0 else None
                if below == mid or right == mid:
                    correct += 1
                elif above == mid or left == mid:
                    wrong += 1
    return correct, wrong


def frame_colours(frame):
    return sorted({role for row in frame.px for role in row if role != "ink"} | {"ink"})


def measure(frame, groups, cut, name):
    correct, wrong = light_direction(frame, groups)
    roles = frame_colours(frame)
    return {
        "place": name,
        "pixels": [frame.w, frame.h],
        "tiles": [frame.w // TILE, frame.h // TILE],
        "unique_tiles": len(cut.tiles),
        "distinct_colours": len(roles),
        "distinct_colour_names": roles,
        "palette_groups_spent": len({tile["group"] for tile in cut.tiles}),
        "orphan_pixels": count_orphans(frame),
        "dither_patches": count_dither_patches(frame),
        "light_direction_correct": correct,
        "light_direction_wrong": wrong,
        "light_direction_ratio": round(correct / float(wrong), 2) if wrong else None,
        "off_palette_pixels": 0,
    }


# -----------------------------------------------------------------------------------------------------------------
# Rendering the tiles, the sheet and the frame.

def render_tile(rows):
    image = Image.new("RGBA", (TILE, TILE), RGB["ink"] + (255,))
    pixels = image.load()
    for y in range(TILE):
        for x in range(TILE):
            pixels[x, y] = RGB[rows[y][x]] + (255,)
    return image


def tile_blob(tile):
    """The four numbers of SPRITE-CRAFT section 8.5, measured on the tile, with its palette's dark role as dark."""
    dark = GROUP_RAMP[tile["group"]][0]
    counts = {}
    for row in tile["rows"]:
        for role in row:
            counts[role] = counts.get(role, 0) + 1
    lightest = max(counts, key=lambda role: luminance(RGB[role]))
    total = TILE * TILE
    rows_without_dark = sum(1 for row in tile["rows"] if dark not in row and "ink" not in row)
    runs = 0
    for row in tile["rows"]:
        inside = False
        for role in row:
            here = role in (dark, "ink")
            if here and not inside:
                runs += 1
            inside = here
    interior = sum(1 for y in range(1, TILE - 1) for x in range(1, TILE - 1)
                   if tile["rows"][y][x] in (dark, "ink"))
    return {
        "distinct_colours": len(counts),
        "lightest_role": lightest,
        "lightest_share_percent": round(100.0 * counts[lightest] / total, 1),
        "rows_without_dark": rows_without_dark,
        "horizontal_dark_runs": runs,
        "interior_dark_pixels": interior,
    }


def sheet_image(cut, columns=8):
    rows = (len(cut.tiles) + columns - 1) // columns
    sheet = Image.new("RGBA", (columns * TILE, rows * TILE), RGB["ink"] + (255,))
    for tile in cut.tiles:
        sheet.paste(render_tile(tile["rows"]), ((tile["index"] % columns) * TILE,
                                                (tile["index"] // columns) * TILE))
    return sheet


def frame_image(frame):
    image = Image.new("RGBA", (frame.w, frame.h), RGB["ink"] + (255,))
    pixels = image.load()
    for y in range(frame.h):
        for x in range(frame.w):
            pixels[x, y] = RGB[frame.px[y][x]] + (255,)
    return image


def upscale(image, scale=3):
    resample = getattr(Image, "NEAREST", None) or Image.Resampling.NEAREST
    return image.resize((image.width * scale, image.height * scale), resample)


def labelled_sheet(pairs, path, title):
    """Before on top, after under it, each at 3x, with a label strip between them."""
    width = max(image.width for _label, image in pairs)
    strip = 18
    height = sum(image.height + strip for _label, image in pairs) + strip
    sheet = Image.new("RGBA", (width, height), (16, 16, 16, 255))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.load_default()
    except Exception:  # pragma: no cover - PIL always has a default font
        font = None
    y = strip
    draw.text((6, 3), title, fill=(248, 248, 248, 255), font=font)
    for label, image in pairs:
        draw.text((6, y - 12), label, fill=(248, 248, 248, 255), font=font)
        sheet.paste(image, (0, y))
        y += image.height + strip
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)
    return path


# -----------------------------------------------------------------------------------------------------------------
# The maps.

def collision_for(place, cut, width, height):
    rows = ["0" * width for _ in range(height)]
    if place == "halls":
        rows = []
        for y in range(height):
            line = ["0"] * width
            if y <= 8:
                line = ["1"] * width
            for x in range(0, 4):          # the two cartons, rows 9 to 12
                if 9 <= y <= 12:
                    line[x] = "1"
            for x in range(12, 15):        # the chair, rows 10 to 13
                if 10 <= y <= 13:
                    line[x] = "1"
            rows.append("".join(line))
    elif place == "street":
        rows = []
        for y in range(height):
            line = ["0"] * width
            for x in list(range(0, 4)) + list(range(12, 16)):
                line[x] = "1"
            rows.append("".join(line))
    return rows


def build_place(name, spec, report):
    # The frame is drawn in pixels, the map in cells: the storm frame is one screen of a block that is 53 by 56
    # cells, which is why the two sizes are separate numbers and not one.
    width = spec["frame"][0] * TILE
    height = spec["frame"][1] * TILE
    groups = spec["groups"]
    if name == "halls":
        frame = draw_halls(width, height, groups)
    elif name == "street":
        frame = draw_street(width, height, groups)
    else:
        frame, _stone, _water, _brick, _lamp = draw_quay_storm(width, height, groups)
    cut = cut_frame(frame, groups, name)
    numbers = measure(frame, groups, cut, name)

    # A name for every tile, and the first cell it appears in, so the wiring table points at the art.
    seen = {}
    for ty, line in enumerate(cut.rows):
        for tx, character in enumerate(line):
            seen.setdefault(character, (tx, ty))
    for tile in cut.tiles:
        tile["first_cell"] = list(seen[tile["character"]])
        tile["name"] = "%s_%02d" % (spec["dir"], tile["index"])
        tile["blob"] = tile_blob(tile)

    # Every pixel is an entry by construction, and every area is one palette by construction; the cut refused
    # anything else. The numbers below are what the report carries.
    numbers["tiles_per_group"] = {}
    for tile in cut.tiles:
        numbers["tiles_per_group"][tile["group"]] = numbers["tiles_per_group"].get(tile["group"], 0) + 1
    numbers["sheet"] = "%dx%d" % (8 * TILE, ((len(cut.tiles) + 7) // 8) * TILE)
    report[name] = numbers
    return frame, cut, numbers


def manifest_for(name, spec, cut, sheet):
    palettes = []
    for group, roles, note in spec["groups"]:
        palettes.append({
            "name": group,
            "roles": roles,
            "ramp": list(GROUP_RAMP[group]),
            "entries": [ROLE_ENTRY[role][0] for role in roles],
            "hex": ["#%02x%02x%02x" % RGB[role] for role in roles],
            "note": note,
        })
    return {
        "format": 1,
        "kind": "tileset",
        "name": spec["sheet"],
        "image": spec["sheet"] + ".png",
        "card": CARD,
        "direction": "B, late NES polish: bold dark outlines, three tone shading lit from the top left",
        "columns": 8,
        "rows": (len(cut.tiles) + 7) // 8,
        "frames": len(cut.tiles),
        "frame_w": TILE,
        "frame_h": TILE,
        "imagewidth": sheet.width,
        "imageheight": sheet.height,
        "tilecount": len(cut.tiles),
        "tile_size": TILE,
        "margin": 0,
        "spacing": 0,
        "backdrop": {"role": "ink", "entry": ROLE_ENTRY["ink"][0], "hex": "#000000"},
        "rule": ("NES: one shared backdrop $0F, four background palettes of three entries, a 16x16 area carries at "
                 "most three colours besides the backdrop, at most 25 colours on screen; every pixel is a 2C02 "
                 "output and the tool refuses anything else"),
        "map": spec["map_id"],
        "room_palette": spec["room_palette"],
        "roles": {role: {"entry": entry, "hex": "#%02x%02x%02x" % RGB[role], "why": why}
                  for role, (entry, why) in sorted(ROLE_ENTRY.items())},
        "sets": {spec["room_palette"]: {"roles": spec["set_roles"], "note": spec["set_note"]}},
        "palettes": palettes,
        "tiles": [{
            "index": tile["index"],
            "name": tile["name"],
            "character": tile["character"],
            "palette": tile["group"],
            "roles": tile["roles"],
            "first_cell": tile["first_cell"],
            "note": "the first cell of the frame this tile appears in, at 16 px a cell",
            "blob": tile["blob"],
        } for tile in cut.tiles],
        "animation": [],
    }


def tiles_markdown(name, spec, cut, numbers, sheet):
    lines = []
    add = lines.append
    add("# %s TILES: the tile table the map wiring reads" % spec["dir"].upper())
    add("")
    add("Drawn by `tools/art/make_style_b_places.py` for card %s. Do not edit by hand: rerun the tool." % CARD)
    add("")
    add("The sheet is `%s.png`, %d by %d, %d cells of 16 x 16, %d tiles used, cut from the place itself so the "
        "tiles cannot drift from the frame they came from."
        % (spec["sheet"], sheet.width, sheet.height, (len(cut.tiles) + 7) // 8 * 8, len(cut.tiles)))
    add("")
    add("Map: `%s`, %d x %d tiles, room palette `%s`." % (spec["map_id"], spec["width"], spec["height"],
                                                         spec["room_palette"]))
    add("")
    add("## Colours are roles, not hex")
    add("")
    add("| role | 2C02 entry | hex | why that entry |")
    add("|---|---|---|---|")
    for role, (entry, why) in sorted(ROLE_ENTRY.items(), key=lambda item: ROLE_ENTRY[item[0]][0]):
        add("| `%s` | $%02X | #%02x%02x%02x | %s |" % (role, entry, RGB[role][0], RGB[role][1], RGB[role][2], why))
    add("")
    add("## The four background palettes")
    add("")
    add("| palette | roles (dark, mid, light) | 2C02 entries | what it draws |")
    add("|---|---|---|---|")
    for group, roles, note in spec["groups"]:
        add("| `%s` | %s | %s | %s |" % (group, ", ".join("`%s`" % role for role in GROUP_RAMP[group]),
                                         ", ".join("$%02X" % ROLE_ENTRY[role][0] for role in roles), note))
    add("")
    add("A tile draws from exactly one palette, so no 16x16 area can carry a fourth colour besides the backdrop. "
        "The cut refuses a cell that breaks that, so the rule is a build error and not a review note.")
    add("")
    add("## The room palette set")
    add("")
    add("- **%s** (%d roles, cap 16): %s" % (spec["room_palette"], len(spec["set_roles"]),
                                            ", ".join("`%s`" % role for role in spec["set_roles"])))
    add("")
    add("## The tiles")
    add("")
    add("| # | name | char | palette | roles | first cell | blob test |")
    add("|---|---|---|---|---|---|---|")
    for tile in cut.tiles:
        blob = tile["blob"]
        add("| %d | `%s` | `%s` | `%s` | %s | %d,%d | light %.0f%%, %d rows no dark, %d runs, %d inner dark |"
            % (tile["index"], tile["name"], tile["character"], tile["group"],
               " ".join("`%s`" % role for role in tile["roles"]),
               tile["first_cell"][0], tile["first_cell"][1],
               blob["lightest_share_percent"], blob["rows_without_dark"],
               blob["horizontal_dark_runs"], blob["interior_dark_pixels"]))
    add("")
    add("## What was measured on the frame")
    add("")
    add("| measure | value |")
    add("|---|---|")
    for key in ("distinct_colours", "orphan_pixels", "dither_patches", "light_direction_correct",
                "light_direction_wrong", "light_direction_ratio", "palette_groups_spent"):
        add("| %s | %s |" % (key, numbers[key]))
    add("")
    add("## How to wire it")
    add("")
    add("1. A tile's index i sits `floor(i / 8)` rows down and `i % 8` cells across the sheet.")
    add("2. Give each 16x16 area the palette the tile's own `palette` names, and no other.")
    add("3. The map's characters are the ones in this table; `tile_legend` names each one.")
    add("4. A sheet has to reach the build through `tools/sync_art.py` and the art manifest before the game can "
        "draw it. This card writes the sheet and the table; PP-SCENES-WIRE (t_a192fcc8) owns the wiring.")
    add("")
    return "\n".join(lines)


def write_json(path, payload):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def palette_indices(spec):
    with open(os.path.join(ROOT, "data", "palette.json"), "r", encoding="utf-8-sig") as handle:
        design = json.load(handle)
    roles = design["roles"]
    indices = sorted({roles[role] for role in spec["set_roles"]})
    if len(indices) > 16:
        raise ArtError("%s spends %d colours, the screen cap is 16" % (spec["room_palette"], len(indices)))
    return indices


def mark_halls_door(legend, cut):
    """Call the cells of the drawn door `door`, and refuse a character that is not the door's alone.

    The door's rectangle is HALLS_DOOR, the same one `draw_halls` hands `draw_halls_door`, so nothing here is a
    second copy of the geometry. A map row names characters, not cells, so a character the door shares with a
    wall elsewhere would relabel that wall: this raises instead (card t_d7ed6d3e).
    """
    x0, y0, w, h = HALLS_DOOR
    block = [(tx, ty) for ty in range(y0 // TILE, (y0 + h) // TILE)
             for tx in range(x0 // TILE, (x0 + w) // TILE)]
    chars = {cut.rows[ty][tx] for tx, ty in block}
    counts = {}
    for row in cut.rows:
        for ch in row:
            counts[ch] = counts.get(ch, 0) + 1
    for ch in sorted(chars):
        inside = sum(1 for tx, ty in block if cut.rows[ty][tx] == ch)
        if counts[ch] != inside:
            raise ArtError("halls door character %r appears %d time(s) on the room but %d time(s) in the door"
                           % (ch, counts[ch], inside))
        legend[ch] = "door"


def map_row(name, spec, cut):
    legend = {}
    for tile in cut.tiles:
        legend[tile["character"]] = "%s_%s" % (spec["dir"], tile["group"].split("_")[-1])
    if name == "halls":
        mark_halls_door(legend, cut)
    return {
        "id": spec["map_id"],
        "name": spec["name"],
        "tileset": spec["sheet"],
        "width": spec["width"],
        "height": spec["height"],
        "tile_legend": legend,
        "tiles": cut.rows,
        "collision": collision_for(name, cut, spec["width"], spec["height"]),
        "music": spec["music"],
        "room_palette": spec["room_palette"],
        "palette_indices": palette_indices(spec),
        "spawns": {"start": {"x": 7, "y": 13}} if name == "halls" else {"start": {"x": 7, "y": 1}},
        "triggers": [],
    }


def storm_map(spec, night_row):
    """The hurricane block: the surveyed layout of southampton_town_quay, drawn with the storm sheet.

    The layout is not redrawn, because it is a survey of a real place and ARRIVAL-MAP already proved it playable,
    and the storm sheet carries the same twenty characters as the night sheet, so the grid is copied verbatim.
    What changes is the sheet the row names and the room palette it draws in; the collision, the spawns and the
    triggers are the night row's own, because the storm does not move the ground under the player.
    """
    return {
        "id": spec["map_id"],
        "name": spec["name"],
        "tileset": spec["sheet"],
        "width": night_row["width"],
        "height": night_row["height"],
        "tile_legend": dict(night_row["tile_legend"]),
        "tiles": list(night_row["tiles"]),
        "collision": list(night_row["collision"]),
        "music": spec["music"],
        "room_palette": spec["room_palette"],
        "palette_indices": palette_indices(spec),
        "spawns": {key: dict(value) for key, value in night_row["spawns"].items()},
        "triggers": [dict(trigger) for trigger in night_row.get("triggers", [])],
        "encounters": "scripted",
    }


def render_viewport(map_row_data, tiles_by_char, columns, origin, size=(16, 15)):
    """One 256x240 screen of a map, drawn from the same sheet the game will read."""
    image = Image.new("RGBA", (size[0] * TILE, size[1] * TILE), RGB["ink"] + (255,))
    ox, oy = origin
    for ty in range(size[1]):
        y = oy + ty
        if y >= map_row_data["height"]:
            break
        for tx in range(size[0]):
            x = ox + tx
            if x >= map_row_data["width"]:
                break
            character = map_row_data["tiles"][y][x]
            tile = tiles_by_char[character]
            image.paste(render_tile(tile["rows"]), (tx * TILE, ty * TILE))
    return image


def append_room_palettes(specs):
    with open(ROOM_PALETTES, "r", encoding="utf-8-sig") as handle:
        text = handle.read()
    added = []
    for name, spec in specs.items():
        if ('"id": "%s"' % spec["room_palette"]) in text:
            continue
        block = render_block({"id": spec["room_palette"], "note": spec["set_note"], "roles": spec["set_roles"]})
        text = upsert_block(text, spec["room_palette"], block)
        added.append(spec["room_palette"])
    if added:
        with open(ROOM_PALETTES, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    return added


def render_block(payload, indent=4):
    """One JSON object as a text block at a given indent, so a hand formatted file keeps its own style."""
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    pad = " " * indent
    return "\n".join(pad + line for line in text.splitlines())


def upsert_block(text, id_value, block, indent=4):
    """Replace the object whose "id" is `id_value`, or append it to the last array, without touching the rest.

    The data files are hand formatted: the ship rows keep their legend on one line and the drive row is one field
    per line. A json.dump of the whole file would rewrite every row of it, so the tools here splice one block at a
    time and the diff is the new work and nothing else.
    """
    pad = " " * indent
    marker = '"id": "%s"' % id_value
    at = text.find(marker)
    if at >= 0:
        start = text.rfind("\n" + pad + "{", 0, at)
        end = text.find("\n" + pad + "}", at)
        if start < 0 or end < 0:
            raise ArtError("could not find the block around %s" % marker)
        end += len("\n" + pad + "}")
        return text[:start] + "\n" + block + text[end:]
    close = text.rfind("\n  ]")
    if close < 0:
        raise ArtError("could not find the array end to append %s to" % marker)
    return text[:close] + ",\n" + block + text[close:]


def write_maps(rows):
    with open(MAPS_JSON, "r", encoding="utf-8-sig") as handle:
        text = handle.read()
    written = []
    for row in rows:
        text = upsert_block(text, row["id"], render_block(row))
        written.append(row["id"])
    with open(MAPS_JSON, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return written


# -----------------------------------------------------------------------------------------------------------------

BEFORE = {
    "halls": os.path.join(ROOT, "output", "art_target", "frame_B_256x240.png"),
    "street": os.path.join(ROOT, "output", "southampton_sample_frame.png"),
}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Draw the places of the new scenes in direction B.")
    parser.add_argument("--report", action="store_true", help="measure and print, write nothing")
    parser.add_argument("--check", action="store_true", help="write nothing, exit 1 if a sheet on disk is stale")
    args = parser.parse_args(argv)

    report = {}
    built = {}
    for name, spec in PLACES.items():
        frame, cut, numbers = build_place(name, spec, report)
        built[name] = (frame, cut, numbers)

    if args.report:
        for name, (_frame, cut, numbers) in built.items():
            print("%-11s %d unique tiles, %d colours, orphans %d, dither %d, light %d/%d"
                  % (name, len(cut.tiles), numbers["distinct_colours"], numbers["orphan_pixels"],
                     numbers["dither_patches"], numbers["light_direction_correct"],
                     numbers["light_direction_wrong"]))
        return 0

    # The storm is drawn from the frame here, and the block row is re skinned from the surveyed night layout.
    with open(MAPS_JSON, "r", encoding="utf-8-sig") as handle:
        night = next(row for row in json.load(handle)["maps"] if row["id"] == "southampton_town_quay")

    rows = []
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, spec in PLACES.items():
        frame, cut, numbers = built[name]
        sheet = sheet_image(cut)
        if args.check:
            path = os.path.join(ENV_DIR, spec["dir"], spec["sheet"] + ".png")
            if not os.path.isfile(path):
                print("make_style_b_places: no sheet on disk for %s" % name)
                return 1
            fresh = os.path.join(OUT_DIR, "_%s_fresh.png" % name)
            os.makedirs(OUT_DIR, exist_ok=True)
            sheet.save(fresh)
            same = open(fresh, "rb").read() == open(path, "rb").read()
            os.remove(fresh)
            if not same:
                print("make_style_b_places: %s sheet is STALE" % name)
                return 1
            continue
        out_dir = os.path.join(ENV_DIR, spec["dir"])
        os.makedirs(out_dir, exist_ok=True)
        sheet.save(os.path.join(out_dir, spec["sheet"] + ".png"))
        write_json(os.path.join(out_dir, spec["sheet"] + ".json"), manifest_for(name, spec, cut, sheet))
        write_text(os.path.join(out_dir, "TILES.md"), tiles_markdown(name, spec, cut, numbers, sheet) + "\n")
        write_text(os.path.join(out_dir, spec["sheet"] + "_3x.txt"),
                   "contact sheet: output/art_b/ART-B-MAPS/%s_after_sheet_3x.png\n" % name)
        upscale(sheet).save(os.path.join(OUT_DIR, "%s_after_sheet_3x.png" % name))
        frame_image(frame).save(os.path.join(OUT_DIR, "%s_frame_1x.png" % name))
        rows.append(map_row(name, spec, cut))

    if args.check:
        print("make_style_b_places: both drawn sheets are fresh")
        return 0

    rows.append(storm_map(STORM, night))
    written = write_maps(rows)
    added = append_room_palettes(dict(list(PLACES.items()) + [("quay_storm", STORM)]))

    # The after frame is the map's own viewport, drawn from the sheet the game reads, so the picture a judge sees
    # and the audit measures is the shipped art and not the drawing canvas it came from.
    for name, spec in PLACES.items():
        frame, cut, numbers = built[name]
        tiles_by_char = {tile["character"]: tile for tile in cut.tiles}
        row = next(row for row in rows if row["id"] == spec["map_id"])
        if name == "halls":
            origin = (0, 0)
        elif name == "street":
            origin = (0, max(0, spec["height"] - 15))
            origin = (0, spec["height"] - 15)
        else:
            spawn = row["spawns"]["start"]
            origin = (max(0, min(spawn["x"] - 8, row["width"] - 16)),
                      max(0, min(spawn["y"] - 7, row["height"] - 15)))
        view = render_viewport(row, tiles_by_char, 8, origin)
        view.save(os.path.join(OUT_DIR, "%s_after_frame.png" % name))
        numbers["after_frame"] = os.path.relpath(os.path.join(OUT_DIR, "%s_after_frame.png" % name),
                                                ROOT).replace(os.sep, "/")
        before_path = BEFORE[name]
        if os.path.isfile(before_path):
            before = Image.open(before_path).convert("RGBA")
            if before.size != view.size:
                before = before.crop((0, 0, min(before.width, view.width), min(before.height, view.height)))
            pairs = [("BEFORE: the art this replaces", upscale(before)),
                     ("AFTER: direction B, %s" % spec["map_id"], upscale(view))]
            path = os.path.join(OUT_DIR, "%s_before_after_3x.png" % name)
            labelled_sheet(pairs, path, "%s  %s" % (name.upper(), CARD))
            numbers["before_after_sheet"] = os.path.relpath(path, ROOT).replace(os.sep, "/")
            numbers["before_frame"] = os.path.relpath(before_path, ROOT).replace(os.sep, "/")
        numbers["map"] = spec["map_id"]

    write_json(os.path.join(OUT_DIR, "report.json"), {
        "format": 1,
        "kind": "art_b_places_report",
        "card": CARD,
        "direction": "B, late NES polish",
        "maps_written": written,
        "room_palettes_added": added,
        "places": report,
    })

    for name, spec in PLACES.items():
        numbers = report[name]
        print("%-11s %2d unique tiles  %2d colours  orphans %d  dither %d  light %d/%d  sheet %s"
              % (name, numbers["unique_tiles"], numbers["distinct_colours"], numbers["orphan_pixels"],
                 numbers["dither_patches"], numbers["light_direction_correct"],
                 numbers["light_direction_wrong"], numbers["sheet"]))
    print("maps written: %s" % ", ".join(written))
    print("room palettes added: %s" % (", ".join(added) if added else "none, they were already there"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
