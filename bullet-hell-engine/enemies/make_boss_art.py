"""Draw the boss art the engine was missing, into enemies/art/ with Pillow.

Konrad, Atlas, Prometheus and Mika had no battle sheet, so the game drew a grey block for each; their bullets and the
prison backdrop were missing too. Hadrian's sheet had a head that did not touch his body, so it is drawn again here.
Konrad follows the game's own portrait and battle figure (long grey hair and beard, steel and brown), and Prometheus
follows his portrait (yellow beanie, black jacket, yellow stripe). Atlas and Mika have no older picture: they are new.

Figures are shapes drawn 8 times larger and brought down by majority, then given a one pixel outline, like the other
64 by 80 sheets: two breaths and a hit frame. Every colour is an NES 2C02 value. Running it again writes the same files.
"""

import json
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "art"
S = 8
K, BR, GR, LG, WH = (0, 0, 0), (80, 48, 0), (120, 120, 120), (188, 188, 188), (252, 252, 252)
SK, SKD, OR, YE, LY = (240, 208, 176), (172, 124, 0), (228, 92, 16), (248, 184, 0), (248, 216, 120)
PE, TE, NV, BL, LB = (0, 64, 88), (0, 136, 136), (0, 0, 188), (0, 120, 248), (60, 188, 252)
VI, LV, PK, RD, MG = (104, 68, 252), (152, 120, 248), (248, 88, 152), (168, 16, 0), (228, 0, 88)


class Fig:
    def __init__(self, w=64, h=80):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, c, *p):
        self.d.polygon([(x * S, y * S) for x, y in p], fill=c + (255,))

    def ell(self, c, x0, y0, x1, y1):
        self.d.ellipse([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=c + (255,))

    def box(self, c, x0, y0, x1, y1):
        self.d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=c + (255,))

    def limb(self, c, r, *pts):
        """A tube of radius r through the points."""
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            self.d.line([x0 * S, y0 * S, x1 * S, y1 * S], fill=c + (255,), width=int(2 * r * S))
        for x, y in pts:
            self.ell(c, x - r, y - r, x + r, y + r)

    def small(self, outline=BR):
        out = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        src, dst = self.im.load(), out.load()
        for y in range(self.h):
            for x in range(self.w):
                n = Counter(src[x * S + i, y * S + j] for i in range(S) for j in range(S)).most_common(1)[0][0]
                if n[3]:
                    dst[x, y] = n
        if outline:
            solid = [[dst[x, y][3] > 0 for x in range(self.w)] for y in range(self.h)]
            for y in range(self.h):
                for x in range(self.w):
                    if not solid[y][x] and any(0 <= x + a < self.w and 0 <= y + b < self.h and solid[y + b][x + a]
                                               for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        dst[x, y] = outline + (255,)
        return out


def face(f, x, y, brow=BR, mouth=BR):
    """Eyes, brows and mouth, whole pixels, centred on x with the eyes on row y."""
    f.box(WH, x - 4, y, x - 1, y + 2); f.box(WH, x + 1, y, x + 4, y + 2)
    f.box(K, x - 3, y, x - 1, y + 2); f.box(K, x + 1, y, x + 3, y + 2)
    f.box(brow, x - 5, y - 2, x - 1, y - 1); f.box(brow, x + 1, y - 2, x + 5, y - 1)
    if mouth:
        f.box(mouth, x - 2, y + 5, x + 2, y + 6)


def konrad(b, hit):
    f = Fig(); x = 30 + (3 if hit else 0)
    f.poly(GR, (x - 9, 9 + b), (x + 9, 9 + b), (x + 12, 34 + b), (x + 7, 36 + b), (x - 7, 36 + b), (x - 12, 34 + b))   # hair behind
    f.limb(BR, 3.2, (x - 4, 52), (x - 5, 72)); f.limb(BR, 3.2, (x + 4, 52), (x + 5, 72))
    f.box(K, x - 10, 74, x - 1, 78); f.box(K, x + 1, 74, x + 10, 78)
    f.poly(PE, (x - 9, 27 + b), (x + 9, 27 + b), (x + 13, 68), (x + 5, 70), (x, 50), (x - 5, 70), (x - 13, 68))         # long coat
    f.poly(TE, (x - 9, 27 + b), (x - 6, 27 + b), (x - 9, 68), (x - 13, 68))
    f.poly(LG, (x - 4, 27 + b), (x + 4, 27 + b), (x + 3, 50), (x - 3, 50))
    f.box(GR, x - 1, 30 + b, x + 1, 50)
    f.box(BR, x - 7, 47, x + 7, 50); f.box(YE, x - 2, 47, x + 2, 50)
    f.ell(GR, x - 14, 25 + b, x - 5, 33 + b); f.ell(GR, x + 5, 25 + b, x + 14, 33 + b)                                 # steel shoulders
    f.ell(LG, x - 13, 25 + b, x - 8, 29 + b); f.ell(LG, x + 6, 25 + b, x + 11, 29 + b)
    f.limb(PE, 2.8, (x - 11, 31 + b), (x - 14, 42 + b), (x - 11, 50 + b)); f.ell(SK, x - 14, 49 + b, x - 8, 55 + b)
    h = 30 + b if not hit else 38
    f.limb(PE, 2.8, (x + 11, 31 + b), (x + 17, 39 + b), (x + 21, h + 4)); f.ell(SK, x + 18, h - 1, x + 25, h + 6)
    f.ell(SK, x - 7, 7 + b, x + 7, 24 + b)
    f.poly(LG, (x - 8, 6 + b), (x - 4, 3 + b), (x + 4, 3 + b), (x + 8, 6 + b), (x + 10, 24 + b), (x + 7, 25 + b), (x + 6, 11 + b), (x, 8 + b), (x - 6, 11 + b), (x - 7, 25 + b), (x - 10, 24 + b))
    f.poly(LG, (x - 6, 18 + b), (x + 6, 18 + b), (x + 5, 27 + b), (x, 32 + b), (x - 5, 27 + b)); f.poly(WH, (x - 2, 21 + b), (x + 2, 21 + b), (x, 30 + b))
    face(f, x, 13 + b, GR, None); f.box(BR, x - 2, 19 + b, x + 2, 20 + b)
    gx, gy = x + 22, h - 12                                                                                            # hourglass
    f.box(YE, gx - 5, gy - 1, gx + 5, gy + 1); f.box(YE, gx - 5, gy + 11, gx + 5, gy + 13)
    f.poly(LB, (gx - 4, gy + 1), (gx + 4, gy + 1), (gx + 1, gy + 6), (gx + 4, gy + 11), (gx - 4, gy + 11), (gx - 1, gy + 6))
    f.poly(OR, (gx - 2, gy + 3), (gx + 2, gy + 3), (gx, gy + 6)); f.poly(OR, (gx - 3, gy + 11), (gx + 3, gy + 11), (gx, gy + 8))
    return f


def atlas(b, hit):
    f = Fig(); x = 32; k = 3 if hit else 0; b += k
    f.box(GR, 1, 1 + b, 63, 13 + b); f.box(LG, 1, 1 + b, 63, 4 + b); f.box(BR, 1, 11 + b, 63, 13 + b)                  # the slab
    for a, c in ((12, 5), (27, 8), (41, 5), (54, 8)):
        f.box(BR, a, c + b - 1, a + 1, c + b + 4)
    f.limb(SKD, 4.2, (x - 8, 55), (x - 12, 65), (x - 11, 73)); f.limb(SKD, 4.2, (x + 8, 55), (x + 12, 65), (x + 11, 73))
    f.box(BR, x - 18, 74, x - 6, 78); f.box(BR, x + 6, 74, x + 18, 78)
    f.limb(SKD, 4.6, (x - 15, 34 + b), (x - 23, 27 + b), (x - 21, 17 + b)); f.limb(SKD, 4.6, (x + 15, 34 + b), (x + 23, 27 + b), (x + 21, 17 + b))
    f.limb(SK, 2.6, (x - 16, 33 + b), (x - 23, 26 + b), (x - 22, 18 + b)); f.limb(SK, 2.6, (x + 15, 33 + b), (x + 22, 26 + b), (x + 20, 18 + b))
    f.ell(SK, x - 26, 12 + b, x - 17, 18 + b); f.ell(SK, x + 17, 12 + b, x + 26, 18 + b)
    f.poly(SKD, (x - 18, 30 + b), (x + 18, 30 + b), (x + 10, 52), (x - 10, 52))
    f.ell(SK, x - 16, 30 + b, x - 1, 42 + b); f.ell(SK, x + 1, 30 + b, x + 16, 42 + b)
    f.box(SK, x - 6, 43 + b, x - 1, 46 + b); f.box(SK, x + 1, 43 + b, x + 6, 46 + b); f.box(SK, x - 5, 47 + b, x - 1, 50 + b); f.box(SK, x + 1, 47 + b, x + 5, 50 + b)
    f.poly(OR, (x - 11, 51), (x + 11, 51), (x + 14, 63), (x + 5, 61), (x, 65), (x - 5, 61), (x - 14, 63)); f.box(YE, x - 11, 50, x + 11, 53)
    f.ell(SK, x - 7, 15 + b, x + 7, 31 + b)
    f.poly(BR, (x - 8, 21 + b), (x - 6, 14 + b), (x + 6, 14 + b), (x + 8, 21 + b), (x + 5, 18 + b), (x - 5, 18 + b))
    f.poly(BR, (x - 7, 25 + b), (x + 7, 25 + b), (x + 5, 33 + b), (x, 36 + b), (x - 5, 33 + b)); face(f, x, 21 + b, BR, None); f.box(SK, x - 2, 27 + b, x + 2, 28 + b)
    return f


def prometheus(b, hit):
    f = Fig(); x = 30 - (3 if hit else 0)
    f.limb(GR, 3.4, (x - 4, 53), (x - 6, 72)); f.limb(GR, 3.4, (x + 4, 53), (x + 6, 72))
    f.box(K, x - 12, 74, x - 2, 78); f.box(K, x + 2, 74, x + 12, 78); f.box(WH, x - 12, 77, x - 2, 78); f.box(WH, x + 2, 77, x + 12, 78)
    f.limb(K, 3.2, (x - 10, 32 + b), (x - 15, 43 + b), (x - 13, 52 + b)); f.ell(SK, x - 16, 51 + b, x - 10, 57 + b)
    h = 27 + b if not hit else 37
    f.limb(K, 3.2, (x + 10, 32 + b), (x + 17, 39 + b), (x + 20, h + 5)); f.ell(SK, x + 17, h, x + 24, h + 6)
    f.poly(K, (x - 11, 28 + b), (x + 11, 28 + b), (x + 10, 55), (x - 10, 55)); f.box(YE, x - 10, 37 + b, x + 10, 41 + b)
    f.box(GR, x, 29 + b, x + 1, 37 + b); f.box(GR, x, 41 + b, x + 1, 54)
    f.poly(SK, (x - 3, 24 + b), (x + 3, 24 + b), (x + 4, 30 + b), (x - 4, 30 + b)); f.ell(SK, x - 7, 9 + b, x + 7, 26 + b)
    f.poly(YE, (x - 8, 13 + b), (x - 7, 5 + b), (x, 2 + b), (x + 7, 5 + b), (x + 8, 13 + b)); f.box(LY, x - 9, 11 + b, x + 9, 14 + b); f.ell(LY, x - 2, 0 + b, x + 3, 4 + b)
    face(f, x, 16 + b, BR, BR)
    f.ell(GR, x - 17, 47 + b, x - 9, 51 + b)
    for i in range(6):                                                                                                 # the loose chain
        f.ell(LG, x - 18 - (i % 2), 52 + b + i * 4, x - 14 - (i % 2), 57 + b + i * 4); f.ell(K, x - 17 - (i % 2), 53.4 + b + i * 4, x - 15 - (i % 2), 55.6 + b + i * 4)
    gx = x + 21                                                                                                        # the fire he gave
    f.poly(RD, (gx - 7, h - 2), (gx - 5, h - 11), (gx - 2, h - 8), (gx + 1 - b, h - 20), (gx + 4, h - 9), (gx + 7, h - 12), (gx + 7, h - 2), (gx, h + 2))
    f.poly(OR, (gx - 5, h - 2), (gx - 2, h - 7), (gx + 1 - b, h - 15), (gx + 5, h - 3), (gx, h + 1)); f.poly(LY, (gx - 2, h - 1), (gx + b, h - 8), (gx + 3, h - 1), (gx, h + 1))
    return f


def mika(b, hit):
    f = Fig(); x = 33 + (4 if hit else 0)
    f.poly(MG, (x - 11, 24 + b), (x + 11, 24 + b), (x + 13, 45 + b), (x + 8, 43 + b), (x - 8, 43 + b), (x - 13, 45 + b))
    f.limb(PE, 3, (x - 4, 57), (x - 5, 72)); f.limb(PE, 3, (x + 4, 57), (x + 5, 72))
    f.box(WH, x - 11, 74, x - 2, 78); f.box(WH, x + 2, 74, x + 11, 78); f.box(MG, x - 11, 76, x - 2, 77); f.box(MG, x + 2, 76, x + 11, 77)
    f.limb(SK, 2.3, (x + 8, 42 + b), (x + 13, 50 + b), (x + 7, 56 + b))
    f.limb(SK, 2.3, (x - 8, 42 + b), (x - 16, 41 + b), (x - 18, 32 + b)); f.ell(SK, x - 21, 27 + b, x - 15, 33 + b)
    f.box(SK, x - 21, 22 + b, x - 19, 29 + b); f.box(SK, x - 17, 22 + b, x - 15, 29 + b)                                # peace, and gone
    f.poly(WH, (x - 9, 38 + b), (x + 9, 38 + b), (x + 8, 58), (x - 8, 58))
    for y in (41, 46, 51):
        f.box(NV, x - 8, y + b, x + 8, y + 2 + b)
    f.box(BR, x - 8, 56, x + 8, 58); f.ell(SK, x - 9, 20 + b, x + 9, 38 + b)
    f.poly(PK, (x - 11, 30 + b), (x - 10, 18 + b), (x - 3, 13 + b), (x + 5, 13 + b), (x + 11, 19 + b), (x + 11, 30 + b), (x + 8, 24 + b), (x + 2, 21 + b), (x - 5, 24 + b), (x - 8, 27 + b))
    f.box(WH, x - 8, 11 + b, x + 7, 16 + b); f.box(NV, x - 8, 15 + b, x + 7, 17 + b)
    face(f, x, 27 + b, BR, None); f.poly(MG, (x - 3, 32 + b), (x + 4, 32 + b), (x, 35 + b)); f.box(WH, x - 2, 32 + b, x + 3, 33 + b)
    return f


def hadrian(b, hit):
    f = Fig(); x = 29 + (3 if hit else 0)
    f.limb(NV, 3, (x - 4, 52), (x - 5, 72)); f.limb(NV, 3, (x + 4, 52), (x + 5, 72)); f.box(K, x - 11, 74, x - 2, 78); f.box(K, x + 2, 74, x + 11, 78)
    f.limb(NV, 3, (x - 9, 30 + b), (x - 14, 40 + b), (x - 10, 48 + b)); bx = x + 21
    f.limb(NV, 3, (x + 9, 30 + b), (x + 15, 39 + b), (bx, 40 + b))
    f.poly(NV, (x - 11, 26 + b), (x + 11, 26 + b), (x + 8, 55), (x - 8, 55)); f.poly(VI, (x - 11, 26 + b), (x - 8, 26 + b), (x - 6, 55), (x - 8, 55))
    f.poly(WH, (x - 4, 26 + b), (x + 4, 26 + b), (x, 38 + b)); f.poly(K, (x - 1, 28 + b), (x + 1, 28 + b), (x + 1.5, 38 + b), (x - 1.5, 38 + b))
    f.poly(SK, (x - 3, 21 + b), (x + 3, 21 + b), (x + 3, 27 + b), (x - 3, 27 + b)); f.ell(SK, x - 7, 7 + b, x + 7, 25 + b)
    f.poly(K, (x - 8, 14 + b), (x - 7, 6 + b), (x, 3 + b), (x + 7, 6 + b), (x + 8, 14 + b), (x + 5, 10 + b), (x - 4, 9 + b)); face(f, x, 14 + b, K, BR)
    f.box(LG, bx - 1, 12 + b, bx + 1, 78); f.box(WH, bx - 6, 9 + b, bx + 6, 11 + b); f.poly(WH, (bx - 6, 11 + b), (bx - 5, 0 + b), (bx - 3, 11 + b)); f.poly(WH, (bx + 3, 11 + b), (bx + 5, 0 + b), (bx + 6, 11 + b))
    f.ell(SK, bx - 3, 37 + b, bx + 3, 43 + b)
    f.ell(SKD, x - 17, 43 + b, x - 4, 56 + b); f.ell(YE, x - 16, 43 + b, x - 7, 50 + b); f.box(K, x - 14, 49 + b, x - 6, 51 + b); f.box(K, x - 11, 50 + b, x - 9, 56 + b)
    return f


def write(img, name, w, h, frames, **more):
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{name}.png")
    meta = {"name": name, "file": f"{name}.png", "fps": 5.0, "frame_w": w, "frame_h": h, "frames": frames, "format": 1, "kind": "dodge_sprite",
            "transparent": True, **more}
    (OUT / f"{name}.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


def strip(frames):
    img = Image.new("RGBA", (sum(f.width for f in frames), frames[0].height), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        img.paste(f, (i * f.width, 0))
    return img


def bullets():
    def make(name, size, draw, outline=K):
        frames = []
        for i in range(2):
            f = Fig(size, size); draw(f, i); frames.append(f.small(outline))
        write(strip(frames), name, size, size, 2, title=name)

    def rock(f, i):
        f.poly(GR, (2, 5), (6, 1), (12, 2), (15, 7), (13, 13), (7, 15), (1, 11)); f.poly(LG, (3, 5), (6, 2), (11, 3), (8, 7)); f.poly(BR, (9 + i, 9), (13, 8), (11, 13))

    def fire(f, i):
        f.poly(OR, (2, 14), (2, 8), (5, 10), (7 + i, 1), (11, 7), (14, 6 + i), (14, 14), (8, 15)); f.poly(YE, (4, 14), (6, 10), (8 + i, 5), (12, 12), (8, 15)); f.box(WH, 7, 11, 10, 14)

    def chain(f, i):
        f.ell(LG, 1, 3 + i, 9, 11 + i); f.ell(K, 3, 5 + i, 7, 9 + i); f.ell(GR, 7, 5 - i, 15, 13 - i); f.ell(K, 9, 7 - i, 13, 11 - i); f.box(LG, 6, 6, 10, 9)

    def clock(f, i):
        f.ell(YE, 1, 1, 15, 15); f.ell(WH, 3, 3, 13, 13); f.box(K, 7, 4, 9, 9); f.box(K, *((8, 7, 12, 9) if i else (4, 7, 8, 9)))

    def echo(f, i):
        f.ell(LB, 1, 1, 15, 15); f.ell(NV, 3, 3, 13, 13); f.ell(LB, 5 + i, 5 + i, 11 - i, 11 - i)

    def star(f, i):
        f.poly(YE, (8, 0), (10, 6), (16, 6), (11, 10), (13, 16), (8, 12), (3, 16), (5, 10), (0, 6), (6, 6)); f.ell(LY if i else WH, 6, 6, 10, 11)

    def faint(f, i):
        f.poly(PK, (1, 3), (3, 1), (4, 2), (5, 1), (7, 3), (4, 7)); f.box(WH, 2 + i, 2, 3 + i, 4)

    make("spr_pp_bul_rock", 16, rock); make("spr_pp_bul_fire", 16, fire, None); make("spr_pp_bul_chain", 16, chain); make("spr_pp_bul_clock", 16, clock)
    make("spr_pp_bul_echo", 16, echo, None); make("spr_pp_bul_star", 16, star, None); make("spr_pp_bul_mika_faint", 8, faint, None)


def effects():
    """The small pictures the engine asks for round the heart: shield, sparks, aim, tide, clock and the unseen heart."""
    def make(name, size, n, draw, outline=None):
        frames = []
        for i in range(n):
            f = Fig(size, size); draw(f, i); frames.append(f.small(outline))
        write(strip(frames), name, size, size, n, title=name)

    def guard(f, i):
        c = WH if i >= 4 else LB
        for r, g in ((0, BL), (1, c)):
            box = [(8, 2 + r, 32, 7 - r), (33 + r, 8, 38 - r, 32), (8, 33 + r, 32, 38 - r), (2 + r, 8, 7 - r, 32)][i % 4]
            f.box(g, *box)

    def sparks(f, i):
        r = 1 + i % 3
        f.box(YE if i % 2 else WH, 4 - r, 3.5, 4 + r, 4.5); f.box(YE if i % 2 else WH, 3.5, 4 - r, 4.5, 4 + r)

    def aim(f, i):
        c = (WH, YE, GR)[i]
        for x, y, a, b in ((0, 0, 5, 2), (0, 0, 2, 5), (11, 0, 16, 2), (14, 0, 16, 5), (0, 14, 5, 16), (0, 11, 2, 16), (11, 14, 16, 16), (14, 11, 16, 16)):
            f.box(c, x, y, a, b)

    def aura(f, i):
        import math
        for k in range(8):
            a = math.radians(k * 45 + i * 11); x, y = 16 + 12 * math.cos(a), 16 + 12 * math.sin(a)
            f.ell(BL, x - 3, y - 3, x + 3, y + 3); f.ell(LB if k % 2 else WH, x - 1.6, y - 2.4, x + 1.6, y + .8)

    def clock(f, i):
        import math
        a = math.radians(i * 45 - 90)
        for k in range(12):
            b = math.radians(k * 30); x, y = 14 + 12 * math.cos(b), 14 + 12 * math.sin(b); f.box(YE, x - 1, y - 1, x + 1, y + 1)
        f.d.line([14 * S, 14 * S, (14 + 9 * math.cos(a)) * S, (14 + 9 * math.sin(a)) * S], fill=WH + (255,), width=S)

    def ghost(f, i):
        f.poly(LV if i else LB, (0, 3), (2, 0), (4, 2), (6, 0), (8, 3), (4, 8)); f.box(NV, 2, 3, 6, 5)

    make("spr_pp_guard", 40, 8, guard); make("spr_pp_fx_sparks", 8, 6, sparks); make("spr_pp_fx_aim", 16, 3, aim)
    make("spr_pp_fx_aura", 32, 4, aura); make("spr_pp_fx_clock", 28, 8, clock); make("spr_pp_soul_ghost", 8, 2, ghost)


def percy(pose):
    """Percy for the dodge box, without the trident: the engine draws that where it really is."""
    f = Fig(); x = 32
    lift, low, lean = {"idle0": (0, 0, 0), "idle1": (1, 0, 0), "crouch": (9, 0, 0), "leap": (-2, 0, 3), "strike": (1, 0, 5)}[pose]
    b = lift
    if pose == "leap":
        f.limb(PE, 3, (x - 3, 50), (x - 11, 58), (x - 9, 67)); f.limb(PE, 3, (x + 4, 50), (x + 9, 58), (x + 3, 68)); f.box(K, x - 15, 67, x - 5, 71); f.box(K, x - 1, 68, x + 9, 72)
    elif pose == "strike":
        f.limb(PE, 3, (x - 4, 52), (x - 13, 72)); f.limb(PE, 3, (x + 4, 52), (x + 13, 72)); f.box(K, x - 18, 74, x - 8, 78); f.box(K, x + 10, 74, x + 20, 78)
    elif pose == "crouch":
        f.limb(PE, 3, (x - 4, 58), (x - 11, 65), (x - 6, 73)); f.limb(PE, 3, (x + 4, 58), (x + 11, 65), (x + 6, 73)); f.box(K, x - 12, 74, x - 2, 78); f.box(K, x + 2, 74, x + 12, 78)
    else:
        f.limb(PE, 3, (x - 4, 52), (x - 5, 72)); f.limb(PE, 3, (x + 4, 52), (x + 5, 72)); f.box(K, x - 11, 74, x - 2, 78); f.box(K, x + 2, 74, x + 11, 78)
    x += lean
    f.limb(PE, 3, (x - 9, 31 + b), (x - 14, 41 + b), (x - 11, 49 + b)); f.ell(SK, x - 14, 48 + b, x - 8, 54 + b); f.box(YE, x - 15, 45 + b, x - 9, 47 + b)
    f.poly(PE, (x - 11, 27 + b), (x + 11, 27 + b), (x + 9 - lean, 56 + max(b, 0)), (x - 9 - lean, 56 + max(b, 0))); f.poly(WH, (x - 3, 27 + b), (x + 3, 27 + b), (x, 35 + b))
    for y in (37, 42, 47):
        f.box(YE, x - 4, y + b, x - 2, y + 2 + b); f.box(YE, x + 2, y + b, x + 4, y + 2 + b)
    f.box(YE, x - 12, 26 + b, x - 6, 29 + b); f.box(YE, x + 6, 26 + b, x + 12, 29 + b)
    hx, hy = {"idle0": (46, 50), "idle1": (46, 51), "crouch": (42, 52), "leap": (54, 18), "strike": (60, 28)}[pose]                 # the pattern's own hand
    f.limb(PE, 2.8, (x + 9, 31 + b), ((x + 11 + hx) / 2, (36 + b + hy) / 2 + 2), (hx - 1, hy)); f.ell(SK, hx - 3, hy - 3, hx + 3, hy + 3)
    f.ell(SK, x - 7, 9 + b, x + 7, 26 + b)
    f.poly(OR, (x - 8, 15 + b), (x - 7, 6 + b), (x - 2, 3 + b), (x + 6, 5 + b), (x + 8, 12 + b), (x + 3, 10 + b), (x - 5, 11 + b))
    f.poly(OR, (x - 8, 18 + b), (x - 3, 20 + b), (x + 3, 20 + b), (x + 8, 18 + b), (x + 6, 28 + b), (x, 32 + b), (x - 6, 28 + b)); face(f, x, 14 + b, OR, None); f.box(BR, x - 2, 22 + b, x + 2, 23 + b)
    return f


def hadrian_edge():
    """Hadrian for the dodge box, drawn again over the older sheet; its json, with the hands the engine reads, stays."""
    hands = {"stand0": (46, 50), "stand1": (46, 51), "ready": (42, 52), "leap": (54, 18), "strike": (60, 28), "cast": (52, 8)}
    frames = []
    for pose, (hx, hy) in hands.items():
        f = Fig(); b = {"stand1": 1, "ready": 8, "leap": -1}.get(pose, 0); x = 32 + {"leap": 3, "strike": 5}.get(pose, 0)
        if pose == "leap":
            f.limb(NV, 3, (x - 5, 50), (x - 13, 58), (x - 11, 67)); f.limb(NV, 3, (x + 2, 50), (x + 8, 58), (x + 1, 68)); f.box(K, x - 17, 67, x - 7, 71); f.box(K, x - 3, 68, x + 7, 72)
        else:
            w = 12 if pose == "strike" else 5
            f.limb(NV, 3, (x - 4, 52 + b), (x - w, 72)); f.limb(NV, 3, (x + 4, 52 + b), (x + w, 72)); f.box(K, x - w - 6, 74, x - w + 3, 78); f.box(K, x + w - 3, 74, x + w + 6, 78)
        f.limb(NV, 3, (x - 9, 31 + b), (x - 14, 41 + b), (x - 11, 49 + b)); f.ell(SK, x - 14, 48 + b, x - 8, 54 + b)
        f.poly(NV, (x - 11, 26 + b), (x + 11, 26 + b), (x + 8, 55 + b), (x - 8, 55 + b)); f.poly(VI, (x - 11, 26 + b), (x - 8, 26 + b), (x - 6, 55 + b), (x - 8, 55 + b))
        f.poly(WH, (x - 4, 26 + b), (x + 4, 26 + b), (x, 38 + b)); f.box(K, x - 1, 28 + b, x + 1, 38 + b)
        f.limb(NV, 2.8, (x + 9, 30 + b), ((x + 11 + hx) / 2, (34 + b + hy) / 2 + 2), (hx - 1, hy)); f.ell(SK, hx - 3, hy - 3, hx + 3, hy + 3)
        f.box(SK, x - 3, 22 + b, x + 3, 27 + b); f.ell(SK, x - 7, 8 + b, x + 7, 25 + b)
        if pose == "cast":                                                                      # the helm goes on
            f.ell(SKD, x - 9, 3 + b, x + 9, 25 + b); f.ell(YE, x - 7, 3 + b, x + 4, 13 + b); f.box(K, x - 6, 13 + b, x + 6, 16 + b); f.box(K, x - 1, 13 + b, x + 1, 24 + b)
        else:
            f.poly(K, (x - 8, 14 + b), (x - 7, 6 + b), (x, 3 + b), (x + 7, 6 + b), (x + 8, 14 + b), (x + 5, 10 + b), (x - 4, 9 + b)); face(f, x, 14 + b, K, BR)
        frames.append(f.small())
    strip(frames).save(OUT / "spr_pp_hadrian_edge.png")
    gone = []
    for keep, tint in ((11, None), (7, VI), (3, LB)):
        g = frames[0].copy(); q = g.load()
        order = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
        for y in range(g.height):
            for z in range(g.width):
                if q[z, y][3]:
                    q[z, y] = (0, 0, 0, 0) if order[(y % 4) * 4 + z % 4] >= keep else q[z, y] if tint is None else tint + (255,)
        gone.append(g)
    strip(gone).save(OUT / "spr_pp_hadrian_vanish.png")


def sized(root, patterns):
    """Give every bullet sheet a copy at each other width the patterns use it at, and the bident one sheet per heading.

    The arena draws a sheet only on a hazard of the same width, so a 16 px rock thrown at 32 px was a block.
    """
    folder = Path(root)
    want = set()

    def walk(o, sprite):
        if isinstance(o, dict):
            sprite = o.get("sprite") or sprite
            if sprite and isinstance(o.get("size"), int):
                want.add((sprite, o["size"]))
            for v in o.values():
                walk(v, sprite)
        elif isinstance(o, list):
            for v in o:
                walk(v, sprite)

    walk(patterns, None)

    def put(im, meta, name, w, n):
        im.save(folder / f"{name}.png")
        meta = {**meta, "name": name, "title": name, "file": f"{name}.png", "frame_w": w, "frame_h": w, "frames": n}
        (folder / f"{name}.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")

    for sprite, size in sorted(want):
        for name in (sprite, sprite + "_spin", sprite + "_faint"):
            path = folder / f"{name}.json"
            if not path.is_file():
                continue
            meta = json.loads(path.read_text(encoding="utf-8-sig"))
            w, n = meta["frame_w"], meta["frames"]
            if meta.get("frame_h") != w:
                continue
            im = Image.open(folder / f"{name}.png").convert("RGBA")
            new = im
            if w != size and size > w:
                new = im.resize((n * size, size), Image.NEAREST)
            elif w != size:
                k = w // size
                new = Image.new("RGBA", (n * size, size))
                for y in range(size):
                    for x in range(n * size):
                        c = Counter(im.getpixel((x * k + i, y * k + j)) for i in range(k) for j in range(k))
                        solid = [(v, p) for p, v in c.items() if p[3]]
                        if solid and sum(v for v, _ in solid) * 2 >= k * k:
                            new.putpixel((x, y), max(solid)[1])
            if name.endswith("_dir"):
                for i in range(n):
                    one = new.crop((i * size, 0, (i + 1) * size, size))
                    put(strip([one, one]), meta, f"{name}_d{i}", size, 2)
            elif w != size:
                put(new, meta, f"{name}_s{size}", size, n)


def prison():
    """Stone cell, 256 by 168: blocks, two barred windows on the night, chains, torches and flagstones."""
    im = Image.new("RGBA", (256, 168), K + (255,)); d = ImageDraw.Draw(im)
    r = lambda c, x0, y0, x1, y1: d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=c + (255,))
    for j in range(7):
        for i in range(-1, 9):
            x, y = i * 32 + (16 if j % 2 else 0), j * 16
            r(PE, x + 1, y + 1, x + 31, y + 15); r(TE, x + 1, y + 1, x + 31, y + 2); r(TE, x + 1, y + 1, x + 2, y + 15)
            if (i * 7 + j * 5) % 6 == 0:
                r(K, x + 12, y + 8, x + 18, y + 9); r(K, x + 17, y + 9, x + 18, y + 12)
    for wx in (40, 184):
        r(GR, wx - 4, 28, wx + 36, 76); r(K, wx, 32, wx + 32, 72)
        for sx, sy in ((5, 40), (19, 36), (26, 50), (11, 58)):
            r(WH, wx + sx, sy, wx + sx + 1, sy + 1)
        for bx in range(2, 32, 7):
            r(LG, wx + bx, 32, wx + bx + 2, 72)
    for tx in (112, 144):
        r(BR, tx - 2, 62, tx + 2, 80); d.polygon([(tx - 6, 62), (tx - 3, 50), (tx, 44), (tx + 4, 52), (tx + 6, 62)], fill=OR + (255,)); d.polygon([(tx - 3, 62), (tx, 52), (tx + 3, 62)], fill=YE + (255,))
    for cx in (20, 236):
        for y in range(0, 84, 6):
            d.ellipse([cx - 2, y, cx + 2, y + 6], outline=LG + (255,))
    r(K, 0, 112, 256, 114)
    for j, y in enumerate(range(114, 168, 18)):
        for i in range(-1, 6):
            x = i * 56 + (28 if j % 2 else 0)
            r(GR, x + 1, y + 1, x + 55, y + 17); r(LG, x + 1, y + 1, x + 55, y + 2)
    im.convert("RGBA").save(OUT / "bg_battle_prison.png")
    (OUT / "bg_battle_prison.json").write_text(json.dumps({"format": 1, "kind": "battle_background", "name": "bg_battle_prison", "title": "stone prison",
        "png": "bg_battle_prison.png", "width": 256, "height": 168, "frame_w": 256, "frame_h": 168, "frames": 1, "fps": 0}, indent=1) + "\n", encoding="utf-8")


def main():
    for name, draw in (("konrad", konrad), ("atlas", atlas), ("prometheus", prometheus), ("mika", mika), ("hadrian", hadrian)):
        img = strip([draw(0, False).small(), draw(1, False).small(), draw(0, True).small()])
        write(img, f"{name}_big", 64, 80, 3, anchor="bottom_centre", frame_names=["idle0", "idle1", "hit"], hit_frame=2, sprite=name)
        meta = OUT / f"{name}_big.json"; row = json.loads(meta.read_text(encoding="utf-8")); row.update(kind="enemy_big", fps=2.0)
        meta.write_text(json.dumps(row, indent=1) + "\n", encoding="utf-8")
    bullets()
    effects()
    hadrian_edge()
    names = ["idle0", "idle1", "crouch", "leap", "strike"]
    write(strip([percy(n).small() for n in names]), "spr_pp_percy_edge", 64, 80, 5, anchor="bottom_centre", frame_names=names, sprite="percy", foot=[32, 78])
    prison()


if __name__ == "__main__":
    main()
