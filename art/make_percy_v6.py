"""
Percy Skye battle sprites v6 (procedural, no image model in the game art, no resampling).
Outputs: percy_big.png (boss, 192x80: idle0, idle1 bobbed 1px, hit = NES brightness remap)
         percy_battle.png (party, 168x32: 7 frames of 24x32, bob [0,0,-1,-1,0,0,1])
Rules: palette from data/nes_palette.json only; <=5 opaque colours per frame; <=3 opaque
colours per aligned 8x8 tile; no pure black; light from upper left.
Usage: python make_percy_v6.py [--install] [--out DIR]
Reuses the helpers of make_enemies_v5.py (Canvas, masks, enforce_tiles, make_strip, check).
"""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_enemies_v5 as E
from make_enemies_v5 import Canvas, poly, ell, rect, line, rgb, USABLE, enforce_tiles

ROOT = E.ROOT


def aura(cv):
    """Sea water-light halo: dithered pale-cyan ring behind and around the figure (outside it only),
    plus a dashed water ring at the feet. Ember decision logged in ember_log.md."""
    fig = cv.px >= 0
    d = [fig]
    for _ in range(7):
        d.append(E.dilate(d[-1]))
    yy, xx = np.mgrid[0:E.H, 0:E.W]
    ring1 = d[3] & ~d[2]
    ring2 = d[5] & ~d[3]
    ring3 = d[7] & ~d[6]
    halo = (ring1 & ((xx % 6 == 0) & (yy % 6 == 0)))
    for cx, cy in [(3, 14), (4, 40), (58, 10), (60, 44), (58, 68), (2, 64), (24, 2), (47, 3), (22, 76)]:
        halo |= ((xx >= cx) & (xx <= cx + 2) & (yy >= cy) & (yy <= cy + 1)) | ((xx == cx) & (yy == cy + 2))
    halo &= (yy < 76)
    cv.px[halo & (cv.px < 0)] = cv.idx["white"]
    feet = (yy == 79) & (((xx // 2) % 2) == 0) & (xx > 14) & (xx < 54)
    cv.px[feet & (cv.px < 0)] = cv.idx["white"]


# ------------------------------------------------------------------ boss Percy (64x80)
def percy_big():
    cv = Canvas(dict(navy="#0000bc", ginger="#a81000", skin="#f0d0b0", gold="#f8b800", white="#a4e4fc"))
    NV, GN, SK, GD, WH = "navy", "ginger", "skin", "gold", "white"
    yy, xx = np.mgrid[0:E.H, 0:E.W]
    # sea spray behind him (white specks), drawn first so the figure covers them
    spray = [(4, 30), (3, 40), (6, 55), (2, 62), (5, 70), (58, 28), (60, 38), (57, 50), (61, 60), (59, 70),
             (24, 74), (45, 76), (14, 77), (52, 74), (8, 66), (56, 20), (27, 4), (47, 6)]
    # trident (his right hand, viewer's left): shaft x 11..12, planted on the ground line
    cv.flat(rect(11, 8, 12, 78), "gold")
    cv.flat(rect(5, 2, 6, 10), "gold"); cv.flat(rect(17, 2, 18, 10), "gold")
    cv.flat(rect(11, 0, 12, 10), "gold")
    cv.flat(rect(5, 10, 18, 12), "gold")
    cv.flat(rect(8, 12, 15, 13), "gold")
    cv.dots([(4, 3), (7, 3), (19, 3), (16, 3), (10, 1), (13, 1)], "gold", only_on=False)
    cv.dots([(11, y) for y in (16, 22, 28, 34, 60, 66, 72)], "white")  # light glints, left edge of shaft
    cv.dots([(5, 3), (5, 5), (17, 3)], "white")
    # legs and boots (ginger-brown leather)
    cv.paint(poly([(21, 66), (32, 66), (32, 72), (33, 78), (20, 78), (21, 72)]), (NV, NV, NV), shade=False)
    cv.paint(poly([(36, 66), (47, 66), (46, 72), (49, 78), (36, 78), (36, 72)]), (NV, NV, NV), shade=False)
    cv.px[66:79, 33:36] = -1
    cv.flat(poly([(18, 73), (33, 73), (33, 78), (16, 78)]), "ginger")
    cv.flat(poly([(36, 73), (48, 73), (52, 78), (36, 78)]), "ginger")
    cv.dots([(19, 74), (20, 74), (21, 74), (37, 74), (38, 74), (39, 74)], "skin")
    # arms hang away from the torso so a 1 px gap separates them (no black outline allowed)
    larm = poly([(12, 33), (22, 33), (17, 50), (8, 50)])
    rarm = poly([(46, 33), (56, 33), (60, 50), (51, 50)])
    cv.flat(larm, "navy"); cv.flat(rarm, "navy")
    # gold cuff stripes (lieutenant: two bars) and fists
    cv.flat(rect(9, 46, 16, 46), "gold"); cv.flat(rect(9, 49, 17, 49), "gold")
    cv.flat(rect(52, 46, 59, 46), "gold"); cv.flat(rect(51, 49, 59, 49), "gold")
    cv.paint(ell(8, 50, 16, 58), (SK, SK, SK), shade=False)       # fist closes round the shaft
    cv.flat(rect(11, 51, 12, 57), "gold")                          # shaft shows through the grip
    cv.dots([(10, 51), (10, 52)], "white")
    cv.paint(ell(52, 51, 60, 59), (SK, SK, SK), shade=False)
    cv.dots([(55, 56), (56, 56), (57, 56)], "ginger")
    # torso: broad, stocky, straight sides
    torso = poly([(15, 32), (53, 32), (51, 67), (17, 67)])
    gap = E.dilate(torso) & ~torso
    cv.px[gap & (larm | rarm) & (yy >= 36)] = -1
    cv.flat(torso, "navy")
    # white shirt V with navy tie
    cv.flat(poly([(26, 31), (42, 31), (34, 48)]), "white")
    cv.flat(poly([(33, 34), (35, 34), (36, 46), (34, 48), (32, 46)]), "navy")
    cv.flat(rect(32, 33, 36, 34), "navy")
    # double breasted gold buttons, two columns of three
    for y in (51, 56, 61):
        cv.flat(rect(26, y, 27, y + 1), "gold"); cv.flat(rect(41, y, 42, y + 1), "gold")
    # lapel creases (white edge), left lit
    cv.flat(line((27, 33), (31, 47), 1), "white", clip=torso & ~E.poly([(27, 31), (41, 31), (34, 48)]))
    cv.dots([(18, 36), (18, 37), (19, 38), (19, 39), (20, 40)], "white")  # rim light upper left of jacket
    cv.flat(rect(19, 66, 49, 66), "gold", clip=torso)               # hem trim
    # shoulder boards (rank)
    cv.flat(rect(13, 31, 21, 33), "gold"); cv.flat(rect(47, 31, 55, 33), "gold")
    cv.dots([(17, 32), (19, 32), (21, 32), (47, 32), (49, 32), (51, 32)], "navy")
    # neck, head
    cv.flat(rect(29, 29, 39, 33), "skin")
    cv.flat(rect(30, 33, 38, 33), "skin")
    # face, sideburns, full beard, peaked cap (as in the approved portrait)
    cv.flat(ell(25, 13, 43, 28), "skin")                             # face
    cv.flat(rect(25, 15, 26, 21), "ginger"); cv.flat(rect(42, 15, 43, 21), "ginger")  # sideburns
    beard = poly([(25, 21), (43, 21), (42, 27), (38, 32), (30, 32), (26, 27)])
    cv.flat(beard, "ginger")
    cv.flat(rect(29, 21, 39, 23), "skin")                            # cheeks above moustache
    cv.flat(rect(30, 24, 38, 25), "ginger")                          # moustache
    cv.flat(rect(32, 27, 36, 27), "skin")                            # mouth
    cv.flat(rect(28, 17, 32, 17), "ginger"); cv.flat(rect(36, 17, 40, 17), "ginger")  # brows
    cv.dots([(30, 19), (31, 19), (37, 19), (38, 19)], "navy")        # eyes
    cv.dot(29, 19, "white"); cv.dot(36, 19, "white")
    cv.dots([(34, 20), (34, 21), (35, 21)], "skin")
    cv.dots([(28, 20), (29, 20), (28, 21)], "white")                 # lit cheek
    cap = ell(23, 5, 45, 17) & ~rect(0, 15, 64, 20)
    cv.flat(cap, "navy")
    cv.flat(rect(25, 15, 43, 16), "navy")                            # visor
    cv.flat(rect(23, 13, 45, 14), "navy")
    cv.flat(rect(32, 8, 36, 11), "gold"); cv.dots([(33, 9), (34, 9), (34, 10)], "navy")  # badge
    cv.dots([(27, 8), (28, 8), (26, 10), (27, 7)], "white")          # light on cap, upper left
    cv.dots(spray, "white", only_on=False)
    aura(cv)
    return cv


# ------------------------------------------------------------------ party Percy (24x32)
PW, PH = 24, 32
PCOL = dict(D="#008888", N="#0000bc", H="#e45c10", K="#f0d0b0", G="#f8b800")

# walk poses: (leg rows, rear arm x shift, body bob). Rows below are put(y, x, string).
LEGS = {
    "stand": [(23, 5, "NNNN.NNNN"), (24, 5, "NNNN.NNNN"), (25, 5, "NNNN.NNNN"), (26, 5, "NNNN.NNNN"), (27, 5, "NNNN.NNNN"),
              (28, 4, "HHHHH.HHHHH"), (29, 4, "HHHHHDHHHHHH"), (30, 4, "HHHHHDHHHHHH"), (31, 4, "DDDDDDDDDDDD")],
    "A": [(23, 5, "NNNN.NNNN"), (24, 4, "NNNN..NNNN"), (25, 3, "NNNN...NNNN"), (26, 3, "NNNN....NNNN"), (27, 2, "NNNN.....NNNN"),
          (28, 1, "HHHHH.....HHHHHH"), (29, 1, "HHHHHD....HHHHHHH"), (30, 1, "HHHHHD....HHHHHHH"), (31, 1, "DDDDDD....DDDDDDD")],
    "B": [(23, 5, "NNNN.NNNN"), (24, 5, "NNN..NNNN"), (25, 4, "NNN...NNNN"), (26, 4, "NNN....NNNN"), (27, 3, "NNN.....NNNN"),
          (28, 2, "HHHH.....HHHHHH"), (29, 2, "HHHHD....HHHHHHH"), (30, 2, "HHHHD....HHHHHHH"), (31, 2, "DDDDD....DDDDDDD")],
    "pass": [(23, 6, "NNNDNNN"), (24, 6, "NNNDNNN"), (25, 6, "NNN.NNN"), (26, 6, "NNN.NNN"), (27, 7, "NN.NNN"),
             (28, 7, "NN.HHHH"), (29, 5, "HHHHDDHHHHH"), (30, 5, "HHHHHDHHHHH"), (31, 5, "DDDDDDDDDDD")],
}
# frame order: stand, A, pass, B, pass, A, stand ; (leg pose, rear-arm dx, bob)
CYCLE = [("stand", 0, 0), ("A", 1, 0), ("pass", 0, -1), ("B", -1, 0), ("pass", 0, -1), ("A", 1, 0), ("stand", 0, 0)]


def enforce_party(a):
    for ty in range(0, PH, 8):
        for tx in range(0, PW, 8):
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


def trident_grid():
    g = [["."] * PW for _ in range(PH)]

    def put(y, x0, s):
        for i, ch in enumerate(s):
            if ch != ".":
                g[y][x0 + i] = ch
    for y in range(0, 3):
        put(y, 15, "G"); put(y, 18, "GG"); put(y, 22, "G")
    put(3, 15, "GGGGGGGG"); put(4, 17, "GGGG")
    for y in range(5, 32):
        put(y, 18, "GG")
    return g


def body_grid(leg, adx):
    g = [["."] * PW for _ in range(PH)]

    def put(y, x0, s):
        for i, ch in enumerate(s):
            if ch != "." and 0 <= x0 + i < PW:
                g[y][x0 + i] = ch
    put(3, 6, "NNNNNN"); put(4, 5, "NNNGGNNNN"); put(5, 5, "NNNGGNNNNN"); put(6, 4, "HNNNNNNNNNNN")
    put(7, 4, "HHKKKKKDK"); put(8, 4, "HHKKKKKKKK"); put(9, 4, "HHHKKHHHHH"); put(10, 4, "HHHHHHHHHHH")
    put(11, 5, "HHHHHHHHH"); put(12, 6, "HHHHHH")
    put(13, 4, "GGNNNNNNNGG"); put(14, 3, "NNNNNKDKNNNNN"); put(15, 3, "NNNNNNKDNNNNN")
    put(16, 3, "NNNDNNNDNNGNN"); put(17, 3, "NNNDNNNDNNGNN"); put(18, 3, "NNNDNNNDNNNNN")
    put(19, 3, "NNNDNNNDNNGNN"); put(20, 3, "NNNDNNNNNNGNN"); put(21, 3, "NNNDNNNNNNNNN")
    put(22, 4, "DDDDDDDDDD")
    # rear arm swings with the walk (adx = -1 back, +1 forward)
    for y in (14, 15, 16, 17, 18):
        put(y, 2 + adx, "NN")
    put(18, 2 + adx, "GG"); put(20, 2 + adx, "GG"); put(21, 2 + adx, "KK"); put(22, 2 + adx, "KK")
    # front arm forward gripping the shaft
    put(16, 14, "NN"); put(17, 15, "NN"); put(18, 15, "GG"); put(19, 14, "KKKKKK"); put(20, 15, "KKKK")
    for y, x, st in LEGS[leg]:
        put(y, x, st)
    return g


SPRAY = [(0, 8), (1, 8), (0, 9), (1, 9), (20, 0), (21, 0), (20, 1), (8, 22), (9, 22), (8, 23), (9, 23)]


def party_strip():
    tri = trident_grid()
    frames = []
    for k, (leg, adx, bob) in enumerate(CYCLE):
        a = np.zeros((PH, PW, 4), np.uint8)
        body = body_grid(leg, adx)
        for y in range(PH):
            for x in range(PW):
                if tri[y][x] != ".":
                    a[y, x, :3] = rgb(PCOL[tri[y][x]]); a[y, x, 3] = 255
        for y in range(PH):
            for x in range(PW):
                ch = body[y][x]
                ty = y + bob
                if ch != "." and 0 <= ty < PH:
                    a[ty, x, :3] = rgb(PCOL[ch]); a[ty, x, 3] = 255
        # sea spray: sparse teal specks, drifting one pixel per frame
        for (sx, sy) in SPRAY:
            yy = (sy + k) % 30; xx = sx
            if 0 <= xx < PW and a[yy, xx, 3] == 0:
                a[yy, xx, :3] = rgb(PCOL["D"]); a[yy, xx, 3] = 255
        frames.append(enforce_party(a))
    return Image.fromarray(np.concatenate(frames, axis=1), "RGBA")


# ------------------------------------------------------------------ checks
def check_party(strip):
    a = np.array(strip)
    ok = a.shape == (32, 168, 4)
    msgs = []
    pal = {rgb(h) for h in USABLE.values()}; pal.discard((0, 0, 0))
    for f in range(7):
        fr = a[:, f * 24:(f + 1) * 24]
        cols = {tuple(int(v) for v in p[:3]) for p in fr.reshape(-1, 4) if p[3]}
        if len(cols) > 5: ok = False; msgs.append(f"f{f} colours={len(cols)}")
        if not cols <= pal: ok = False; msgs.append(f"f{f} off palette")
        for ty in range(0, 32, 8):
            for tx in range(0, 24, 8):
                t = fr[ty:ty + 8, tx:tx + 8]
                tc = {tuple(int(v) for v in p[:3]) for p in t.reshape(-1, 4) if p[3]}
                if len(tc) > 3: ok = False; msgs.append(f"f{f} tile({tx},{ty}) colours={len(tc)}")
    return ok, msgs


def render(strip, sc, path):
    big = strip.resize((strip.width * sc, strip.height * sc), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (0, 0, 0, 255)); bg.alpha_composite(big); bg.save(path)


def main():
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else ROOT / "art" / "_v6_out"
    out.mkdir(parents=True, exist_ok=True)
    big = E.make_strip(percy_big)
    big.save(out / "percy_big.png")
    ok1, m1 = E.check(big, "percy_big"); print("percy_big", "OK" if ok1 else "FAIL", m1[:6])
    party = party_strip()
    party.save(out / "percy_battle.png")
    ok2, m2 = check_party(party); print("percy_battle", "OK" if ok2 else "FAIL", m2[:6])
    render(big, 4, out / "percy_big_4x.png"); render(party, 6, out / "percy_battle_6x.png")
    sheet = Image.new("RGBA", (192 * 4, 80 * 4 + 32 * 4 + 8), (24, 24, 24, 255))
    for im, y, sc in ((big, 0, 4), (party, 80 * 4 + 8, 4)):
        s = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        sheet.paste(Image.new("RGBA", s.size, (0, 0, 0, 255)), (0, y)); sheet.alpha_composite(s, (0, y))
    sheet.save(out / "contact_sheet.png")
    if "--install" in sys.argv:
        if not (ok1 and ok2):
            print("not installing: checks failed"); return
        dests = [ROOT / "game" / "datafiles" / "art"]
        op = ROOT / "output" / "PrimordialParadox" / "art"
        if op.exists():
            dests.append(op)
        for name in ("percy_big", "percy_battle"):
            for d in dests:
                dest = d / f"{name}.png"; bak = d / f"{name}.png.bak-20261128-v6"
                if dest.exists() and not bak.exists():
                    shutil.copy2(dest, bak)
                shutil.copy2(out / f"{name}.png", dest); print("installed", dest)


if __name__ == "__main__":
    main()
