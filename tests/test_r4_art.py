"""Round 4 art conversion regression tests (r4-convert).

The R3 conversion used one shared palette with no red, so the pirate red
coat became brown, and LANCZOS resampling melted faces. These tests pin the
R4 conversion: per-character palettes, nearest neighbour grid handling, and
the clipboard removal.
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
SKIN = (0xF0, 0xD0, 0xB0)
WHITE = (0xFC, 0xFC, 0xFC)


def colours(path):
    im = Image.open(ROOT / path).convert("RGBA")
    return Counter(p[:3] for p in im.getdata() if p[3] > 128), im


def test_pirate_wired_sheet_has_red_coat_and_black_hat():
    counts, im = colours("game/sprites_src/enemies/morgan_pirate_big.png")
    assert counts[RED] > 500, counts.most_common(5)
    assert counts[BLACK] > 200, counts.most_common(5)
    assert counts[GOLD] > 100, counts.most_common(5)
    assert (im.width, im.height) == (192, 80)


def test_navy_wired_sheet_has_navy_uniform_and_no_clipboard_colours():
    counts, im = colours("game/sprites_src/enemies/morgan_navy_big.png")
    assert counts[NAVY] > 500, counts.most_common(5)
    assert counts[WHITE] > 100, "white cap top must survive"
    assert counts[SKIN] > 100, "face skin must survive"
    assert (im.width, im.height) == (192, 80)


def test_boss_stance_has_zander_light_blue_and_percy_navy():
    counts, im = colours("game/sprites_src/boss/boss_stance_r3.png")
    assert counts[LIGHT_BLUE] > 200, counts.most_common(6)
    assert counts[NAVY] > 500, counts.most_common(6)
    assert counts[GOLD] > 50, "blond hair and gold trim must survive"
    assert counts[BROWN] > 50, "ginger beard must survive"
    assert (im.width, im.height) == (256, 112)


def test_all_three_wired_sheets_pass_nes_check():
    import nes_check
    chosen, _why = nes_check.palette_path(str(ROOT))
    palette = nes_check.load_palette(chosen)
    for rel in ("game/sprites_src/enemies/morgan_pirate_big.png",
                "game/sprites_src/enemies/morgan_navy_big.png",
                "game/sprites_src/boss/boss_stance_r3.png"):
        im = Image.open(ROOT / rel).convert("RGBA")
        problems = nes_check.check(im, "sprite", palette)
        assert problems["ok"], (rel, problems)


def test_pixel_grid_step_stays_block_constant():
    import make_r3_art
    # 16x16 source made of 4x4 blocks, one colour per block.
    src = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = src.load()
    palette = [RED, NAVY, GOLD, WHITE]
    for by in range(4):
        for bx in range(4):
            for y in range(by * 4, by * 4 + 4):
                for x in range(bx * 4, bx * 4 + 4):
                    px[x, y] = palette[(bx + by * 4) % 4] + (255,)
    grid = make_r3_art.detect_pixel_grid(src)
    assert grid == 4, grid
    frame = make_r3_art.fit_frame_nearest(src, (8, 8), src.getchannel("A"))
    seen = {p[:3] for p in frame.getdata() if p[3] > 128}
    assert seen <= set(palette), seen


def test_split_two_figures_finds_the_gap_in_the_stance_source():
    import make_r3_art
    # Synthetic stance: two opaque blocks with a transparent gap in the
    # middle. This test used to read the 1.1 MB r14_boss_stance.png source,
    # which the Pine zip drops over the 1 MB slim cap, so it failed on Pine.
    src = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    px = src.load()
    for y in range(32):
        for x in range(0, 24):
            px[x, y] = RED + (255,)
        for x in range(40, 64):
            px[x, y] = NAVY + (255,)
    split = make_r3_art.split_two_figures(make_r3_art._transparent_bg(src))
    assert split is not None, "no clean middle gap found"
    left, right = split
    assert left.width > 0 and right.width > 0
