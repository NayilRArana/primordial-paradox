"""The save point: a glowing four pointed crystal star that stands on the map. Overworld sheet, 4 frames of 16 x 16,
at 4 fps, the pulse a save point needs: the body brightens and dims and a white glint walks round the four tips.

Three entries only (ink, sky, white; all NES output colours), at most three codes in any 8 x 8 tile, one ink outline
pass, so it is legal on every ground the cast is. Codes: k ink, c sky body, w white glint. No other code is allowed.

Usage:  python art/make_save_point.py          writes game/sprites_src/chars/save_star_ow.png and .json
        python art/make_save_point.py --dump   prints the frames as text
        python art/make_save_point.py --sheet PATH  also writes a 6x contact sheet (for the vision critique)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from PIL import Image  # noqa: E402
from make_characters import Grid  # noqa: E402
import make_characters_v2 as v2  # noqa: E402

NAME = "save_star_ow"
FRAMES = 4
PALETTE = {"k": v2.INK, "c": v2.SKY, "w": v2.WHITE}

# The tips: where the glint sits on each frame (x, y), going round the star.
GLINTS = [(7, 3), (12, 7), (7, 12), (3, 7)]


def body(bright):
    """The star body. A pointed star (an astroid with exponent 0.6), radius 6.9 around (7.5, 7.5), so the outline pass leaves it inside 16 x 16."""
    grid = Grid(16, 16)
    for y in range(16):
        for x in range(16):
            dx = abs(x - 7.5)
            dy = abs(y - 7.5)
            if (dx ** 0.6) + (dy ** 0.6) <= 6.9 ** 0.6 + 0.02:
                # The upper left of the body is the lit face; the bright frames light the whole centre.
                lit = (x + y) <= 13 or (bright and abs(x - 7.5) + abs(y - 7.5) <= 4)
                grid.put(x, y, "w" if lit and (x + y) <= 12 else "c")
    return grid


def build_frame(index):
    grid = body(bright=(index % 2 == 0))
    grid.outline("k")
    gx, gy = GLINTS[index]
    # The glint is a white plus on a tip, drawn after the outline so it reads against the ink.
    for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= gx + ox < 16 and 0 <= gy + oy < 16:
            grid.put(gx + ox, gy + oy, "w")
    if index % 2 == 0:
        # The pulse: on the bright frames the core is white as well.
        for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            grid.put(7 + ox, 7 + oy, "w")
    return grid


def frames():
    return [build_frame(i) for i in range(FRAMES)]


def audit(fs):
    worst = 0
    for grid in fs:
        count, _at, _codes = v2.tile_audit(grid)
        worst = max(worst, count)
    return worst


def main():
    fs = frames()
    if "--dump" in sys.argv:
        for i, g in enumerate(fs):
            print("frame", i)
            print("\n".join(g.dump()))
        return 0
    worst = audit(fs)
    if worst > 3:
        raise SystemExit("an 8x8 tile carries %d codes; a sprite tile holds 3" % worst)
    sheet = v2.image_of(fs, PALETTE)
    out_dir = os.path.join(ROOT, "game", "sprites_src", "chars")
    sheet.save(os.path.join(out_dir, NAME + ".png"), "PNG")
    with open(os.path.join(out_dir, NAME + ".json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"name": NAME, "frame_w": 16, "frame_h": 16, "frames": FRAMES, "fps": 4.0}, handle, indent=2)
        handle.write("\n")
    print("%s: %d frames, worst tile %d/3 codes, colours %s" % (NAME, FRAMES, worst, sorted(v2.colours_in(sheet))))
    if "--sheet" in sys.argv:
        path = sys.argv[sys.argv.index("--sheet") + 1]
        s = 8
        big = Image.new("RGBA", (16 * FRAMES * s, 16 * s), (60, 60, 60, 255))
        big.alpha_composite(Image.open(os.path.join(out_dir, NAME + ".png")).convert("RGBA").resize((16 * FRAMES * s, 16 * s), 0), (0, 0))
        big.save(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
