#!/usr/bin/env python3
"""polish_ped_palette_20261201.py: snap the pedestrian sheet's off-palette colours to the nearest usable 2C02 colour.

Lane CHARACTER OVERWORLD SPRITES (2026-12-01). tools/nes_check.py --type sprite failed ped_ow_v1.png on 7 colours that
are not in data/nes_palette.json (skin, tan, purple, dark grey, salmon, yellow, brown). Mapping each to its nearest
usable palette colour (squared RGB distance) can only merge colours, so the 3 colours per 8x8 tile rule still holds.
Geometry, frame count, order and every transparent pixel are unchanged. Backs up once (.bak-20261201-charart).
    python tools/polish_ped_palette_20261201.py [--dry-run]"""
import json, os, shutil, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNG = os.path.join(ROOT, "game", "sprites_src", "chars", "ped_ow_v1.png")


def snap(im):
    """Snap every off-palette pixel of im to the nearest usable 2C02 colour; returns the {old: new} map."""
    pal = json.load(open(os.path.join(ROOT, "data", "nes_palette.json"), encoding="utf-8"))
    usable = sorted({tuple(int(e["hex"][i:i + 2], 16) for i in (1, 3, 5)) for e in pal["entries"] if e["usable"]})
    px = im.load()
    cache = {}
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a or (r, g, b) in usable:
                continue
            if (r, g, b) not in cache:
                cache[(r, g, b)] = min(usable, key=lambda c: sum((c[i] - (r, g, b)[i]) ** 2 for i in range(3)))
            px[x, y] = (*cache[(r, g, b)], a)
    return cache


def main(argv):
    im = Image.open(PNG).convert("RGBA")
    cache = snap(im)
    for k, v in sorted(cache.items()):
        print("#%02x%02x%02x -> #%02x%02x%02x" % (*k, *v))
    if "--dry-run" in argv:
        return
    if not os.path.exists(PNG + ".bak-20261201-charart"):
        shutil.copy2(PNG, PNG + ".bak-20261201-charart")
    im.save(PNG)


if __name__ == "__main__":
    main(sys.argv[1:])
