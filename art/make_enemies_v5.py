"""
Enemy battle sprites v5 (procedural, native 64x80 per frame, strip 192x80).
Redraws: rogue_wave, navy_sailor, petty_officer, navy_sailor_big, morgan_big.
Frames: idle0, idle1 (same sprite bobbed 1px down), hit (NES brightness remap).
Rules: palette from data/nes_palette.json only; <=5 opaque colours per frame;
<=3 opaque colours per aligned 8x8 tile; no pure black; no image model, no resampling.
Usage: python make_enemies_v5.py [--install] [--out DIR]
"""
import json, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
W, H = 64, 80
PAL = json.loads((ROOT / "data" / "nes_palette.json").read_text(encoding="utf-8"))
USABLE = {e["index"]: e["hex"] for e in PAL["entries"] if e["usable"]}
HEX2IDX = {h: i for i, h in USABLE.items() if h != "#000000"}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------ mask helpers
def _mk(fn):
    im = Image.new("L", (W, H), 0)
    fn(ImageDraw.Draw(im))
    return np.array(im) > 0


def poly(p):
    return _mk(lambda d: d.polygon(p, fill=255))


def ell(x0, y0, x1, y1):
    return _mk(lambda d: d.ellipse([x0, y0, x1, y1], fill=255))


def rect(x0, y0, x1, y1):
    return _mk(lambda d: d.rectangle([x0, y0, x1, y1], fill=255))


def line(p0, p1, w=1):
    return _mk(lambda d: d.line([p0, p1], fill=255, width=w))


def shift(m, dx, dy):
    out = np.zeros_like(m)
    ys = slice(max(dy, 0), H + min(dy, 0)); yd = slice(max(-dy, 0), H + min(-dy, 0))
    xs = slice(max(dx, 0), W + min(dx, 0)); xd = slice(max(-dx, 0), W + min(-dx, 0))
    out[ys, xs] = m[yd, xd]
    return out


def dilate(m):
    return m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)


def degrey(cv, ymax):
    g = cv.idx["grey"]
    yy = np.arange(H)[:, None]
    cv.px[(cv.px == g) & (yy < ymax) & (np.arange(W)[None, :] < 46)] = cv.idx["white"]


class Canvas:
    def __init__(self, colors):
        self.c = colors  # dict name -> hex
        self.names = list(colors)
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.px = -np.ones((H, W), int)

    def paint(self, m, ramp, shade=True, band=2, sep=None, clip=None):
        """ramp = (dark, mid, light) names; light from upper left."""
        if clip is not None:
            m = m & clip
        dark, mid, light = (self.idx[n] for n in ramp)
        self.px[m] = mid
        if shade:
            lit = m & ~shift(m, band, band)
            sh = m & ~shift(m, -band, -band) & ~lit
            self.px[lit] = light
            self.px[sh] = dark
        if sep:
            ring = dilate(m) & ~m & (self.px >= 0)
            self.px[ring] = self.idx[sep]
        return m

    def flat(self, m, name, clip=None):
        if clip is not None:
            m = m & clip
        self.px[m] = self.idx[name]

    def dot(self, x, y, name, only_on=True):
        if 0 <= x < W and 0 <= y < H and (not only_on or self.px[y, x] >= 0):
            self.px[y, x] = self.idx[name]

    def dots(self, pts, name, only_on=True):
        for x, y in pts:
            self.dot(x, y, name, only_on)

    def rgba(self):
        out = np.zeros((H, W, 4), np.uint8)
        for n, i in self.idx.items():
            out[self.px == i, :3] = rgb(self.c[n])
        out[self.px >= 0, 3] = 255
        return out


# ------------------------------------------------------------------ frame post-processing
def enforce_tiles(a):
    """a: HxWx4. Each 8x8 tile keeps <=3 opaque colours; least-used remapped to nearest."""
    for ty in range(0, H, 8):
        for tx in range(0, W, 8):
            while True:
                t = a[ty:ty + 8, tx:tx + 8]
                cnt = {}
                for y in range(8):
                    for x in range(8):
                        if t[y, x, 3]:
                            k = tuple(int(v) for v in t[y, x, :3]); cnt[k] = cnt.get(k, 0) + 1
                if len(cnt) <= 3:
                    break
                least = min(cnt, key=cnt.get)
                near = min((c for c in cnt if c != least), key=lambda c: sum((p - q) ** 2 for p, q in zip(c, least)))
                for y in range(8):
                    for x in range(8):
                        if t[y, x, 3] and tuple(int(v) for v in t[y, x, :3]) == least:
                            t[y, x, :3] = near
    return a


def bright_map(hexc):
    """NES brightness remap: one luminance row up (index+16), white at the top."""
    i = HEX2IDX[hexc]
    j = i + 16
    while j in USABLE and USABLE[j] == "#000000":
        j += 16
    if j not in USABLE:
        j = 48 if 48 in USABLE else 32
    return USABLE[j]


def make_strip(draw_fn):
    cv = draw_fn()
    f0 = cv.rgba()
    f1 = np.zeros_like(f0); f1[1:] = f0[:-1]
    f0 = enforce_tiles(f0.copy()); f1 = enforce_tiles(f1)
    hit = f0.copy()
    for y in range(H):
        for x in range(W):
            if hit[y, x, 3]:
                h = "#%02x%02x%02x" % tuple(int(v) for v in hit[y, x, :3])
                hit[y, x, :3] = rgb(bright_map(h))
    hit = enforce_tiles(hit)
    strip = np.concatenate([f0, f1, hit], axis=1)
    return Image.fromarray(strip, "RGBA")


# ------------------------------------------------------------------ rogue_wave
def rogue_wave():
    cv = Canvas(dict(deep="#0000bc", mid="#0058f8", lite="#3cbcfc", pale="#a4e4fc", foam="#f8f8f8"))
    R = ("deep", "mid", "lite")
    yy, xx = np.mgrid[0:H, 0:W]
    left = poly([(2, 77), (2, 54), (4, 44), (8, 36), (14, 30), (21, 26), (30, 24), (36, 24), (36, 77)])
    arc = ell(9, 23, 55, 69)
    barrel = ell(22, 36, 46, 63)
    front = poly([(30, 68), (38, 64), (46, 61), (54, 60), (62, 60), (62, 77), (30, 77)])
    base = rect(2, 68, 62, 77)
    # the curl ends in a thin lip at the right, below it the barrel mouth is open
    cut = ~poly([(40, 47), (62, 58), (62, 70), (30, 70)])
    wave = (left | (arc & cut) | front | base) & ~(barrel & ~front)
    hollow = barrel & ~front & (arc | left)
    cv.paint(wave, R, band=2)
    # barrel interior: deep at the top, mid wall lower down with a dither seam
    cv.flat(hollow, "deep")
    wall = hollow & (yy >= 54 + ((xx + 1) % 2))
    cv.flat(wall, "mid")
    cv.flat(hollow & (yy >= 59), "lite")
    cv.flat(hollow & (yy == 53) & (xx % 2 == 0), "mid")
    # open mouth under the lip: transparent so the black backdrop reads as air
    # crest light band on the outer top-left of the arc
    crest = arc & ~ell(14, 29, 50, 65) & cut & ~hollow
    cv.flat(crest & (xx + yy < 120), "lite")
    cv.flat(crest & (xx + yy < 120) & ~shift(crest, 0, 2), "pale")
    # dither band near the base
    cv.flat(wave & (yy >= 64) & (yy < 70) & ((xx + yy) % 2 == 0) & (xx < 34), "deep")
    cv.flat(wave & (yy >= 70) & (yy < 75) & ((xx + yy) % 2 == 0), "lite")
    cv.flat(wave & (yy >= 75), "deep")
    for a, b in [((4, 56), (6, 42)), ((8, 60), (11, 46)), ((12, 62), (15, 52))]:
        cv.flat(line(a, b, 1) & wave & ~hollow, "lite")
    foam = [(18, 27), (19, 27), (18, 28), (24, 25), (25, 25), (24, 26), (31, 24), (32, 24), (31, 25),
            (39, 27), (40, 27), (40, 28), (45, 31), (46, 31), (46, 32), (49, 37), (50, 37), (50, 38),
            (51, 44), (52, 44), (51, 45), (48, 49), (49, 49), (47, 51), (46, 53), (44, 54)]
    cv.dots(foam, "foam", only_on=False)
    cv.dots([(11, 33), (12, 33), (8, 38), (9, 38), (6, 44)], "foam")
    cv.dots([(22, 20), (29, 17), (36, 19), (43, 24), (14, 25), (47, 29), (53, 36), (54, 48)], "foam", only_on=False)
    cv.dots([(21, 22), (35, 21), (45, 27)], "pale", only_on=False)
    for (x0, y0, ln) in [(40, 63, 4), (48, 62, 5), (55, 63, 4), (44, 67, 3), (54, 68, 4), (36, 71, 3)]:
        cv.flat(rect(x0, y0, x0 + ln, y0), "foam", clip=wave)
    cv.dots([(34, 60), (36, 59), (38, 58)], "foam")
    return cv


# ------------------------------------------------------------------ sailors
SAIL = dict(navy="#0000bc", white="#f8f8f8", grey="#bcbcbc", skin="#f0d0b0", red="#f83800")
NV, WH, GR, SK, RD = "navy", "white", "grey", "skin", "red"


def sailor_figure(cv, s, ox, oy, top, big=False):
    """s: scale factor handled by explicit numbers via a table; ox shifts x."""
    pass


def navy_sailor():
    cv = Canvas(SAIL)
    X = lambda x: x
    # legs with bell bottoms
    cv.paint(poly([(24, 62), (31, 62), (31, 72), (32, 76), (23, 76), (24, 72)]), (NV, NV, NV), shade=False)
    cv.paint(poly([(33, 62), (40, 62), (40, 72), (41, 76), (32, 76), (33, 72)]), (NV, NV, NV), shade=False)
    cv.flat(rect(31, 62, 32, 76), "grey")  # gap shows the grey of the far trouser crease
    cv.px[62:77, 31:33] = -1
    cv.dots([(25, 75), (26, 75), (35, 75), (36, 75)], "grey")
    cv.dots([(24, 65), (24, 66), (33, 65), (33, 66)], "grey")
    # shirt
    shirt = poly([(22, 45), (42, 45), (41, 63), (23, 63)])
    cv.paint(shirt, (GR, WH, WH), band=2)
    # belt line
    cv.flat(rect(23, 61, 41, 62), "navy")
    # arms (white sleeves, navy cuffs, skin hands)
    la = poly([(17, 47), (23, 46), (22, 59), (17, 59)])
    cv.paint(la, (GR, WH, WH), sep="navy")
    cv.flat(rect(17, 58, 22, 60), "navy")
    cv.paint(ell(17, 60, 21, 64), (SK, SK, SK), shade=False, sep="navy")
    ra = poly([(41, 46), (47, 47), (47, 59), (42, 59)])
    cv.paint(ra, (GR, WH, WH), sep="navy")
    cv.flat(rect(42, 58, 47, 60), "navy")
    cv.paint(ell(43, 60, 47, 64), (SK, SK, SK), shade=False, sep="navy")
    # club (red-banded)
    club = line((46, 63), (51, 44), 3)
    cv.paint(club, (GR, GR, GR), shade=False, sep="navy")
    cv.flat(line((49, 52), (50, 49), 3), "red", clip=club)
    cv.paint(ell(48, 40, 53, 46), (GR, GR, GR), shade=False, sep="navy")
    # collar: navy bib with V of skin and white piping
    collar = poly([(22, 45), (42, 45), (40, 51), (32, 58), (24, 51)])
    cv.paint(collar, (NV, NV, NV), shade=False)
    cv.flat(poly([(28, 45), (36, 45), (32, 52)]), "skin")
    cv.flat(line((24, 50), (31, 57), 1), "white", clip=collar)
    cv.flat(line((40, 50), (33, 57), 1), "white", clip=collar)
    cv.flat(line((25, 48), (28, 51), 1), "white", clip=collar)
    cv.flat(line((39, 48), (36, 51), 1), "white", clip=collar)
    # neck + head
    cv.paint(rect(29, 42, 35, 46), (SK, SK, SK), shade=False)
    head = ell(25, 31, 39, 44)
    cv.paint(head, (SK, SK, SK), shade=False)
    cv.flat(rect(24, 36, 25, 40), "skin"); cv.flat(rect(39, 36, 40, 40), "skin")
    cv.dots([(28, 37), (28, 38), (35, 37), (35, 38)], "navy")
    cv.dots([(31, 41), (32, 41), (33, 41)], "navy")
    # cap: flat round white with grey underside and red ribbon
    cap = ell(23, 24, 41, 32)
    cv.paint(cap, (WH, WH, WH), shade=False)
    cv.flat(rect(23, 29, 41, 30), "red", clip=cap)
    cv.flat(rect(24, 27, 26, 27), "grey", clip=cap); cv.flat(rect(38, 28, 40, 29), "grey", clip=cap)
    degrey(cv, 51)
    return cv


def petty_officer():
    cv = Canvas(dict(navy="#0000bc", coat="#0058f8", white="#f8f8f8", skin="#f0d0b0", gold="#f8b800"))
    NV, CT, WH, SK, GD = "navy", "coat", "white", "skin", "gold"
    # legs and boots
    cv.paint(poly([(23, 58), (31, 58), (31, 72), (31, 76), (22, 76), (23, 70)]), (NV, NV, NV), shade=False)
    cv.paint(poly([(33, 58), (41, 58), (41, 70), (42, 76), (33, 76), (33, 72)]), (NV, NV, NV), shade=False)
    cv.px[58:77, 31:33] = -1
    cv.dots([(23, 75), (24, 75), (25, 75), (34, 75), (35, 75), (36, 75)], "white")
    # akimbo left arm (viewer left): shoulder, elbow out, hand on hip
    cv.paint(line((21, 43), (13, 50), 5), (NV, CT, CT), sep=NV)
    cv.paint(line((13, 50), (20, 57), 5), (NV, CT, CT), sep=NV)
    cv.paint(ell(18, 55, 22, 59), (WH, WH, WH), shade=False, sep=NV)
    # baton arm (viewer right)
    cv.paint(line((43, 43), (46, 54), 5), (NV, CT, CT), sep=NV)
    cv.paint(ell(44, 54, 48, 58), (WH, WH, WH), shade=False, sep=NV)
    cv.paint(line((46, 56), (46, 38), 2), (WH, WH, WH), shade=False, sep=NV)
    cv.flat(rect(45, 38, 47, 39), "gold")
    # coat torso, straight shoulders
    coat = poly([(20, 41), (44, 41), (42, 59), (22, 59)])
    cv.paint(coat, (NV, CT, CT), band=2)
    # double buttons
    for y in (46, 50, 54):
        cv.dot(28, y, "gold"); cv.dot(36, y, "gold")
    cv.flat(rect(22, 56, 42, 57), "navy")
    cv.flat(rect(30, 56, 34, 57), "gold")
    # epaulettes
    cv.paint(rect(18, 40, 23, 43), (GD, GD, GD), shade=False, sep=NV)
    cv.paint(rect(41, 40, 46, 43), (GD, GD, GD), shade=False, sep=NV)
    # neck, head
    cv.paint(rect(29, 38, 35, 42), (SK, SK, SK), shade=False)
    cv.flat(poly([(28, 41), (36, 41), (32, 48)]), "white")
    head = ell(25, 29, 39, 41)
    cv.paint(head, (SK, SK, SK), shade=False, sep=NV)
    cv.dots([(28, 35), (28, 36), (35, 35), (35, 36)], "navy")
    cv.dots([(30, 39), (31, 39), (32, 39), (33, 39)], "navy")
    # peaked cap: tall flat white top, navy band, gold badge, visor
    cv.paint(poly([(23, 24), (41, 24), (43, 30), (21, 30)]), (WH, WH, WH), shade=False, sep=NV)
    cv.flat(rect(22, 28, 42, 30), "navy")
    cv.paint(rect(24, 30, 42, 32), (NV, NV, NV), shade=False)
    cv.flat(rect(31, 27, 33, 29), "gold")
    cv.dots([(24, 25), (25, 25), (26, 25)], "coat", only_on=False)
    return cv


def navy_sailor_big():
    cv = Canvas(SAIL)
    # legs: flared bell bottoms
    cv.paint(poly([(22, 54), (31, 54), (31, 70), (32, 76), (21, 76), (22, 70)]), (NV, NV, NV), shade=False)
    cv.paint(poly([(33, 54), (42, 54), (42, 70), (43, 76), (32, 76), (33, 70)]), (NV, NV, NV), shade=False)
    cv.px[54:77, 31:33] = -1
    cv.dots([(23, 75), (24, 75), (25, 75), (35, 75), (36, 75), (37, 75)], "grey")
    cv.dots([(23, 58), (23, 59), (34, 58), (34, 59)], "grey")
    # shirt
    cv.paint(poly([(20, 35), (44, 35), (43, 55), (21, 55)]), (GR, WH, WH), band=2)
    # belt with buckle
    cv.flat(rect(21, 52, 43, 54), "navy")
    cv.flat(rect(29, 51, 34, 55), "red")
    cv.dot(31, 53, "navy"); cv.dot(32, 53, "navy")
    # arms
    cv.paint(poly([(14, 37), (21, 35), (20, 50), (14, 50)]), (GR, WH, WH), sep=NV)
    cv.flat(rect(14, 41, 20, 42), "red"); cv.flat(rect(14, 45, 20, 46), "red")
    cv.flat(rect(14, 49, 20, 51), "navy")
    cv.paint(ell(14, 51, 20, 57), (SK, SK, SK), shade=False, sep=NV)
    cv.paint(poly([(43, 35), (50, 37), (50, 50), (44, 50)]), (GR, WH, WH), sep=NV)
    cv.flat(rect(44, 41, 50, 42), "red"); cv.flat(rect(44, 45, 50, 46), "red")
    cv.flat(rect(44, 49, 50, 51), "navy")
    cv.paint(ell(45, 51, 51, 57), (SK, SK, SK), shade=False, sep=NV)
    # cutlass: grey blade up and out, red hilt
    cv.paint(line((51, 52), (57, 22), 3), (GR, GR, GR), shade=False, sep=NV)
    cv.dots([(57, 21), (58, 20)], "grey", only_on=False)
    cv.paint(rect(49, 51, 55, 53), (RD, RD, RD), shade=False)
    # collar
    collar = poly([(20, 34), (44, 34), (42, 41), (32, 49), (22, 41)])
    cv.paint(collar, (NV, NV, NV), shade=False)
    cv.flat(poly([(28, 34), (36, 34), (32, 42)]), "skin")
    cv.flat(line((22, 40), (31, 48), 1), "white", clip=collar)
    cv.flat(line((42, 40), (33, 48), 1), "white", clip=collar)
    cv.flat(line((23, 37), (27, 41), 1), "white", clip=collar)
    cv.flat(line((41, 37), (37, 41), 1), "white", clip=collar)
    # neck then head (3-4 heads tall: head+cap 20 of 64)
    cv.paint(rect(28, 30, 36, 36), (SK, SK, SK), shade=False)
    head = ell(24, 19, 40, 32)
    cv.paint(head, (SK, SK, SK), shade=False)
    cv.flat(rect(23, 24, 24, 28), "skin"); cv.flat(rect(40, 24, 41, 28), "skin")
    cv.dots([(28, 25), (28, 26), (36, 25), (36, 26)], "navy")
    cv.dots([(31, 29), (32, 29), (33, 29)], "navy")
    # cap
    cap = ell(21, 11, 43, 22)
    cv.paint(cap, (WH, WH, WH), shade=False)
    cv.flat(rect(21, 19, 43, 20), "red", clip=cap)
    cv.dots([(22, 21), (42, 21)], "red", only_on=False)
    cv.flat(rect(24, 14, 27, 15), "grey", clip=cap); cv.flat(rect(38, 17, 41, 18), "grey", clip=cap)
    degrey(cv, 53)
    return cv


# ------------------------------------------------------------------ Morgan
def morgan_big():
    cv = Canvas(dict(bark="#503000", coat="#a80020", skin="#f0d0b0", gold="#f8b800", white="#f8f8f8"))
    BK, CT, SK, GD, WH = "bark", "coat", "skin", "gold", "white"
    # legs and cuffed boots
    cv.paint(poly([(21, 62), (30, 62), (30, 72), (31, 77), (17, 77), (20, 72)]), (BK, BK, BK), shade=False, sep=BK)
    cv.paint(poly([(33, 62), (42, 62), (43, 72), (46, 77), (32, 77), (33, 72)]), (BK, BK, BK), shade=False, sep=BK)
    cv.px[62:78, 30:33] = -1
    cv.flat(rect(20, 70, 30, 71), "gold"); cv.flat(rect(33, 70, 43, 71), "gold")
    cv.dots([(19, 76), (20, 76), (21, 76), (35, 76), (36, 76), (37, 76)], "skin")
    # sword arm behind coat edge: right arm raised
    cv.paint(line((46, 33), (53, 40), 6), (BK, CT, CT), sep=BK)
    cv.paint(line((53, 40), (52, 31), 5), (BK, CT, CT), sep=BK)
    cv.flat(rect(50, 34, 55, 35), "gold")
    # cutlass: blade white, curved diagonal up-right
    blade = line((52, 30), (57, 14), 3) | line((57, 14), (60, 4), 3)
    cv.paint(blade, (WH, WH, WH), shade=False, sep=BK)
    cv.dots([(61, 3), (60, 2)], "white", only_on=False)
    cv.flat(rect(49, 29, 56, 30), "gold")
    cv.paint(ell(51, 29, 55, 34), (SK, SK, SK), shade=False, sep=BK)
    # coat skirt (flared) then torso
    skirt = poly([(19, 48), (45, 48), (51, 66), (13, 66)])
    cv.paint(skirt, (BK, CT, CT), band=2)
    cv.flat(line((32, 48), (32, 66), 1), "bark")
    cv.flat(rect(13, 65, 51, 66), "gold", clip=skirt)
    torso = poly([(14, 29), (50, 29), (45, 49), (19, 49)])
    cv.paint(torso, (BK, CT, CT), band=2)
    # lapels gold trim and chest shirt
    cv.flat(poly([(27, 29), (37, 29), (32, 41)]), "white")
    cv.flat(line((26, 29), (31, 41), 1), "gold"); cv.flat(line((38, 29), (33, 41), 1), "gold")
    for y in (42, 46, 50, 54, 58, 62):
        cv.dots([(30, y), (34, y)], "gold")
    cv.flat(rect(19, 47, 45, 49), "bark")
    cv.flat(rect(29, 46, 35, 50), "gold"); cv.flat(rect(31, 47, 33, 49), "bark")
    # left arm hanging, gold cuff, fist
    cv.paint(line((16, 33), (10, 47), 6), (BK, CT, CT), sep=BK)
    cv.paint(line((10, 47), (10, 54), 5), (BK, CT, CT), sep=BK)
    cv.flat(rect(8, 52, 12, 53), "gold")
    cv.paint(ell(7, 54, 13, 60), (SK, SK, SK), shade=False, sep=BK)
    # epaulette gold
    cv.paint(rect(13, 28, 20, 31), (GD, GD, GD), shade=False, sep=BK)
    cv.paint(rect(44, 28, 51, 31), (GD, GD, GD), shade=False, sep=BK)
    # head
    cv.paint(rect(28, 26, 36, 31), (SK, SK, SK), shade=False)
    head = ell(22, 14, 42, 29)
    cv.paint(head, (SK, SK, SK), shade=False, sep=BK)
    # beard and moustache
    cv.paint(poly([(21, 24), (43, 24), (41, 31), (36, 36), (28, 36), (23, 31)]), (BK, BK, BK), shade=False)
    cv.flat(rect(28, 24, 36, 25), "skin"); cv.dots([(31, 26), (32, 26)], "skin")
    cv.flat(rect(28, 27, 36, 27), "bark")
    cv.flat(rect(30, 29, 34, 29), "white")  # teeth grin
    # eye patch and eye
    cv.flat(rect(25, 19, 29, 22), "bark"); cv.flat(line((22, 17), (30, 23), 1), "bark")
    cv.flat(rect(35, 19, 37, 21), "white"); cv.dot(36, 20, "bark")
    # tricorn: wide, upturned corners, gold trim, skull
    hat = poly([(5, 10), (13, 5), (21, 3), (32, 1), (43, 3), (51, 5), (59, 10), (50, 14), (42, 16), (32, 17), (22, 16), (14, 14)])
    cv.paint(hat, (BK, BK, BK), shade=False, sep=BK)
    cv.flat(line((8, 11), (24, 15), 1), "gold", clip=hat)
    cv.flat(line((56, 11), (40, 15), 1), "gold", clip=hat)
    cv.flat(rect(24, 15, 40, 16), "gold", clip=hat)
    cv.flat(rect(30, 6, 34, 9), "white")
    cv.dots([(31, 7), (33, 7)], "bark"); cv.dot(32, 9, "bark")
    cv.dots([(28, 11), (36, 11)], "white")
    return cv


SPRITES = [
    ("rogue_wave", rogue_wave),
    ("navy_sailor", navy_sailor),
    ("petty_officer", petty_officer),
    ("navy_sailor_big", navy_sailor_big),
    ("morgan_big", morgan_big),
]


def check(strip, name):
    a = np.array(strip)
    ok = a.shape == (80, 192, 4)
    pal = {rgb(h) for h in USABLE.values()}
    pal.discard((0, 0, 0))
    msgs = []
    for f in range(3):
        fr = a[:, f * 64:(f + 1) * 64]
        cols = {tuple(int(v) for v in p[:3]) for p in fr.reshape(-1, 4) if p[3]}
        if len(cols) > 5: ok = False; msgs.append(f"frame{f} colours={len(cols)}")
        if not cols <= pal: ok = False; msgs.append(f"frame{f} off palette {cols - pal}")
        for ty in range(0, 80, 8):
            for tx in range(0, 64, 8):
                t = fr[ty:ty + 8, tx:tx + 8]
                tc = {tuple(int(v) for v in p[:3]) for p in t.reshape(-1, 4) if p[3]}
                if len(tc) > 3: ok = False; msgs.append(f"frame{f} tile({tx},{ty}) colours={len(tc)}")
    return ok, msgs


def main():
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "art" / "_v5_out"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGBA", (192 * 3, 80 * 3 * len(SPRITES) // 2 + 80), (24, 24, 24, 255))
    allok = True
    for k, (name, fn) in enumerate(SPRITES):
        strip = make_strip(fn)
        strip.save(out / f"{name}.png")
        ok, msgs = check(strip, name)
        allok &= ok
        print(name, "OK" if ok else "FAIL", msgs[:4])
        big = strip.resize((192 * 4, 80 * 4), Image.NEAREST)
        bg = Image.new("RGBA", big.size, (0, 0, 0, 255)); bg.alpha_composite(big); bg.save(out / f"{name}_4x.png")
        s3 = strip.resize((192 * 3, 80 * 3), Image.NEAREST)
        yy = (k * 80 * 3)
        if yy + 240 <= sheet.height:
            sheet.paste(Image.new("RGBA", s3.size, (0, 0, 0, 255)), (0, yy)); sheet.alpha_composite(s3, (0, yy))
    sheet.save(out / "contact_sheet.png")
    if "--install" in sys.argv:
        if not allok:
            print("not installing: checks failed"); return
        dests = [ROOT / "game" / "datafiles" / "art"]
        op = ROOT / "output" / "PrimordialParadox" / "art"
        if op.exists():
            dests.append(op)
        for name, _ in SPRITES:
            for d in dests:
                dest = d / f"{name}.png"; bak = d / f"{name}.png.bak-20261128-v5"
                if dest.exists() and not bak.exists():
                    shutil.copy2(dest, bak)
                shutil.copy2(out / f"{name}.png", dest)
                print("installed", dest)


if __name__ == "__main__":
    main()
