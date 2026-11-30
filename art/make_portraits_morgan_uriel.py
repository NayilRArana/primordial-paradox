"""Hand-drawn NES style 48x48 busts for Morgan and Uriel. Palette: data/nes_palette.json."""
import json, os
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
N = 48


class C:
    def __init__(s):
        s.g = [["."] * N for _ in range(N)]

    def px(s, x, y, c):
        if 0 <= x < N and 0 <= y < N:
            s.g[y][x] = c

    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                s.px(x, y, c)

    def ell(s, cx, cy, rx, ry, c):
        for y in range(N):
            for x in range(N):
                if ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2 <= 1:
                    s.px(x, y, c)

    def poly(s, pts, c):
        # scanline fill of a convex-or-simple polygon
        for y in range(N):
            xs = []
            for i in range(len(pts)):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(round(xs[i]), round(xs[i + 1]) + 1):
                    s.px(x, y, c)

    def outline(s, oc="O"):
        # add outline pixels around every opaque region (4-neighbour)
        add = []
        for y in range(N):
            for x in range(N):
                if s.g[y][x] == ".":
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < N and 0 <= yy < N and s.g[yy][xx] not in (".", oc):
                            add.append((x, y))
                            break
        for x, y in add:
            s.g[y][x] = oc

    def mirror_check(s):
        pass


def morgan():
    c = C()
    # coat shoulders (R) with white collar
    c.poly([(2, 47), (6, 38), (16, 34), (32, 34), (42, 38), (46, 47)], "R")
    c.rect(2, 44, 45, 47, "R")
    c.poly([(16, 34), (24, 47), (32, 34), (28, 34), (24, 40), (20, 34)], "W")  # V shirt
    c.poly([(13, 35), (22, 46), (19, 47), (8, 40)], "O")  # lapel edge
    c.poly([(35, 35), (26, 46), (29, 47), (40, 40)], "O")
    c.rect(4, 44, 6, 47, "D"); c.rect(41, 44, 43, 47, "D")  # gold epaulettes
    # neck and head
    c.rect(20, 30, 28, 36, "S")
    c.ell(24, 23, 9, 11, "S")
    # shade right side of face
    for y in range(14, 34):
        for x in range(30, 34):
            if c.g[y][x] == "S" and x >= 30 + (0 if 18 < y < 30 else 1):
                c.px(x, y, "D")
    # beard: dark, full, jaw to chin
    c.ell(24, 31, 9, 8, "O")
    c.rect(16, 24, 32, 28, "S"); c.ell(24, 22, 8, 7, "S")
    c.rect(14, 24, 17, 30, "O"); c.rect(31, 24, 34, 30, "O")  # sideburns
    c.rect(19, 29, 29, 30, "S"); c.rect(20, 29, 28, 29, "O")  # moustache band
    c.rect(22, 31, 26, 31, "D")  # mouth glint
    # nose
    c.rect(23, 24, 25, 27, "S"); c.px(25, 27, "D"); c.px(24, 28, "D")
    c.px(22, 27, "D")
    # eyes with brows
    c.rect(17, 20, 21, 20, "O"); c.rect(27, 20, 31, 20, "O")
    c.rect(18, 22, 21, 22, "W"); c.rect(27, 22, 30, 22, "W")
    c.px(20, 22, "O"); c.px(21, 22, "O"); c.px(28, 22, "O"); c.px(29, 22, "O")
    c.rect(18, 23, 21, 23, "D"); c.rect(27, 23, 30, 23, "D")
    # scar
    c.px(31, 21, "D"); c.px(31, 22, "O"); c.px(32, 23, "D")
    # tricorn hat: dark with gold trim and white skull badge
    c.poly([(2, 17), (8, 10), (16, 5), (32, 5), (40, 10), (46, 17), (36, 15), (12, 15)], "O")
    c.rect(11, 12, 37, 17, "O")
    c.rect(11, 16, 37, 17, "D")  # trim band
    c.rect(12, 12, 14, 14, "R"); c.rect(34, 12, 36, 14, "R")  # feather glints
    c.ell(24, 10, 2, 2, "W"); c.px(23, 10, "O"); c.px(25, 10, "O"); c.px(24, 12, "O")
    c.outline("O")
    return c


def uriel():
    c = C()
    # shoulders: grey cardigan (G) with lighter knit (B) and collar
    c.poly([(3, 47), (7, 39), (16, 35), (32, 35), (41, 39), (45, 47)], "G")
    c.rect(3, 44, 44, 47, "G")
    for x in range(8, 41, 4):
        for y in range(40, 48, 2):
            c.px(x, y, "B")
    c.poly([(17, 35), (24, 46), (31, 35), (28, 35), (24, 41), (20, 35)], "S")  # open collar
    c.poly([(15, 35), (23, 47), (20, 47), (10, 40)], "O")  # cardigan edge shadow
    c.poly([(33, 35), (25, 47), (28, 47), (38, 40)], "O")
    # neck
    c.rect(20, 30, 28, 36, "S"); c.rect(20, 35, 28, 36, "D")
    # head, slightly narrow and long, elderly
    c.ell(24, 22, 8, 11, "S")
    for y in range(14, 33):
        for x in range(29, 33):
            if c.g[y][x] == "S":
                c.px(x, y, "D")
    # grey hair: thin sides, bald crown with wisps
    c.ell(24, 11, 8, 4, "B")
    c.rect(15, 12, 17, 22, "B"); c.rect(31, 12, 33, 22, "B")
    c.rect(18, 13, 30, 14, "S")  # high forehead
    c.rect(18, 11, 30, 12, "B")
    c.px(20, 13, "B"); c.px(24, 13, "B"); c.px(28, 13, "B")
    c.rect(14, 18, 16, 21, "G"); c.rect(32, 18, 34, 21, "G")
    c.rect(16, 24, 17, 25, "S"); c.rect(31, 24, 32, 25, "S")  # ears
    # worried brows (slanting up toward the middle)
    c.rect(17, 18, 19, 18, "G"); c.px(20, 17, "G"); c.px(21, 16, "G")
    c.rect(29, 18, 31, 18, "G"); c.px(28, 17, "G"); c.px(27, 16, "G")
    # glasses frame
    c.rect(17, 20, 22, 20, "O"); c.rect(17, 24, 22, 24, "O")
    c.rect(17, 21, 17, 23, "O"); c.rect(22, 21, 22, 23, "O")
    c.rect(26, 20, 31, 20, "O"); c.rect(26, 24, 31, 24, "O")
    c.rect(26, 21, 26, 23, "O"); c.rect(31, 21, 31, 23, "O")
    c.rect(23, 21, 25, 21, "O")
    c.px(19, 22, "O"); c.px(20, 22, "O"); c.px(28, 22, "O"); c.px(29, 22, "O")
    c.px(18, 21, "B"); c.px(27, 21, "B")
    # nose and mouth, wrinkles, flushed
    c.rect(23, 25, 24, 28, "D"); c.px(25, 28, "D"); c.px(22, 28, "O"); c.px(26, 28, "O")
    c.rect(21, 31, 27, 31, "O"); c.px(20, 30, "O"); c.px(28, 30, "O")  # worried mouth
    c.px(19, 27, "D"); c.px(29, 27, "D"); c.px(19, 28, "D"); c.px(29, 28, "D")
    c.px(18, 16, "D"); c.px(30, 16, "D")  # forehead lines
    c.outline("O")
    return c


COL = {"O": "#503000", "S": "#f0d0b0", "D": "#ac7c00", "R": "#a80020",
       "W": "#fcfcfc", "B": "#bcbcbc", "G": "#7c7c7c"}


def save(c, name):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for y in range(N):
        for x in range(N):
            k = c.g[y][x]
            if k != ".":
                h = COL[k].lstrip("#")
                im.putpixel((x, y), tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,))
    for d in ("game/sprites_src/chars", "game/datafiles/art"):
        im.save(os.path.join(ROOT, d, "spr_pp_portrait_%s.png" % name))
    return im


if __name__ == "__main__":
    save(morgan(), "morgan")
    save(uriel(), "uriel")
