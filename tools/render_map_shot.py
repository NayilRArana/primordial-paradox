#!/usr/bin/env python3
"""render_map_shot.py: composite a 256 by 240 frame of a committed map, the way pp_map_draw lays it down.

Card PP-INTRO (t_def3d8fc). The GameMaker build needs the GameMaker runtime, which this lane does not open. This
tool is the honest substitute: it reads only committed data (the map row, the class file, the sheet that ships) and
applies the same three rules the draw applies, so the picture is evidence about the data and not a mockup.

    ground  : every cell whose plane is ground, in scan order
    under   : for a cell whose plane is above, the class file's `under` gid is laid first, so the object has paving
              beneath it instead of the black backdrop
    above   : every cell whose plane is above, drawn after the hero, so a tree, a lamp, the sign and the canopy
              overlap the walker

The hero is pasted between the two passes from his own sheet at his own frame, which is the one thing this tool
invents: it picks frame 0 (facing down, standing) because a still frame has no walk clock.

Usage:
    python tools/render_map_shot.py --map wessex_lane_montefiore_court --at 15,14 --out output/wessex_court/frame.png
    python tools/render_map_shot.py --map wessex_lane_montefiore_court --whole --out output/wessex_court/whole.png
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILE = 16
FRAME_W, FRAME_H = 256, 240
MAPS = os.path.join(ROOT, "data", "maps", "all.json")
HALLS = os.path.join(ROOT, "game", "sprites_src", "env", "halls")
CHARS = os.path.join(ROOT, "game", "sprites_src", "chars")
# The class file and the sheet for each set the intro touches, by the map row's tileset field.
SETS = {
    "wessex_court_tiles": (os.path.join(ROOT, "data", "tile_classes_wessex_court.json"),
                           os.path.join(HALLS, "wessex_court_tiles.png")),
    "halls_tiles": (None, os.path.join(HALLS, "halls_tiles.png")),
    "street_tiles": (None, os.path.join(ROOT, "game", "sprites_src", "env", "street", "street_tiles.png")),
}


def read(path):
    with io.open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def load(path):
    return json.loads(read(path))


def classes_for(tileset):
    if tileset in ("halls_tiles", "street_tiles"):
        # The halls (and street) sheet has no class file: the map's own tiles grid is already a grid of the sheet's characters, so
        # the sidecar's character field is the whole mapping, and every cell is a ground cell on the sheet's 8 columns.
        sidecar = load(SETS[tileset][1][:-4] + ".json")
        return {row["character"]: {"index": row["index"], "plane": "ground", "under": -1}
                for row in sidecar["tiles"]}
    entry = SETS.get(tileset)
    if not entry or not entry[0]:
        return {}
    return load(entry[0])["classes"]


def sheet_for(tileset):
    _classes, sheet = SETS[tileset]
    return Image.open(sheet).convert("RGBA")


def tile(sheet, columns, gid):
    x, y = (gid % columns) * TILE, (gid // columns) * TILE
    return sheet.crop((x, y, x + TILE, y + TILE))


def draw_cell(frame, sheet, columns, gid, dx, dy):
    frame.alpha_composite(tile(sheet, columns, gid), (dx, dy))


def render(map_row, at=None, whole=False, hero=(15, 21), hero_sheet="zander_ow_v2"):
    tileset = map_row["tileset"]
    classes = classes_for(tileset)
    sheet = sheet_for(tileset)
    columns = 16 if tileset == "wessex_court_tiles" else 8
    w, h = map_row["width"], map_row["height"]

    if whole:
        frame = Image.new("RGBA", (w * TILE, h * TILE), (0, 0, 0, 255))
        cam_x, cam_y = 0, 0
        view_w, view_h = w * TILE, h * TILE
    else:
        frame = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 255))
        cx, cy = at
        cam_x = max(0, min(cx * TILE + TILE // 2 - FRAME_W // 2, w * TILE - FRAME_W))
        cam_y = max(0, min(cy * TILE + TILE // 2 - FRAME_H // 2, h * TILE - FRAME_H))
        view_w, view_h = FRAME_W, FRAME_H

    x0, y0 = cam_x // TILE, cam_y // TILE
    x1, y1 = min(w, (cam_x + view_w) // TILE + 2), min(h, (cam_y + view_h) // TILE + 2)

    def plane(name):
        for y in range(y0, y1):
            for x in range(x0, x1):
                ch = map_row["tiles"][y][x]
                cls = classes.get(ch)
                if not cls:
                    continue
                if name == "above":
                    if cls["plane"] != "above":
                        continue
                elif cls["plane"] == "above":
                    # The paving under an above plane tile is laid on the ground pass, at the object's own cell.
                    draw_cell(frame, sheet, columns, cls["under"], x * TILE - cam_x, y * TILE - cam_y)
                    continue
                draw_cell(frame, sheet, columns, cls["index"], x * TILE - cam_x, y * TILE - cam_y)

    plane("ground")
    # The hero, between the planes, at his own 16 x 16 frame zero (facing down, standing).
    hero_path = os.path.join(CHARS, hero_sheet + ".png")
    if os.path.exists(hero_path) and not whole:
        hs = Image.open(hero_path).convert("RGBA")
        frame.alpha_composite(hs.crop((0, 0, TILE, TILE)),
                              (hero[0] * TILE - cam_x, hero[1] * TILE - cam_y))
    plane("above")
    return frame, {"cam": [cam_x, cam_y], "size": [view_w, view_h]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", default="wessex_lane_montefiore_court")
    parser.add_argument("--at", default="15,14", help="camera centre, in tiles")
    parser.add_argument("--hero", default="15,21")
    parser.add_argument("--whole", action="store_true")
    parser.add_argument("--scale", type=int, default=3)
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    maps = load(MAPS)["maps"]
    row = [m for m in maps if m["id"] == args.map]
    if not row:
        raise SystemExit("no map %s" % args.map)
    row = row[0]
    at = tuple(int(v) for v in args.at.split(","))
    hero = tuple(int(v) for v in args.hero.split(","))
    frame, info = render(row, at, args.whole, hero)
    out = args.out or os.path.join(ROOT, "output", "wessex_court",
                                  ("whole" if args.whole else "frame") + ".png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    frame.save(out)
    if args.scale > 1:
        big = frame.resize((frame.width * args.scale, frame.height * args.scale), Image.NEAREST)
        big.save(out.replace(".png", "_%dx.png" % args.scale))
    print("render_map_shot: %s %dx%d at camera %s -> %s"
          % (args.map, frame.width, frame.height, info["cam"], os.path.relpath(out, ROOT)))


if __name__ == "__main__":
    sys.exit(main())
