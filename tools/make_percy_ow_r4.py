"""Build percy_ow_r3.png (128x24, 8 frames of 16x24) from the accepted battle stance percy_big.png (front frame).

Bug fix 2026-12-12: the old overworld sheet looked incomplete (floating head, half a body). This sheet is the
battle Percy reduced 4:1 so the overworld and battle figures match, with only the colours the sheet already held
(navy, white, grey, brown, skin, black). Frame order: down idle, down walk, up idle, up walk, right idle, right walk,
left idle, left walk. Run from the repo root: python tools/make_percy_ow_r4.py
"""
from collections import Counter
from PIL import Image
ROOT = "game/"
NAVY, WHITE, GREY, BROWN, SKIN, BLACK = (0,64,88), (252,252,252), (188,188,188), (80,48,0), (240,208,176), (0,0,0)
ORANGE, YELLOW = (228,92,16), (248,184,0)
MAP = {ORANGE: BROWN, YELLOW: GREY}
big = Image.open(ROOT + "datafiles/art/percy_big.png").convert("RGBA").crop((12, 0, 52, 80))
def reduce(src):
    out = Image.new("RGBA", (10, 20), (0, 0, 0, 0))
    for by in range(20):
        for bx in range(10):
            c = Counter()
            for y in range(4):
                for x in range(4):
                    p = src.getpixel((bx*4+x, by*4+y))
                    if p[3] > 0 and p[:3] not in (YELLOW, GREY): c[MAP.get(p[:3], p[:3])] += 1
            if sum(c.values()) < 6: continue
            col = c.most_common(1)[0][0]
            if c[BLACK] >= 2 and by < 7: col = BLACK
            elif c[SKIN] >= 3 and by < 7: col = SKIN
            out.putpixel((bx, by), col + (255,))
    return out
fig = reduce(big)
def head_to_hair(im):
    o = im.copy()
    for y in range(9):
        for x in range(10):
            if o.getpixel((x, y))[3] and o.getpixel((x, y))[:3] in (SKIN, BLACK): o.putpixel((x, y), BROWN + (255,))
    return o
def put(fig_img, dx, lift, mirror=False):
    f = Image.new("RGBA", (16, 24), (0, 0, 0, 0))
    f.alpha_composite(fig_img, (3 + dx, 3 - lift))
    # The trident: a grey pole at x 13 with two side prongs, one row lower on a walk frame like the body.
    for y in range(4 - lift, 22 - lift): f.putpixel((13, y), GREY + (255,))
    for y in (3 - lift, 4 - lift):
        f.putpixel((12, y), GREY + (255,)); f.putpixel((14, y), GREY + (255,))
    f.putpixel((13, 3 - lift), GREY + (255,))
    return f
back = head_to_hair(fig)
frames = [put(fig, 0, 0), put(fig, 0, 1), put(back, 0, 0), put(back, 0, 1)]
r_idle, r_walk = put(fig, -1, 0), put(fig, -1, 1)
frames += [r_idle, r_walk, r_idle.transpose(Image.Transpose.FLIP_LEFT_RIGHT), r_walk.transpose(Image.Transpose.FLIP_LEFT_RIGHT)]
sheet = Image.new("RGBA", (128, 24), (0, 0, 0, 0))
for i, f in enumerate(frames): sheet.alpha_composite(f, (i*16, 0))
for p in ("sprites_src/chars/percy_ow_r3.png", "datafiles/art/percy_ow_r3.png"): sheet.save(ROOT + p)
