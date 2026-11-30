"""Percy boss v8 (64x80), hand constructed from knowledge/study/mother1_dq_anatomy_rules.md section D.
Roles: o outline/shadow/hair/beard/boots #881400, d navy-teal jacket #004058, m skin #f0d0b0, l shirt/highlights #f8f8f8, a gold #f8b800."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_enemies_v5 as E
from make_enemies_v5 import Canvas, poly, ell, rect, line
def percy_big():
    cv = Canvas(dict(o="#881400", d="#004058", m="#f0d0b0", l="#f8f8f8", a="#f8b800"))
    yy, xx = np.mgrid[0:E.H, 0:E.W]
    R = ("o", "d", "d")
    # trident behind everything, held on the viewer's left
    cv.flat(rect(8, 9, 9, 79), "a")
    cv.flat(rect(2, 2, 3, 12), "a"); cv.flat(rect(14, 2, 15, 12), "a"); cv.flat(rect(8, 0, 9, 11), "a")
    cv.flat(rect(2, 11, 15, 13), "a"); cv.flat(rect(5, 13, 12, 14), "a")
    cv.dots([(1, 3), (4, 3), (16, 3), (13, 3), (7, 1), (10, 1)], "a", only_on=False)
    cv.dots([(8, y) for y in (18, 26, 34, 42, 62, 70)] + [(2, 4), (2, 6), (14, 4)], "l")
    # legs: thigh 14, knee 11, shin 10, boot 14 wide (feet on row 79)
    for x0, flip in ((19, 1), (36, -1)):
        leg = poly([(x0, 60), (x0 + 13, 60), (x0 + 13, 66), (x0 + 12, 69), (x0 + 11, 76), (x0 + 12, 79), (x0 - 1, 79), (x0 + 1, 76), (x0 + 1, 69), (x0, 66)])
        cv.paint(leg, R, band=2)
    cv.px[60:80, 33:36] = -1
    cv.flat(poly([(17, 74), (32, 74), (33, 79), (16, 79)]), "o"); cv.flat(poly([(36, 74), (50, 74), (52, 79), (36, 79)]), "o")
    cv.dots([(19, 75), (20, 75), (21, 75), (38, 75), (39, 75), (40, 75)], "m")  # toe highlight
    cv.dots([(25, 68), (26, 68), (43, 68), (44, 68)], "l")                        # knee highlights
    # torso: shoulders 44, chest 36, waist 28, hip 32
    torso = poly([(13, 33), (55, 33), (52, 42), (48, 54), (51, 63), (17, 63), (20, 54), (16, 42)])
    cv.paint(torso, R, band=3)
    # arms (shoulder to elbow 12 wide, forearm 10)
    larm = poly([(9, 34), (21, 34), (19, 50), (8, 50)])
    rarm = poly([(47, 34), (59, 34), (61, 52), (50, 52)])
    lfore = poly([(8, 49), (18, 49), (17, 60), (8, 60)])
    rfore = poly([(50, 51), (61, 51), (60, 66), (51, 66)])
    gap = E.dilate(torso) & ~torso
    for arm in (larm, rarm):
        cv.paint(arm, R, band=2)
    cv.paint(lfore, R, band=2); cv.paint(rfore, R, band=2)
    cv.px[gap & (larm | rarm | lfore | rfore) & (yy >= 40)] = -1
    # cuffs (two gold rank bands) and fists
    cv.flat(rect(8, 55, 17, 55), "a"); cv.flat(rect(8, 58, 17, 58), "a")
    cv.flat(rect(51, 60, 60, 60), "a"); cv.flat(rect(51, 63, 60, 63), "a")
    cv.paint(ell(6, 60, 14, 67), (("m",) * 3), shade=False, sep="o")
    cv.flat(rect(8, 61, 9, 66), "a"); cv.dots([(10, 61), (10, 62)], "l")
    cv.paint(ell(53, 66, 60, 73), (("m",) * 3), shade=False, sep="o")
    cv.dots([(55, 70), (56, 70), (57, 70)], "o")
    # shirt V, tie, lapels, buttons, epaulettes
    V = poly([(28, 33), (40, 33), (34, 48)])
    cv.flat(V, "l")
    cv.flat(poly([(33, 34), (35, 34), (35, 45), (34, 47), (33, 45)]), "o")
    cv.flat(line((27, 33), (33, 49), 1), "o", clip=torso); cv.flat(line((41, 33), (35, 49), 1), "o", clip=torso)
    for y in (50, 55, 60):
        cv.flat(rect(27, y, 28, y + 1), "a"); cv.flat(rect(40, y, 41, y + 1), "a")
    cv.flat(rect(17, 62, 51, 62), "a", clip=torso & ~(larm | rarm | lfore | rfore))
    cv.paint(rect(11, 32, 19, 35), (("a",) * 3), shade=False, sep="o"); cv.paint(rect(49, 32, 57, 35), (("a",) * 3), shade=False, sep="o")
    cv.dots([(12, 33), (14, 33), (16, 33)], "l")
    cv.dots([(15, 38), (15, 39), (16, 40), (16, 41)], "l")  # rim light upper left
    # neck, face (3/4 turned right), cap, beard
    cv.flat(rect(28, 28, 40, 34), "m"); cv.flat(rect(28, 32, 40, 34), "m")
    cv.paint(ell(25, 13, 43, 29), (("m",) * 3), shade=False)
    beard = poly([(25, 22), (43, 22), (42, 28), (38, 33), (30, 33), (26, 28)])
    cv.flat(beard, "o"); cv.flat(rect(30, 22, 38, 24), "m")
    cv.flat(rect(30, 25, 38, 26), "o"); cv.flat(rect(33, 28, 37, 28), "m")
    cv.dots([(30, 20), (38, 20)], "o"); cv.dots([(31, 20), (37, 20)], "d")                  # eyes
    cv.dots([(28, 19), (29, 19), (32, 19)], "o"); cv.dots([(36, 18), (37, 18), (38, 18), (39, 18)], "o")  # brows
    cv.dots([(35, 21), (35, 22), (36, 22)], "m"); cv.dots([(28, 21), (29, 21), (28, 22)], "l")
    cap = ell(23, 5, 45, 18) & ~rect(0, 15, 64, 20)
    cv.paint(cap, R, band=2)
    cv.flat(rect(23, 14, 46, 15), "o"); cv.flat(rect(27, 16, 45, 16), "o")        # brim and visor
    cv.flat(rect(32, 8, 36, 11), "a"); cv.dots([(33, 9), (34, 9), (34, 10)], "d")
    cv.dots([(27, 8), (28, 8), (26, 10)], "l")
    # sparse sea spray outside the figure
    for p in [(4, 24), (3, 40), (4, 56), (60, 18), (62, 36), (63, 56), (24, 3), (46, 4), (56, 8), (22, 77)]:
        cv.dot(p[0], p[1], "l", only_on=False)
    return cv
if __name__ == "__main__":
    s = E.make_strip(percy_big); s.save("art/_v8/big_hand.png")
    print(E.check(s, "percy_big"))
    big = s.resize((s.width * 4, s.height * 4), Image.NEAREST); bg = Image.new("RGBA", big.size, (0, 0, 0, 255)); bg.alpha_composite(big); bg.save("art/_v8/big_hand_4x.png")
