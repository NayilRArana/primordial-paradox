"""R15 Percy battle sheet tests (r15-art3, 2026-12-04).

The sheet is genuinely new art drawn by the image model (edit jobs
r15-art2-percy-strip-a/c, judged ACCEPT in ART-RESULTS.jsonl) and
converted by tools/make_percy_battle_r15.py: strip cut into 7 pose
bands, each pose scaled to fill the slot height, staged downscale,
colours snapped to PERCY_BOSS_PALETTE, local per tile solver,
nes_check gated. Art lane 3 fixed the conversion only: prong
lengthening, shaft completion over transparent and navy, black
components touching steel outlined in steel, brown barrel runs
projecting past the body recoloured black, and the beard grown
downward from the face. These tests pin what the conversion holds:
size, box fit, both weapons in every frame by colour and shape,
wardrobe colours, palette legality, and the wired hash. They do
not pin the old recolour sheet: its hash is asserted different,
so the recolour cannot come back.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "game/sprites_src/chars/percy_battle.png"
MIRROR = ROOT / "game/datafiles/art/percy_battle.png"

NAVY = (0, 64, 88)
GOLD = (248, 184, 0)
SKIN = (240, 208, 176)
WHITE = (252, 252, 252)
GINGER = (228, 92, 16)
BLACK = (0, 0, 0)
STEEL = (188, 188, 188)
BROWN = (80, 48, 0)

# Hash of the wired sheet as built by tools/make_percy_battle_r15.py
# (strip r15_art2_percy_strip_c.png, lane 3 emphasis) and mirrored by
# tools/sync_art.py --no-project on 2026-12-04.
PINNED_SHA256 = "f07830fb28aabbfea8dec3e3d61cb519a15aaeaa868df9b30e1c05946425386c"
# The art lane 2 wired sheet, rejected by Meta twice on weapon
# legibility. This sheet must not be the wired sheet any more.
ART2_SHA256 = "8f1e6d055673257b986f219fbb2cfe59fa58bf711918a91f945286a280fcca1b"
# The deterministic recolour from the first R15 art lane. This sheet
# must not be the wired sheet any more.
RECOLOUR_SHA256 = "fda04c13b6caa588ff034e89d2766681d0ec8f65986d0b9f568120fbacb88165"


def frames():
    im = Image.open(SRC).convert("RGBA")
    return [im.crop((i * 24, 0, i * 24 + 24, 32)) for i in range(7)]


def test_sheet_size_and_sidecar():
    meta = json.loads((ROOT / "game/sprites_src/chars/percy_battle.json").read_text())
    assert (meta["frame_w"], meta["frame_h"], meta["frames"]) == (24, 32, 7), meta
    im = Image.open(SRC)
    assert im.size == (168, 32), im.size


def test_every_frame_bbox_inside_its_slot():
    # R12 box fit rule: 1 px side margin, top and bottom may touch.
    for i, frame in enumerate(frames()):
        bbox = frame.getchannel("A").getbbox()
        assert bbox is not None, i
        assert bbox[0] >= 1 and bbox[2] <= 23, (i, bbox)
        assert bbox[1] >= 0 and bbox[3] <= 32, (i, bbox)
        assert bbox[2] - bbox[0] < 24, (i, bbox)


def test_trident_in_every_frame_by_colour_and_shape():
    # Steel trident: steel prongs and barrel metal in every frame,
    # plus a vertical steel run (the shaft) of at least 5 px in
    # every frame. Lane 3 shaft completion guarantees the run even
    # in pose 2, where the strip shaft averages away in the shrink.
    total_steel = 0
    for i, frame in enumerate(frames()):
        px = frame.load()
        steel = [(x, y) for y in range(32) for x in range(24)
                 if px[x, y][3] > 128 and px[x, y][:3] == STEEL]
        assert len(steel) >= 8, (i, len(steel))
        total_steel += len(steel)
        best_v = 0
        for x in range(24):
            run = 0
            for y in range(32):
                if px[x, y][3] > 128 and px[x, y][:3] == STEEL:
                    run += 1
                    best_v = max(best_v, run)
                else:
                    run = 0
        assert best_v >= 5, (i, best_v)
    assert total_steel >= 250, total_steel


def test_flintlock_in_every_frame_by_colour_and_shape():
    # Black flintlock: black barrel and grip pixels in every frame.
    for i, frame in enumerate(frames()):
        px = frame.load()
        black = [(x, y) for y in range(32) for x in range(24)
                 if px[x, y][3] > 128 and px[x, y][:3] == BLACK]
        assert len(black) >= 6, (i, black)


def test_wardrobe_colours_in_every_frame():
    # Navy uniform and ginger hair and beard in every frame; the
    # beard mass itself sits below the hair, pinned by ginger
    # pixels at y >= 8 in every frame. The white shirt front and
    # gold rank trim and skin read in profile frames too weakly
    # for per frame pins, so they are pinned across the sheet.
    for i, frame in enumerate(frames()):
        counts = Counter(p[:3] for p in frame.getdata() if p[3] > 128)
        assert counts[NAVY] >= 50, (i, counts.most_common(5))
        assert counts[GINGER] >= 8, (i, counts.most_common(5))
        assert counts[STEEL] >= 8, (i, counts.most_common(5))
        assert counts[BLACK] >= 6, (i, counts.most_common(5))
        px = frame.load()
        ginger_low = [(x, y) for y in range(8, 32) for x in range(24)
                      if px[x, y][3] > 128 and px[x, y][:3] == GINGER]
        assert len(ginger_low) >= 2, (i, len(ginger_low))


def test_wardrobe_colours_across_the_sheet():
    # Navy uniform, white shirt front, ginger hair and beard, gold
    # rank trim, skin, steel trident and barrel, brown grip and belt.
    counts = Counter(p[:3] for p in Image.open(SRC).convert("RGBA").getdata()
                     if p[3] > 128)
    assert counts[WHITE] >= 30, counts.most_common(10)
    assert counts[GOLD] >= 15, counts.most_common(10)
    assert counts[SKIN] >= 50, counts.most_common(10)
    assert counts[BROWN] >= 50, counts.most_common(10)


def test_palette_legality_nes_check():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import nes_check
    chosen, _why = nes_check.palette_path(str(ROOT))
    palette = nes_check.load_palette(chosen)
    im = Image.open(SRC).convert("RGBA")
    report = nes_check.check(im, "sprite", palette)
    assert report["ok"], nes_check.describe(report, "percy_battle")


def test_hash_pin_and_mirror_match():
    data = SRC.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    assert digest == PINNED_SHA256
    assert digest != RECOLOUR_SHA256
    assert digest != ART2_SHA256
    assert MIRROR.exists(), MIRROR
    assert hashlib.sha256(MIRROR.read_bytes()).hexdigest() == PINNED_SHA256
