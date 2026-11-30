#!/usr/bin/env python3
"""render_quay_v2.py: draw the Town Quay v2 room from the v2 tile sheet, the way a person judges it (card LD-4).

Reads data/maps/all.json (what the game would load), data/tile_classes_quay_v2.json (glyph to sheet index) and
assets/tiles/quay_v2/quay_v2_tiles.png (16 columns of 16 x 16 tiles). Writes to output/level_pass_2026-10-27/v2/:

  quay_overview.png        the whole room, 2x
  quay_overview_grid.png   the same with a line every 5 tiles and the tile numbers (for citing coordinates)
  quay_first_screen.png    the 16 x 15 tile view at the arrival tile, 3x (what the player sees first)
  quay_plaza.png           the 16 x 15 view over the plaza and the pier root, 3x
  quay_pier.png            the 16 x 15 view down the pier to its head, 3x
  before_after.png         the v1 OSM room (old sheet, data/maps/all_v1_osm.json) beside v2, both at 1x

Run: python tools/render_quay_v2.py
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output", "level_pass_2026-10-27", "v2")
SHEET = os.path.join(ROOT, "assets", "tiles", "quay_v2", "quay_v2_tiles.png")
CLASSES = os.path.join(ROOT, "data", "tile_classes_quay_v2.json")
MAPS = os.path.join(ROOT, "data", "maps", "all.json")
MAPS_V1 = os.path.join(ROOT, "data", "maps", "all_v1_osm.json")
OLD_SHEET = os.path.join(ROOT, "game", "sprites_src", "env", "quay", "quay_tiles.png")
OLD_GML = os.path.join(ROOT, "game", "scripts", "pp_map_tile", "pp_map_tile.gml")
ROOM_ID = "southampton_town_quay"
T = 16
VIEW_W, VIEW_H = 16, 15


def load_json(path):
    with io.open(path, "r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def room_of(path):
    return [m for m in load_json(path)["maps"] if m["id"] == ROOM_ID][0]


def draw_v2(room, sheet, classes):
    w, h = room["width"], room["height"]
    image = Image.new("RGBA", (w * T, h * T), (15, 15, 20, 255))
    pave = classes[":"]["index"]
    pave_tile = sheet.crop(((pave % 16) * T, (pave // 16) * T, (pave % 16) * T + T, (pave // 16) * T + T))
    for y, row in enumerate(room["tiles"]):
        for x, ch in enumerate(row):
            index = classes[ch]["index"]
            sx, sy = (index % 16) * T, (index // 16) * T
            tile = sheet.crop((sx, sy, sx + T, sy + T))
            if tile.getchannel("A").getextrema()[0] < 255:       # overlay art (jib, hook): sits on the paving
                base = pave_tile.copy()
                base.alpha_composite(tile)
                tile = base
            image.paste(tile, (x * T, y * T))
    return image


def draw_v1(room):
    sheet = Image.open(OLD_SHEET).convert("RGBA")
    gml = io.open(OLD_GML, encoding="utf-8-sig").read()
    table = {m.group(1): int(m.group(2)) for m in re.finditer(r'\{ ch: "(.)", gid: (\d+),', gml.split("pp_map_tile_rows_ship")[0])}
    cols = 8
    w, h = room["width"], room["height"]
    image = Image.new("RGBA", (w * T, h * T), (15, 15, 20, 255))
    for y, row in enumerate(room["tiles"]):
        for x, ch in enumerate(row):
            gid = table.get(ch)
            if gid is not None:
                sx, sy = (gid % cols) * T, (gid // cols) * T
                image.paste(sheet.crop((sx, sy, sx + T, sy + T)), (x * T, y * T))
    return image


def grid(image, room, scale):
    out = image.resize((image.width * scale, image.height * scale), Image.NEAREST).convert("RGBA")
    pad = 18
    canvas = Image.new("RGBA", (out.width + pad, out.height + pad), (0, 0, 0, 255))
    canvas.paste(out, (pad, pad))
    draw = ImageDraw.Draw(canvas)
    step = T * scale
    for tx in range(0, room["width"] + 1, 5):
        x = pad + tx * step
        draw.line([(x, pad), (x, canvas.height)], fill=(255, 255, 255, 70), width=1)
        draw.text((x + 2, 3), str(tx), fill=(255, 255, 120, 255))
    for ty in range(0, room["height"] + 1, 5):
        y = pad + ty * step
        draw.line([(pad, y), (canvas.width, y)], fill=(255, 255, 255, 70), width=1)
        draw.text((2, y + 2), str(ty), fill=(255, 255, 120, 255))
    return canvas.convert("RGB")


def crop_view(image, left, top, scale):
    left = max(0, min(left, image.width // T - VIEW_W))
    top = max(0, min(top, image.height // T - VIEW_H))
    view = image.crop((left * T, top * T, (left + VIEW_W) * T, (top + VIEW_H) * T))
    return view.resize((view.width * scale, view.height * scale), Image.NEAREST).convert("RGB"), left, top


def main():
    os.makedirs(OUT, exist_ok=True)
    classes = load_json(CLASSES)["classes"]
    sheet = Image.open(SHEET).convert("RGBA")
    room = room_of(MAPS)
    full = draw_v2(room, sheet, classes)
    full.resize((full.width * 2, full.height * 2), Image.NEAREST).convert("RGB").save(os.path.join(OUT, "quay_overview.png"))
    grid(full, room, 2).save(os.path.join(OUT, "quay_overview_grid.png"))
    start = room["spawns"]["start"]
    first, l1, t1 = crop_view(full, start["x"] - VIEW_W // 2, 0, 3)
    first.save(os.path.join(OUT, "quay_first_screen.png"))
    plaza, l2, t2 = crop_view(full, 16, 18, 3)
    plaza.save(os.path.join(OUT, "quay_plaza.png"))
    pier, l3, t3 = crop_view(full, 15, 30, 3)
    pier.save(os.path.join(OUT, "quay_pier.png"))
    v1 = draw_v1(room_of(MAPS_V1))
    height = max(v1.height, full.height)
    both = Image.new("RGB", (v1.width + full.width + 24, height + 20), (40, 40, 40))
    both.paste(v1.convert("RGB"), (0, 20))
    both.paste(full.convert("RGB"), (v1.width + 24, 20))
    d = ImageDraw.Draw(both)
    d.text((4, 4), "BEFORE: v1 OSM trace (53 x 56, rejected)", fill=(255, 255, 255))
    d.text((v1.width + 28, 4), "AFTER: v2 designed from the style guide (48 x 45)", fill=(255, 255, 255))
    both.save(os.path.join(OUT, "before_after.png"))
    print("rendered; first screen view at tile (%d,%d), plaza (%d,%d), pier (%d,%d)" % (l1, t1, l2, t2, l3, t3))


if __name__ == "__main__":
    sys.exit(main())
