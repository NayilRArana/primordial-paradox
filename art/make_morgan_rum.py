"""Morgan with a spiced rum bottle in the left hand. Writes only morgan_big.png.
Usage: python make_morgan_rum.py [--install]"""
import shutil, sys
from pathlib import Path
import make_enemies_v5 as v5
from make_enemies_v5 import *

def morgan_rum():
    cv = v5.morgan_big()
    # bottle: squat dark glass, gold label, skin cork, white highlight; held at the left fist
    bx0, bx1, y0, y1 = 3, 8, 43, 57
    cv.flat(rect(bx0, y0 + 3, bx1, y1), "bark")          # body 6 wide incl outline
    cv.flat(rect(bx0 + 2, y0 + 1, bx0 + 3, y0 + 2), "bark")  # neck
    cv.flat(rect(bx0 + 2, y0, bx0 + 3, y0 + 1), "gold")  # cap
    cv.flat(rect(bx0 + 1, y0 + 6, bx1 - 1, y0 + 9), "gold")  # label
    cv.dot(bx0 + 2, y0 + 7, "bark"); cv.dot(bx0 + 3, y0 + 7, "bark")  # label stripe
    cv.dots([(bx0 + 1, y0 + 4), (bx0 + 1, y0 + 5)], "skin")  # highlight
    # fingers wrapped around the lower body
    cv.flat(rect(bx0 + 1, 53, bx1 + 1, 55), "skin")
    cv.dots([(bx0 + 3, 54)], "bark")
    return cv

def main():
    strip = v5.make_strip(morgan_rum)
    ok, msgs = v5.check(strip, "morgan_big"); print("OK" if ok else "FAIL", msgs)
    out = ROOT / "art" / "_rum_out"; out.mkdir(exist_ok=True)
    strip.save(out / "morgan_big.png")
    big = strip.resize((192 * 6, 80 * 6), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (60, 60, 60, 255)); bg.alpha_composite(big); bg.save(out / "morgan_6x.png")
    if "--install" in sys.argv and ok:
        for d in (ROOT / "game" / "datafiles" / "art", ROOT / "output" / "PrimordialParadox" / "art"):
            if not d.exists(): continue
            dest = d / "morgan_big.png"; bak = d / "morgan_big.png.bak-20261128-rum"
            if dest.exists() and not bak.exists(): shutil.copy2(dest, bak)
            shutil.copy2(out / "morgan_big.png", dest); print("installed", dest)

if __name__ == "__main__":
    main()
