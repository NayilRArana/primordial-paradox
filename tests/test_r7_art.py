"""Round 7 art regression tests (lost black, boss hair colours).

Pins the three Round 7 fixes in tools/make_r3_art.py: the Morgan pirate
tricorn is outlined so it survives the dark battle backgrounds, Percy
boss hair and beard read ginger, and Zander boss hair is one solid pale
blond instead of speckled skin and gold.
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

RED = (0xA8, 0x00, 0x20)
BLACK = (0x00, 0x00, 0x00)
NAVY = (0x00, 0x40, 0x58)
LIGHT_BLUE = (0x68, 0x88, 0xFC)
GOLD = (0xF8, 0xB8, 0x00)
BROWN = (0x50, 0x30, 0x00)
OUTLINE = (0xBC, 0xBC, 0xBC)
GINGER = (0xE4, 0x5C, 0x10)
PALE_BLOND = (0xF8, 0xD8, 0x78)


def load(rel):
    im = Image.open(ROOT / rel).convert("RGBA")
    counts = Counter(p[:3] for p in list(im.getdata()) if p[3] > 128)
    return im, counts


def test_pirate_hat_is_black_with_light_outline_in_top_band():
    im, counts = load("game/sprites_src/enemies/morgan_pirate_big.png")
    frame0 = im.crop((0, 0, 64, 80))
    top = Counter(p[:3] for p in list(frame0.crop((0, 0, 64, 26)).getdata())
                  if p[3] > 128)
    assert top[BLACK] > 150, top.most_common(6)
    assert top[OUTLINE] > 20, "hat outline must survive in the top band"
    assert counts[RED] > 500, "red coat must survive"


def test_outline_black_garments_only_outlines_large_top_components():
    import make_r3_art
    src = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    px = src.load()
    # Large black block in the top third (a hat) and a small one at the
    # feet (boots). Only the hat may gain an outline.
    for y in range(4, 18):
        for x in range(20, 44):
            px[x, y] = BLACK + (255,)
    for y in range(70, 76):
        for x in range(20, 30):
            px[x, y] = BLACK + (255,)
    out, added = make_r3_art.outline_black_garments(src)
    assert added > 0
    counts = Counter(p[:3] for p in list(out.getdata()) if p[3] > 128)
    assert counts[OUTLINE] > 0
    # No outline pixel anywhere near the boots block at the feet.
    feet = out.crop((0, 60, 64, 80))
    assert OUTLINE not in Counter(p[:3] for p in list(feet.getdata()) if p[3] > 128)


def test_boss_stance_percy_ginger_and_zander_pale_blond():
    im, counts = load("game/sprites_src/boss/boss_stance_r3.png")
    assert counts[GINGER] > 150, counts.most_common(8)
    assert counts[PALE_BLOND] > 100, counts.most_common(8)
    assert counts[LIGHT_BLUE] > 200, counts.most_common(8)
    assert counts[NAVY] > 500, counts.most_common(8)
    right = im.crop((128, 0, 256, 112))
    rcounts = Counter(p[:3] for p in list(right.getdata()) if p[3] > 128)
    assert rcounts[GINGER] > 150, "ginger must be on Percy side"
    left = im.crop((0, 0, 128, 112))
    lcounts = Counter(p[:3] for p in list(left.getdata()) if p[3] > 128)
    assert lcounts[PALE_BLOND] > 100, "pale blond must be on Zander side"
    assert lcounts[GINGER] == 0, "ginger must not be on Zander side"


def test_no_other_battle_sheet_has_unoutlined_large_top_black():
    import make_r3_art
    base = ROOT / "game" / "sprites_src"
    offenders = []
    for png in sorted(base.rglob("*_big.png")):
        if ".bak" in png.name:
            continue
        im = Image.open(png).convert("RGBA")
        frame = im.crop((0, 0, 64, im.height)) if im.width >= 64 else im
        px = frame.load()
        for pts in make_r3_art._black_components(frame):
            if len(pts) >= 100 and min(y for _x, y in pts) < im.height // 3:
                outlined = any(
                    0 <= x + dx < frame.width and 0 <= y + dy < frame.height
                    and px[x + dx, y + dy][:3] == OUTLINE
                    for x, y in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                if not outlined:
                    offenders.append((png.name, len(pts)))
    assert offenders == [], offenders


def test_r7_sheets_pass_nes_check():
    import nes_check
    chosen, _why = nes_check.palette_path(str(ROOT))
    palette = nes_check.load_palette(chosen)
    for rel in ("game/sprites_src/enemies/morgan_pirate_big.png",
                "game/sprites_src/boss/boss_stance_r3.png"):
        im = Image.open(ROOT / rel).convert("RGBA")
        problems = nes_check.check(im, "sprite", palette)
        assert problems["ok"], (rel, problems)
