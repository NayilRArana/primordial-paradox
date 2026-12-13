#!/usr/bin/env python3
"""Phase K 2026-12-13: ENEMY-ATTACK-AUDIT items 8 and 10. Idempotent pixel edits (absolute coordinates, so a second run changes nothing):
 - knot: rope twist ticks on the ring and a loose end under it;
 - wave: foam cap and flecks (white) on the cyan crest, darker base kept;
 - rat: cheese crumb dots on the floor ahead of the rat (pink, the rat's own colour, so the sheet stays three colours);
 - swirl16: a 16x16 swirl (a 2x nearest scale of spr_pp_bul_swirl_spin) so Percy's 16 px hazards can use it (a sheet is only drawn for a hazard of its own width).
Run: python tools/touch_up_bullets.py"""
import json
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "game" / "sprites_src" / "bullets"
ORANGE, CREAM, RED = (252, 160, 68), (252, 224, 168), (228, 92, 16)
WHITE, CYAN, BLUE = (252, 252, 252), (0, 232, 216), (0, 88, 248)
PINK = (248, 164, 192)


def edit(name, fn):
    p = OUT / ("spr_pp_bul_%s.png" % name)
    im = Image.open(p).convert("RGBA")
    fn(im)
    im.save(p)


def put(im, pts, col):
    for x, y in pts:
        im.putpixel((x, y), col + (255,))


def knot(im):
    for ox in (0, 8):
        put(im, [(ox + 3, 1), (ox + 5, 6)], RED)          # rope twist ticks on the ring
        put(im, [(ox + 4, 1), (ox + 2, 5)], ORANGE)
        put(im, [(ox + 5, 7), (ox + 6, 7)], CREAM)        # the loose end
        put(im, [(ox + 7, 7)], ORANGE)


def wave(im):
    for ox in (0, 16):
        put(im, [(ox + x, 3) for x in range(5, 11)] + [(ox + x, 4) for x in range(4, 12)], WHITE)   # foam cap
        put(im, [(ox + 2, 6), (ox + 13, 6), (ox + 6, 8), (ox + 11, 8)], WHITE)                        # flecks
        put(im, [(ox + x, 14) for x in range(3, 13)], BLUE)                                           # darker base


def rat(im):
    put(im, [(0, 6), (2, 7), (8, 6), (10, 7)], PINK)


def main():
    edit("knot", knot)
    edit("wave", wave)
    edit("rat", rat)
    src = Image.open(OUT / "spr_pp_bul_swirl_spin.png").convert("RGBA")
    src.resize((src.width * 2, src.height * 2), Image.NEAREST).save(OUT / "spr_pp_bul_swirl16_spin.png")
    meta = {"name": "spr_pp_bul_swirl16_spin", "file": "spr_pp_bul_swirl16_spin.png", "fps": 5.0, "frame_w": 16, "frame_h": 16, "frames": 4,
            "format": 1, "kind": "dodge_sprite", "title": "spr_pp_bul_swirl16_spin", "transparent": True, "colour_count": 2}
    (OUT / "spr_pp_bul_swirl16_spin.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("touched knot, wave, rat; wrote swirl16_spin")


if __name__ == "__main__":
    main()
