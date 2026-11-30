#!/usr/bin/env python3
"""polish_ow_stride_20261201.py: give the side view walk frames of the hero overworld sheets a real stride.

Lane CHARACTER OVERWORLD SPRITES (2026-12-01). The step frame (odd frame) of every side facing pair was the stand frame
with one or two pixels moved, so a sideways walk barely read at 256x240. This rewrites rows 13 to 15 of that one frame so
the legs part (a V stride, one pixel per row), using only the sheet's own three colours. Frame size, frame count, order,
the top 13 rows, the feet row (15) and every pixel outside the leg cluster stay as they were, so physics, collision and
the animation code are untouched. Idempotent: it clears and redraws the same cells. Backs each sheet up first.

    python tools/polish_ow_stride_20261201.py            # apply
    python tools/polish_ow_stride_20261201.py --dry-run
"""
from __future__ import annotations
import os, shutil, sys
from collections import Counter
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, "game", "sprites_src", "chars")
BAK = ".bak-20261201-charart"
# sheet -> (stand frame, step frame) pairs that face sideways
PAIRS = {
    "zander_ow_v2": [(4, 5), (6, 7)], "sailor_ow_v2": [(4, 5), (6, 7)], "percy_ow_v2": [(4, 5), (6, 7)],
    "konrad_ow_v2": [(4, 5), (6, 7)], "hadrian_ow_v2": [(4, 5), (6, 7)], "uriel_ow_v2": [(4, 5), (6, 7)],
    "zeus_ow_walk8": [(4, 5), (12, 13)],
}
CLEAR = (0, 0, 0, 0)


def stride(im: Image.Image, a: int, b: int) -> int:
    px = im.load()
    oa, ob = a * 16, b * 16
    xs = [x for x in range(16) if px[oa + x, 15][3]]
    runs, run = [], [xs[0]]  # the longest contiguous run of the bottom line is the leg and boot extent (a prop may float aside)
    for x in xs[1:]:
        if x != run[-1] + 1:
            runs.append(run)
            run = []
        run.append(x)
    runs.append(run)
    run = max(runs, key=len)
    x0, x1 = run[0], run[-1]
    outline = px[oa + x0, 15]

    def fill(row):
        c = Counter(px[oa + x, row] for x in range(x0, x1 + 1) if px[oa + x, row][3] and px[oa + x, row] != outline)
        return c.most_common(1)[0][0] if c else None

    fills = {13: fill(13), 14: fill(14), 15: fill(15)}
    if fills[13] is None or fills[14] is None or x1 - x0 + 1 < 8:
        return 0

    def free(x, row):
        return 0 <= x < 16 and not px[ob + x, row][3]

    wide = (x1 - x0 + 1) <= 9 and all(free(x, r) for r in (14, 15) for x in (x0 - 1, x0 - 2, x1 + 1, x1 + 2))
    for row in (13, 14, 15):
        lo, hi = (x0 - 1, x1 + 1) if (wide and row >= 14) else (x0, x1)
        for x in range(lo, hi + 1):
            px[ob + x, row] = CLEAR
    for row in (13, 14, 15):
        d = 1 if (wide and row >= 14) else 0
        f = fills[row]
        cells = [outline, f, f, outline] if f is not None else [outline] * 4
        for left in (x0 - d, x1 + d - 3):
            for i, c in enumerate(cells):
                px[ob + left + i, row] = c
    return 1


def main(argv):
    dry = "--dry-run" in argv
    for name, pairs in PAIRS.items():
        path = os.path.join(CH, name + ".png")
        im = Image.open(path).convert("RGBA")
        n = sum(stride(im, a, b) for a, b in pairs)
        if dry:
            print(name, "would patch", n, "frames")
            continue
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        im.save(path)
        print(name, "patched", n, "frames")


if __name__ == "__main__":
    main(sys.argv[1:])
