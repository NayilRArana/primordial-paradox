#!/usr/bin/env python3
"""The trident's THRUST sheet (Phase H, Nayil's playtest of 3e566ab: the trident "plays like a screenshot").

Cause found: pp_thrust_draw drew frame 0 of spr_pp_trident, the upright inventory icon, for the whole draw back and the
slide, and frame 1 of the strike for the whole impact, so the weapon was one still picture moving. The strike frames
(1 to 3) existed and only the twist cycled them. This sheet gives the command a real animation, nine frames of 32x32:

  0 ready      1 to 3 draw back (loose, tight, trembling)     4 thrust streak      5 impact burst
  6 to 8       twist (the prongs roll: wide, edge on, wide the other way)

Style: the same three colours as spr_pp_trident and Percy's battle sheet (black outline, $12 blue shaft and sleeve, $28 gold
prongs and fist), nothing else but transparent; faces right, tip at x 18 like the strike frames, so the same draw offset lands
the prongs on the enemy. Deterministic: python tools/make_trident_thrust.py [--out PNG] [--strip PNG]. Writes
game/sprites_src/weapons/spr_pp_trident_thrust.png and the strip PNG (frames at 4 times with Percy's idle for scale).
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DST = ROOT / "game" / "sprites_src" / "weapons" / "spr_pp_trident_thrust.png"
SIDE = ROOT / "game" / "sprites_src" / "weapons" / "spr_pp_trident_thrust.json"
BLACK = (0, 0, 0, 255)
BLUE = (0, 88, 248, 255)
GOLD = (248, 184, 0, 255)
FW = FH = 32
TIP = 18


def line(pts, p0, p1, col):
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        pts[(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n))] = col


def trident(dx, dy, spread, tail, fist_back, reach=0):
    """A right facing trident. dx shifts it, dy is the tail's drop below the head line (a tilt), spread the side prongs'
    distance from the centre prong, tail the shaft's left end x, fist_back how far the fist sits behind the head."""
    pts = {}
    cy = 16
    tip = TIP + dx + reach
    head = tip - 6
    line(pts, (tail, cy + dy), (head, cy), BLUE)
    line(pts, (tail, cy + dy + 1), (head, cy + 1), BLUE)
    sleeve_x = tail
    for x in range(sleeve_x, sleeve_x + 5):
        y = round(cy + dy + (cy - (cy + dy)) * (x - tail) / max(1, head - tail))
        pts[(x, y - 1)] = BLUE
        pts[(x, y + 2)] = BLUE
    fx = head - fist_back
    fy = round(cy + dy * (fx - head) / max(1, tail - head) * -1 + dy * 0)
    fy = round(cy + dy * (head - fx) / max(1, head - tail))
    for x in range(fx - 1, fx + 2):
        for y in range(fy - 1, fy + 3):
            pts[(x, y)] = GOLD
    line(pts, (head, cy - spread), (head, cy + 1 + spread), GOLD)
    line(pts, (head, cy), (tip, cy), GOLD)
    line(pts, (head, cy + 1), (tip - 1, cy + 1), GOLD)
    for s in (-spread, spread + 1):
        line(pts, (head, cy + s), (tip - 2, cy + s), GOLD)
    return pts


def burst(pts, cx, cy, rays):
    for (ox, oy) in rays:
        line(pts, (cx, cy), (cx + ox, cy + oy), GOLD)


def outline(pts):
    out = dict(pts)
    for (x, y) in list(pts):
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ox, y + oy) not in pts:
                out[(x + ox, y + oy)] = BLACK
    return out


def frames():
    f = []
    f.append(trident(0, 5, 4, 0, 7))                  # 0 ready: the tip dipped
    f.append(trident(-1, 3, 4, 0, 6))                 # 1 draw back, loose: the head comes back toward the hand
    f.append(trident(-2, 2, 4, 0, 5))                 # 2 draw back, tight
    f.append(trident(-3, 0, 4, 0, 4))                 # 3 fully drawn: the coil before the thrust
    s = trident(0, 0, 3, 0, 7, reach=3)               # 4 the thrust: level and long, streak lines behind
    for y in (10, 22):
        line(s, (0, y), (5, y), BLUE)
    line(s, (0, 12), (3, 12), BLUE)
    line(s, (0, 20), (3, 20), BLUE)
    f.append(s)
    i = trident(0, 0, 3, 0, 7, reach=2)               # 5 impact: the prongs in, a splash of spray
    burst(i, TIP + 3, 16, [(8, -9), (10, -3), (10, 3), (8, 9), (5, -11), (5, 11)])
    f.append(i)
    f.append(trident(0, 0, 5, 0, 7, reach=2))         # 6 twist: prongs wide
    f.append(trident(0, 0, 1, 0, 7, reach=2))         # 7 twist: edge on
    t = trident(0, -2, 5, 0, 7, reach=2)              # 8 twist: wide the other way, tilted
    f.append(t)
    return f


def build():
    sheet = Image.new("RGBA", (FW * 9, FH), (0, 0, 0, 0))
    for n, pts in enumerate(frames()):
        for (x, y), c in outline(pts).items():
            if 0 <= x < FW and 0 <= y < FH:
                sheet.putpixel((n * FW + x, y), c)
    return sheet


def main():
    out = DST
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
    sheet = build()
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    if out == DST:
        SIDE.write_text(json.dumps({
            "format": 1, "kind": "weapon_frames", "name": "spr_pp_trident_thrust", "size": "288x32",
            "frame_w": FW, "frame_h": FH, "frames": 9, "fps": 8.0, "transparent": True, "layer": True,
            "frame_roles": {"ready": 0, "draw": [1, 2, 3], "stab": 4, "impact": 5, "twist": [6, 7, 8]},
            "colour_count": 3, "sprite_palettes_used": ["percy"],
            "colours_used": [{"index": 15, "role": "ink"}, {"index": 18, "role": "body"}, {"index": 40, "role": "accent"}],
            "note": "Phase H 2026-12-13. The thrust command's own frames. Built by tools/make_trident_thrust.py."},
            indent=2) + "\n", encoding="utf-8")
    if "--strip" in sys.argv:
        sp = Path(sys.argv[sys.argv.index("--strip") + 1])
        sp.parent.mkdir(parents=True, exist_ok=True)
        z = 4
        strip = Image.new("RGBA", (sheet.width * z, FH * z), (60, 60, 70, 255))
        big = sheet.resize((sheet.width * z, FH * z), Image.NEAREST)
        strip.paste(big, (0, 0), big)
        strip.save(sp)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    main()
