#!/usr/bin/env python3
"""make_title_cone_band_v3.py: spr_title_cone drawn with a three step falloff INSIDE its own band palette.

Card t_b8328e34 (AUTO-SPRITE-NEXT). Why this file exists ---------------

The queue row `spr_title_cone` (P1) names one defect on the shipped sheet: it is ONE flat entry, $20 on
all 1246 drawn pixels, so it has no falloff (craft rule SP-034). Card t_b825be3e drew a redraw with the
three entries the row`s palette_roles name, $28 gold at the lamp, $10 light grey at the mid and $00 grey
at the far end, and it was never shipped, because of Q3 on the row: the band under the cone (bg3) has no
light mid entry.

Measured on this card, that Q is wider than it reads. A cone sheet is band painted by
tools/art/title_bands.py, which repaints every sprite pixel into the palette of the bands it can touch,
and data/palettes/scene_title.json says the cone touches bg3 only. bg3 is $0C $0B $20, and that is
exactly sprite palette sp3, which the same file gives the cone. So the ONLY entries this sheet may spend
are $0C, $0B and $20: the $28 / $10 / $00 ladder is not a preference the band overrules, it is outside
the scene palette, and no pixel of it could survive the band pass.

That does not mean the falloff is impossible. The band carries three entries, so a beam can step DOWN
from its hot white core into the band`s own darker two: $20 at the lamp, $0B ($005800, the darker green)
at the mid beam`s edge, $0C ($004058, the darkest teal) at the far end. Three entries, one tile column
band each, no palette moved, no scene file touched.

What this writes (deterministic: no clock, no randomness, no window, no network):

  output/redraws/spr_title_cone_band.png        96 x 40, 1 frame, entries $20 / $0B / $0C
  output/spr_title_cone_band_ground.png         96 x 40, the road the cone is drawn over

Nothing here writes the shipped tree. Shipping is a separate step in the card: the sheet goes to
game/sprites_src/title/spr_title_cone.png, tools/art/title_bands.py is run on it to prove the band pass
moves 0 pixels, tools/pp_intro_art.py rebuilds the fade twins, tools/sync_art.py mirrors it.

HOW THE BEAM IS AUTHORED

One letter per pixel, looked up in a palette of data/nes_palette.json entries only:
  CONE_HALF    the beam`s half height, hand written, one number per 8 px tile column
  CONE_CENTRE  the row the beam is centred on, hand written, drifting down with the road
  CONE_FAR     the first tile column whose edge dithered rows take the darkest entry ($0C)
Inside a column the core is solid white, the two outer rows on each side are dithered into the step two
tone, and everything past the half height is transparent. White stays the largest fill, which is what
tools/palette_synergy.py reads as the layer`s body; $0C is the darkest entry and so its ink.

Usage:
    python tools/art/make_title_cone_band_v3.py [--root <repo>]

Where this sits in the art order
--------------------------------
This file is the OWNER of game/sprites_src/title/spr_title_cone.png, and it writes both the shipped sheet and
the band strip under output/redraws. Before card t_a5e0d631 it wrote only the redraws copy: the shipped sheet
of the same bytes was carried by a hand paste, so a rebuild of the title art could not produce it and every
derivative of it (the four fade strips) disagreed with the tree. Measured 2026-11-20: this generator writes
245263be and the committed sheet is 245263be, byte for byte.

It runs AFTER the generators that draw the base strips and BEFORE tools/art/scene_palette.py `apply title`,
which is the pass that lifts the flash and fade strips from the bases. tools/art/rebuild_title.py is the one
place that order is written down; nothing else should be running these by hand.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEAR = (0, 0, 0, 0)

# 2C02 entries the cone's band carries, named so no reader has to decode a hex twice.
# data/palettes/scene_title.json: bg3 = [12, 11, 32] = $0C $0B $20, and sp3 is the same three.
HOT = "#f8f8f8"    # $20, the lamp end and the beam body
MID = "#005800"    # $0B, the mid beam's edge
FAR = "#004058"    # $0C, the far end and the darkest entry the sheet spends (its ink)

CONE_W = 96
CONE_H = 40
TILE = 8
COLUMNS = CONE_W // TILE      # 12
ROWS = CONE_H // TILE         # 5

# Hand written: the beam's half height at each tile column, 2 px at the lamp and 13 at the far end.
CONE_HALF = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]

# Hand written: the row the beam is centred on, per tile column, drifting down as the road recedes.
CONE_CENTRE = [18, 19, 20, 20, 21, 22, 23, 23, 24, 25, 26, 26]

# Hand written: the first column whose dithered edge takes the darkest entry, so the falloff is three
# steps over the twelve columns and no tile holds more than two entries.
CONE_FAR = 9

LETTERS = {"A": HOT, "B": MID, "C": FAR}


def cone_grid():
    """The 96 x 40 character grid: "A" hot white, "B" mid green, "C" far teal, "." transparent.

    Per column: the core (half height minus two) is solid white, the two outer rows on each side are
    dithered in that column's step two tone so the beam's edge reads as a tone and not a slab, and the
    rest is transparent.
    """
    rows = []
    for y in range(CONE_H):
        line = []
        for column in range(COLUMNS):
            edge = "C" if column >= CONE_FAR else "B"
            half = CONE_HALF[column]
            centre = CONE_CENTRE[column]
            distance = abs(y - centre)
            for x_in_tile in range(TILE):
                if distance <= max(1, half - 2):
                    line.append("A")
                elif distance <= half:
                    x = column * TILE + x_in_tile
                    line.append(edge if (x + y) % 2 == 0 else ".")
                else:
                    line.append(".")
        rows.append("".join(line))
    for index, row in enumerate(rows):
        if len(row) != CONE_W:
            raise SystemExit("row %d is %d characters, the frame is %d wide" % (index, len(row), CONE_W))
    return rows


def grid_image(rows):
    """The character grid as an RGBA image. Nothing is drawn that is not a letter in the grid."""
    image = Image.new("RGBA", (CONE_W, CONE_H), CLEAR)
    pixels = image.load()
    for y, row in enumerate(rows):
        for x, letter in enumerate(row):
            if letter == ".":
                continue
            hexs = LETTERS[letter]
            pixels[x, y] = (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16), 255)
    return image


def build_ground(root):
    """The 96 x 40 of road the cone is composited over, rebuilt from the shipped title layers.

    Same reader as the row's ground on card t_b825be3e: data/title.json lists the scrolling layers with
    their y and speed, the layer stack is composed at camera 0 (every speed term is 0) and cropped at
    title.json's cone.x, cone.y with the cone left out.
    """
    with open(os.path.join(root, "data", "title.json"), "r", encoding="utf-8-sig") as handle:
        title = json.load(handle)
    cone_x, cone_y = int(title["cone"]["x"]), int(title["cone"]["y"])
    frame = Image.new("RGBA", (256, 240), (0, 0, 0, 255))
    for layer in title["layers"]:
        path = os.path.join(root, "game", "sprites_src", "title", layer["name"] + ".png")
        if not os.path.isfile(path):
            raise SystemExit("a title layer is missing: %s" % path)
        with Image.open(path) as handle:
            strip = handle.convert("RGBA").copy()
        offset = int(round(0.0 * layer["speed"])) % strip.width
        doubled = Image.new("RGBA", (strip.width * 2, strip.height), CLEAR)
        doubled.paste(strip, (0, 0))
        doubled.paste(strip, (strip.width, 0))
        frame.alpha_composite(doubled.crop((offset, 0, offset + 256, strip.height)), (0, layer["y"]))
    return frame.crop((cone_x, cone_y, cone_x + CONE_W, cone_y + CONE_H)), (cone_x, cone_y)


def audit(rows):
    """The row's numbers in words: pixels per entry, the worst 8 x 8 tile, and how much is drawn."""
    counts = {}
    for row in rows:
        for letter in row:
            if letter != ".":
                counts[letter] = counts.get(letter, 0) + 1
    worst, worst_at = 0, None
    for top in range(0, CONE_H, TILE):
        for left in range(0, CONE_W, TILE):
            seen = set()
            for y in range(top, top + TILE):
                for x in range(left, left + TILE):
                    letter = rows[y][x]
                    if letter != ".":
                        seen.add(letter)
            if len(seen) > worst:
                worst, worst_at = len(seen), (left // TILE, top // TILE)
    drawn = sum(counts.values())
    print("  spr_title_cone_band %dx%d  %d tiles  entries %s  drawn %d px  worst tile %d %s"
          % (CONE_W, CONE_H, COLUMNS * ROWS,
             " ".join("%s=%d" % (LETTERS[k], v) for k, v in sorted(counts.items())),
             drawn, worst, worst_at))
    return counts, worst, drawn


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="draw spr_title_cone with a three step falloff in its band palette")
    parser.add_argument("--root", default=None, help="repository root (default: three levels above this file)")
    args = parser.parse_args(argv)
    root = os.path.abspath(args.root) if args.root else ROOT
    out = os.path.join(root, "output", "redraws")
    os.makedirs(out, exist_ok=True)

    rows = cone_grid()
    image = grid_image(rows)
    path = os.path.join(out, "spr_title_cone_band.png")
    image.save(path, "PNG")
    audit(rows)

    # The shipped sheet, which is this generator's own output and not a copy of it: same bytes, same save call.
    # Card t_a5e0d631 measured that the tree carried 245263be with no code path that drew it.
    shipped = os.path.join(root, "game", "sprites_src", "title", "spr_title_cone.png")
    image.save(shipped, "PNG")

    ground, at = build_ground(root)
    ground_path = os.path.join(root, "output", "spr_title_cone_band_ground.png")
    ground.save(ground_path, "PNG")
    print("  ground %dx%d at %d,%d -> %s"
          % (ground.width, ground.height, at[0], at[1],
             os.path.relpath(ground_path, root).replace(os.sep, "/")))
    print("  wrote %s" % os.path.relpath(path, root).replace(os.sep, "/"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
