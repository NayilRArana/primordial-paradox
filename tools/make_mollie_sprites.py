#!/usr/bin/env python3
"""Mollie Dunn's own sprites (Phase H 2026-12-13, Nayil: she reused another enemy's art).

Hand placed pixel art on the project's NES palette colours, no model call, deterministic, like tools/make_trident_thrust.py:
  overworld : one new 16x16 frame, index 30, appended to game/sprites_src/chars/ped_ow_v1.png (frames 30 to 31 wide, the
              sheet's other frames are untouched);
  battle    : game/sprites_src/enemies/mollie_dunn_big.png, 64x80, three frames (idle, idle, hit) like every _big pedestrian sheet.
Look (the Solent student, the one who will not sigh): a soaked dark green bomber jacket, big grey headphones over a brown bob,
a blue Solent lanyard, a white clipboard in one hand and a big blue umbrella in the other.
Usage: python tools/make_mollie_sprites.py [--sheet PNG]   writes both files and, with --sheet, the before and after sheet.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OW = ROOT / "game" / "sprites_src" / "chars" / "ped_ow_v1.png"
OWJ = ROOT / "game" / "sprites_src" / "chars" / "ped_ow_v1.json"
BIG = ROOT / "game" / "sprites_src" / "enemies" / "mollie_dunn_big.png"
BIGJ = ROOT / "game" / "sprites_src" / "enemies" / "mollie_dunn_big.json"
OLD_BIG = ROOT / "game" / "sprites_src" / "enemies" / "ped_solent_student_big.png"
LOOK = 30
COL = {"K": (0, 0, 0), "S": (252, 224, 168), "H": (80, 48, 0), "G": (188, 188, 188), "J": (0, 88, 0),
       "D": (0, 40, 0), "L": (0, 88, 248), "W": (252, 252, 252), "T": (252, 160, 68), "B": (0, 120, 248),
       "N": (0, 0, 168), "P": (0, 60, 100), "R": (124, 8, 0), "E": (68, 68, 68)}

OW_ROWS = [
    "................",
    "....KKKKKKKK....",
    "...KHHHHHHHHK...",
    "..KGKHHHHHHKGK..",
    "..KGKHSSSSHKGK..",
    "..KGKSKSSKSKGK..",
    "...KKSSSSSSKK...",
    ".....KLSSLK.....",
    "..KKKJLLLJKKKBK.",
    ".KWWKJJLJJJKJKBK",
    ".KWWKJDLDJJKJKNK",
    ".KTTKJJLJJJKJ.K.",
    "..KK.KJJJJJK.KK.",
    "....KPPPPPPK....",
    "....KPPKKPPK....",
    "....KEEK.KEEK...",
]


def paint(rows, cols=None):
    h = len(rows)
    w = len(rows[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        assert len(r) == w, (y, len(r), w)
        for x, c in enumerate(r):
            if c != ".":
                im.putpixel((x, y), COL[c] + (255,))
    return im


def overworld():
    return paint(OW_ROWS)


def scale(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def battle_frame(hit=False, bob=0):
    """64x80: the 16x16 art drawn at 4 times scale gives 64x64; the extra 16 rows hold the umbrella's tip and a puddle so the figure
    stands on the floor line like the other _big sheets (feet at the bottom)."""
    base = scale(overworld(), 4)
    f = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    f.paste(base, (0, 14 + bob), base)
    # the umbrella opens above her: a wide blue canopy with ribs, because "umbrella up" is her whole stance
    for x in range(8, 56):
        for y in range(2 + bob, 14 + bob):
            cx = (x - 32) / 24.0
            top = 2 + bob + int(10 * cx * cx)
            if y >= top and y <= 11 + bob:
                f.putpixel((x, y), COL["B"] + (255,))
    for x in range(8, 56):
        top = 2 + bob + int(10 * ((x - 32) / 24.0) ** 2)
        f.putpixel((x, top), COL["K"] + (255,))
        f.putpixel((x, 12 + bob), COL["K"] + (255,))
    for x in (14, 24, 32, 40, 50):
        for y in range(4 + bob, 12 + bob):
            f.putpixel((x, y), COL["N"] + (255,))
    for y in range(12 + bob, 40 + bob):      # the stick, to the hand at the right
        for x in (53, 54):
            f.putpixel((x, y), COL["E"] + (255,))
    # puddle at her feet
    for x in range(14, 50):
        for y in (77, 78):
            f.putpixel((x, y), COL["N"] + (255,))
    # the _big sheets wear a one pixel grey ring (tests/test_r7_art.py: a large black area must be outlined)
    px = f.load()
    ring = []
    for x in range(64):
        for y in range(80):
            if px[x, y][3] == 0 and any(0 <= x + dx < 64 and 0 <= y + dy < 80 and px[x + dx, y + dy][3] for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                ring.append((x, y))
    for xy in ring:
        px[xy] = (188, 188, 188, 255)
    if hit:
        # the hit frame: the whole figure in one flat white flash with the outline kept, like the other sheets
        px = f.load()
        for x in range(64):
            for y in range(80):
                r, g, b, a = px[x, y]
                if a and (r, g, b) != (0, 0, 0):
                    px[x, y] = (252, 252, 252, 255)
    return f


def battle():
    strip = Image.new("RGBA", (192, 80), (0, 0, 0, 0))
    for i, f in enumerate((battle_frame(False, 0), battle_frame(False, 1), battle_frame(True, 0))):
        strip.paste(f, (i * 64, 0), f)
    return strip


def build_ow():
    sheet = Image.open(OW).convert("RGBA")
    base = sheet.crop((0, 0, 30 * 16, 16))
    out = Image.new("RGBA", (31 * 16, 16), (0, 0, 0, 0))
    out.paste(base, (0, 0), base)
    out.paste(overworld(), (LOOK * 16, 0), overworld())
    return out


def main():
    ow = build_ow()
    ow.save(OW)
    meta = json.loads(OWJ.read_text(encoding="utf-8"))
    meta["frames"] = 31
    OWJ.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    BIG.parent.mkdir(parents=True, exist_ok=True)
    battle().save(BIG)
    BIGJ.write_text(json.dumps({"name": "mollie_dunn_big", "frame_w": 64, "frame_h": 80, "frames": 3, "fps": 2.0,
                                "note": "Phase H 2026-12-13. Her own sheet. Built by tools/make_mollie_sprites.py."}, indent=2) + "\n", encoding="utf-8")
    if "--sheet" in sys.argv:
        p = Path(sys.argv[sys.argv.index("--sheet") + 1])
        old_ow = Image.open(ROOT / "game/sprites_src/chars/ped_ow_v1.png").convert("RGBA").crop((9 * 16, 0, 10 * 16, 16))
        old_big = Image.open(OLD_BIG).convert("RGBA")
        z = 6
        W = 3 * 64 * 2 + 40
        sheet = Image.new("RGBA", (1000, 560), (60, 60, 70, 255))
        for k, im in enumerate((old_ow, overworld())):
            b = scale(im, 12)
            sheet.paste(b, (10 + k * 220, 10), b)
        for k, im in enumerate((old_big, battle())):
            b = scale(im, 2)
            sheet.paste(b, (10, 220 + k * 170 if False else 220 + k * 170), b)
        p.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(p)
    print("wrote", OW, BIG)


if __name__ == "__main__":
    main()
