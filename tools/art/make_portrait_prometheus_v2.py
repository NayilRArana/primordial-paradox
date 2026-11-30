#!/usr/bin/env python3
"""make_portrait_prometheus_v2.py: redraw the Prometheus 48x48 dialogue bust so its fire has an edge.

Card t_2c518ec8 (AUTO-SPRITE-NEXT), row `spr_pp_portrait_prometheus` in data/sprite_redraw_queue.json.

The row's named defect
----------------------
`pale_hair_mass_without_an_outline`: the eye read the gold flame above his face as a pale mass with
no edge of its own. Measured on the shipped sheet (game/sprites_src/chars/spr_pp_portrait_prometheus.png,
built by tools/art/make_dialogue_busts.py), three things make that reading true:

1. The flame's interior ink strokes (rows 9 and 10) and the two notches cut into the mass (one panel
   pixel at x 17 row 5, one at x 19 row 4) break the gold body into separate specks, so the shape the
   ink outline is drawing around is no longer one mass.
2. The gold collar band on row 41 is one row tall with panel above and below, so the tool's own
   `outline()` pass recolours all of it to ink: the second gold mass on the sheet does not exist. The
   dump of the shipped grid shows row 41 solid ink from x 13 to x 34.
3. The skin is $37, which is in no sprite palette of any scene's set (10 scenes checked, 40 sprite
   palettes, none carries 55), so the bust cannot belong to a scene sprite palette at all.

What this redraw changes, and nothing else
------------------------------------------
1. The flame is one continuous mass from row 3 to row 11 with a jagged top edge, two tongues carried
   above it off centre (the right side only, so it is not a crown), and NO notches and NO interior ink
   specks: the ink is spent on the silhouette, which is the one thing a 16x16 tile's three colours can
   afford to state.
2. The collar band is two rows of gold with an ink row above and below, so the outline pass cannot eat
   it and the fire is carried down onto the chest as a real second gold mass.
3. Skin $37 becomes $36, the pale skin entry the rest of the cast sheet already spends (guard and
   Percy both use it). That is what puts every colour this sheet draws inside scene sprite palettes:
   $0F ink, $28 gold, $36 skin and $02 panel.

The construction is not re-authored here. The panel, the face, the shoulders, the frame and the
outline rule are the shipped generator's own functions (tools/art/make_dialogue_busts.py), imported,
so this tool cannot drift from the three busts that already ship.

Usage
    python tools/art/make_portrait_prometheus_v2.py          build, write the sheet, print the audit
    python tools/art/make_portrait_prometheus_v2.py --dump   build and print the grid as ASCII
"""

from __future__ import annotations

import argparse
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import make_dialogue_busts as busts  # noqa: E402  (the shipped generator, imported not copied)

SIZE = busts.SIZE
HALF = busts.HALF
PANEL = busts.PANEL
ACCENT = busts.ACCENT
SKIN = busts.SKIN
INK = busts.INK

# The four entries this sheet spends, in the order the queue record names them.
ENTRIES = {
    "panel": ("$02", "#0000bc"),
    "accent": ("$28", "#f8b800"),
    "skin": ("$36", "#f0d0b0"),
    "ink": ("$0F", "#000000"),
}


def flame(grid):
    """One continuous gold mass, rows 3 to 11, jagged at the top, drawn on the left half only."""
    # The silhouette, bottom up, so every row is a step the ink edge can follow.
    grid.hline(13, HALF, 11, ACCENT)
    for y in (7, 8, 9, 10):
        grid.hline(13, HALF, y, ACCENT)
    grid.hline(14, HALF, 6, ACCENT)
    grid.hline(15, HALF, 5, ACCENT)
    grid.hline(17, HALF, 4, ACCENT)
    grid.hline(19, HALF, 3, ACCENT)
    # The temple, one pixel narrower than the mass, rows 12 and 13: the hairline over the eye.
    grid.hline(13, 15, 12, ACCENT)
    grid.hline(13, 14, 13, ACCENT)
    busts.outline(grid, ACCENT)


def tongues(grid):
    """One lick above the mass, right of the axis only, so the fire is not a symmetric crown.

    Placed after the mirror, because the mirror is what keeps a face from going lopsided, and fire is
    the one thing on this sheet that must not be symmetric. Three gold pixels on row 2 and four on
    row 1 step up from the mass's top edge, and one pixel is cut out of the mass beside them so the
    lick separates from the rest of the fire.
    """
    grid.hline(26, 29, 2, ACCENT)
    grid.hline(27, 29, 1, ACCENT)
    grid.set(25, 2, PANEL)
    # The ink edge round the lick, so it is a shape and not a speck on the panel.
    for x, y in ((30, 1), (30, 2), (30, 3), (29, 0 + 1), (26, 1), (25, 1), (25, 3), (26, 3)):
        if grid.get(x, y) is PANEL:
            grid.set(x, y, INK)


def collar(grid):
    """The gold band across the chest: two rows of gold, ink above and below, so it survives outline().

    The shipped band was one row tall on row 41 with panel on both sides, which is exactly the shape
    the outline pass recolours entirely. Two rows with an ink row on each side is the smallest change
    that makes the gold read, and it costs no fifth entry.
    """
    grid.hline(13, HALF, 40, ACCENT)
    grid.hline(13, HALF, 41, ACCENT)
    grid.hline(13, HALF, 39, INK)
    grid.hline(13, HALF, 42, INK)


def build():
    """One bust as a Grid: the shared construction, then the fire, then the frame last."""
    grid = busts.Grid()
    busts.draw_panel(grid)
    busts.draw_face(grid)
    busts.draw_shoulders(grid)
    flame(grid)
    grid.mirror_x()
    tongues(grid)
    collar(grid)
    busts.draw_frame(grid)
    return grid


def rgba(hex_colour):
    value = hex_colour.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), 255)


def to_image(grid):
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    pixels = image.load()
    hexes = {role: rgba(ENTRIES[name][1]) for name, role in
             (("panel", PANEL), ("accent", ACCENT), ("skin", SKIN), ("ink", INK))}
    for y in range(SIZE):
        for x in range(SIZE):
            role = grid.get(x, y)
            if role is not None:
                pixels[x, y] = hexes[role]
    return image


def audit(image):
    """Every number the queue record needs, measured off the pixels that were written."""
    problems = []
    pixels = image.load()
    counts = {}
    for y in range(SIZE):
        for x in range(SIZE):
            r, g, b, a = pixels[x, y]
            if a:
                counts[(r, g, b)] = counts.get((r, g, b), 0) + 1
    drawn = sum(counts.values())
    colours = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    if len(colours) != 4:
        problems.append("the sheet spends %d entries, the bust geometry allows 4" % len(colours))
    # Per 8x8 tile, the sprite rule: at most 3 opaque colours in any one tile.
    worst = 0
    worst_at = None
    for ty in range(SIZE // 8):
        for tx in range(SIZE // 8):
            seen = set()
            for y in range(ty * 8, ty * 8 + 8):
                for x in range(tx * 8, tx * 8 + 8):
                    r, g, b, a = pixels[x, y]
                    if a:
                        seen.add((r, g, b))
            if len(seen) > worst:
                worst = len(seen)
                worst_at = [tx * 8, ty * 8]
    if worst > 3:
        problems.append("a tile at %s carries %d opaque colours, the sprite rule allows 3" % (worst_at, worst))
    # The outer ring: how much of the sheet's boundary is the ink edge, and how much is the gold frame.
    boundary = []
    for x in range(SIZE):
        boundary.append((x, 0))
        boundary.append((x, SIZE - 1))
    for y in range(SIZE):
        boundary.append((0, y))
        boundary.append((SIZE - 1, y))
    frame_only = all(pixels[x, y][:3] == rgba(ENTRIES["accent"][1])[:3] for x, y in boundary)
    # The gold mass: the largest gold run, and whether every flame pixel touches ink.
    gold = rgba(ENTRIES["accent"][1])[:3]
    ink = rgba(ENTRIES["ink"][1])[:3]
    flame_px = [(x, y) for y in range(1, 15) for x in range(1, SIZE - 1) if pixels[x, y][:3] == gold]
    unedged = []
    for x, y in flame_px:
        neighbours = [pixels[x + dx, y + dy][:3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= x + dx < SIZE and 0 <= y + dy < SIZE]
        edge_of_mass = any(neighbour != gold for neighbour in neighbours)
        if edge_of_mass and not any(neighbour == ink for neighbour in neighbours):
            unedged.append((x, y))
    if unedged:
        problems.append("%d flame pixel(s) touch no ink edge, first at %s" % (len(unedged), unedged[0]))
    band = [(x, y) for y in range(38, 44) for x in range(SIZE) if pixels[x, y][:3] == gold]
    return {
        "drawn_px": drawn,
        "colours": len(colours),
        "entries": [("#%02x%02x%02x" % rgb, count) for rgb, count in colours],
        "worst_tile_opaque": worst,
        "worst_tile_at": worst_at,
        "boundary_is_the_gold_frame": frame_only,
        "flame_px": len(flame_px),
        "flame_px_with_no_ink_edge": len(unedged),
        "chest_band_gold_px": len(band),
        "problems": problems,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Redraw the Prometheus dialogue bust with an edged flame.")
    parser.add_argument("--dump", action="store_true", help="print the grid as ASCII after building")
    args = parser.parse_args(argv)

    grid = build()
    image = to_image(grid)
    out_dir = os.path.join(ROOT, "output", "redraws")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "spr_pp_portrait_prometheus.png")
    image.save(out_path)

    if args.dump:
        legend = {PANEL: "n", ACCENT: "+", SKIN: "s", INK: "#"}
        for line in grid.dump(legend):
            print("   ", line)

    report = audit(image)
    print("spr_pp_portrait_prometheus  48x48  %d colours  %s"
          % (report["colours"], "ok" if not report["problems"] else "FAIL"))
    print("  file            %s" % os.path.relpath(out_path, ROOT).replace(os.sep, "/"))
    print("  entries         %s" % ", ".join("%s %d px" % item for item in report["entries"]))
    print("  drawn_px        %d" % report["drawn_px"])
    print("  worst 8x8 tile  %d opaque colours at %s" % (report["worst_tile_opaque"], report["worst_tile_at"]))
    print("  flame           %d px, %d with no ink edge"
          % (report["flame_px"], report["flame_px_with_no_ink_edge"]))
    print("  chest band      %d gold px on rows 38 to 43" % report["chest_band_gold_px"])
    print("  frame           %s" % ("the outer ring is the gold frame, as the geometry asks"
                                     if report["boundary_is_the_gold_frame"] else "the outer ring is NOT the frame"))
    for problem in report["problems"]:
        print("  PROBLEM         %s" % problem)
    return 1 if report["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
