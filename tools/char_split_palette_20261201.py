#!/usr/bin/env python3
"""char_split_palette_20261201.py: the head/body split sprite palette for the walking cast (lane CHARACTER OVERWORLD SPRITES).

Rule (knowledge/CHAR-ART-4COLOUR-2026-12-01.md, option B): a 16x16 walking sprite is four 8x8 hardware tiles and the PPU gives each
tile one of four sprite palettes of three colours. The head tiles (rows 0 to 7) of every character now draw from ONE shared head
row {black, skin, white}; the body tiles (rows 8 to 15) draw from the character's own body row. That is 1 + 3 rows for the party's
four hero sheets, so the four sprite rows of a scene are: head, navy body (zander, percy, sailor), orange body (konrad), grey body
(hadrian, uriel). A sheet therefore carries up to 5 colours but no 8x8 tile ever carries more than 3 (tools/nes_check.py --type sprite).

Pixels are recoloured by role (ink, light, mid of the old 3 colour sheet), never moved: frame size, count, order, anchor, silhouette
and hitbox are unchanged. Idempotent: a sheet that already holds the skin colour is left alone.

    python tools/char_split_palette_20261201.py [--dry-run]
"""
from __future__ import annotations
import os, shutil, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, "game", "sprites_src", "chars")
BAK = ".bak-20261201-charart3"
BLACK, SKIN, WHITE = (0, 0, 0), (240, 208, 176), (252, 252, 252)  # $0F, $36, $30
NAVY = {"ink": BLACK, "light": WHITE, "mid": (0, 88, 248)}  # sp: $0F $12 $30
ORANGE = {"ink": BLACK, "light": (248, 184, 0), "mid": (228, 92, 16)}  # $0F $28 $17
GREY = {"ink": BLACK, "light": WHITE, "mid": (124, 124, 124)}  # $0F $00 $30

# old colours by role, new body row, how a head pixel is coloured: ('skin' | 'white') for the light role, plus mid and ink
SHEETS = {
    "zander_ow_v2": dict(old={"ink": (0, 0, 252), "light": (164, 228, 252), "mid": (0, 120, 248)}, body=NAVY, frames=8),
    "zeus_ow_walk8": dict(old={"ink": (0, 0, 252), "light": (164, 228, 252), "mid": (0, 120, 248)}, body=NAVY, frames=16),
    "sailor_ow_v2": dict(old={"ink": (0, 0, 188), "light": (252, 252, 252), "mid": (0, 88, 248)}, body=NAVY, frames=8, cap_rows=3),
    "percy_ow_v2": dict(old={"ink": (0, 0, 188), "light": (252, 252, 252), "mid": (0, 88, 248)}, body=NAVY, frames=8, prop_x=(4, 11)),
    "konrad_ow_v2": dict(old={"ink": (136, 20, 0), "light": (248, 184, 0), "mid": (228, 92, 16)}, body=ORANGE, frames=8),
    "hadrian_ow_v2": dict(old={"ink": (0, 0, 0), "light": (252, 252, 252), "mid": (124, 124, 124)}, body=GREY, frames=8, prop_x=(3, 12)),
    "uriel_ow_v2": dict(old={"ink": (0, 0, 0), "light": (124, 124, 124), "mid": (252, 252, 252)}, body=GREY, frames=8,
                        uriel=True),
}


def recolour(im: Image.Image, cfg: dict) -> bool:
    px = im.load()
    old, body = cfg["old"], cfg["body"]
    if any(px[x, y][:3] == SKIN and px[x, y][3] for y in range(16) for x in range(im.width)):
        return False
    inv = {v: k for k, v in old.items()}
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            role = inv.get((r, g, b))
            if role is None:
                raise ValueError("unexpected colour %s at %d,%d" % ((r, g, b), x, y))
            lx = x % 16
            if y >= 8:
                new = body[role]
            elif cfg.get("uriel"):
                new = {"ink": BLACK, "light": WHITE, "mid": SKIN}[role]  # grey hair becomes white, the pale face skin
            elif role == "ink" or role == "mid":
                new = BLACK
            else:  # the light role in a head tile: face skin, except a cap or a held prop which stay white
                px_range = cfg.get("prop_x")
                if y < cfg.get("cap_rows", 0) or (px_range and not (px_range[0] <= lx <= px_range[1])):
                    new = WHITE
                else:
                    new = SKIN
            px[x, y] = (*new, 255)
    return True


def main(argv):
    dry = "--dry-run" in argv
    for name, cfg in SHEETS.items():
        path = os.path.join(CH, name + ".png")
        im = Image.open(path).convert("RGBA")
        changed = recolour(im, cfg)
        print(name, "recoloured" if changed else "already split")
        if dry or not changed:
            continue
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        im.save(path)


if __name__ == "__main__":
    main(sys.argv[1:])
