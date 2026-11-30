#!/usr/bin/env python3
"""polish_ow_faces_20261201.py: face read pass for the character overworld sheets (lane CHARACTER OVERWORLD SPRITES).

Inside each sheet's own three colours (ink, light, mid) a front facing frame gets a mouth (and, in variant 2, brows; in
variant 3, a nose) so the face is not an empty light block with two eye dots. Nothing outside the face block moves: frame
size, count, order, feet row and silhouette are unchanged. The eye row is found from the pixels (eyes at columns 6 and 9
with the face colour between them), so back and side frames are skipped by themselves. The extra pixel colour is the
sheet's third colour; a frame needing a fourth colour is left alone (propose a palette change instead).

    python tools/polish_ow_faces_20261201.py --variant 1            # apply to the sheets listed in TARGETS
    python tools/polish_ow_faces_20261201.py --variant 1 --dry-run
Idempotent: same variant twice gives the same pixels. Backs each sheet up once (.bak-20261201-charart2) first.
"""
from __future__ import annotations
import os, shutil, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, "game", "sprites_src", "chars")
BAK = ".bak-20261201-charart2"
TARGETS = {  # sheet -> frames to try (a frame without a detectable eye row is skipped)
    "zander_ow_v2": [0, 1], "sailor_ow_v2": [0, 1], # percy and konrad: Ember scored the original face higher, left as drawn
    
    "hadrian_ow_v2": [0, 1], "uriel_ow_v2": [0, 1], "zeus_ow_walk8": [0, 1, 2, 3, 14, 15],
    "ped_ow_v1": list(range(0, 7)), "police_ow_v1": [0, 1, 2, 5],
}


def eye_row(px, o):
    ink = None
    for y in range(1, 9):
        a, b, c, d = (px[o + x, y] for x in (6, 7, 8, 9))
        if a[3] and d[3] and a == d and b[3] and b == c and b != a:
            return y, a, b
    return None


def face(sheet: Image.Image, frame: int, variant: int) -> bool:
    px = sheet.load()
    o = frame * 16
    hit = eye_row(px, o)
    if not hit or variant == 0:
        return False
    y, ink, skin = hit
    cols = {px[o + x, yy] for x in range(16) for yy in range(16) if px[o + x, yy][3]}
    other = [c for c in cols if c != ink and c != skin]
    if len(cols) != 3 or len(other) != 1:
        return False  # a coloured frame: no fourth colour is added
    mid = other[0]
    def skin_at(x, yy):
        return 0 <= yy < 16 and px[o + x, yy] == skin
    done = False
    if skin_at(7, y + 2) and skin_at(8, y + 2):
        px[o + 7, y + 2] = mid
        px[o + 8, y + 2] = mid
        done = True
    elif skin_at(7, y + 1) and skin_at(8, y + 1):
        px[o + 7, y + 1] = mid
        px[o + 8, y + 1] = mid
        done = True
    if variant == 2 and skin_at(6, y - 1) and skin_at(9, y - 1):
        px[o + 6, y - 1] = mid
        px[o + 9, y - 1] = mid
    if variant == 3 and done and px[o + 8, y + 2] == mid and skin_at(8, y + 1):
        px[o + 8, y + 1] = mid  # nose: one mid pixel between the eyes and the mouth
    return done


def apply_sheet(sheet: Image.Image, frames, variant: int) -> int:
    return sum(1 for f in frames if face(sheet, f, variant))


def main(argv):
    dry = "--dry-run" in argv
    variant = int(argv[argv.index("--variant") + 1]) if "--variant" in argv else 1
    for name, frames in TARGETS.items():
        path = os.path.join(CH, name + ".png")
        if not os.path.exists(path):
            continue
        im = Image.open(path).convert("RGBA")
        n = apply_sheet(im, frames, variant)
        print(name, "variant", variant, "faces", n)
        if dry:
            continue
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
        im.save(path)


if __name__ == "__main__":
    main(sys.argv[1:])
