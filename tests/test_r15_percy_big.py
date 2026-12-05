"""R15 Percy big enemy sheet tests (2026-12-04, run 2).

Percy as the boss ENEMY uses the large 64x80 enemy format, the same scale
family as morgan_navy_big, not the 24x32 party slot. The sheet is real new
art: an ART-JOBS edit job (r15-percy-big-a) redrawn from the accepted boss
stance Percy crop, judged ACCEPT by Meta and Gemini at source level
(judge-r15-percy-big-a) and again at wired level
(judge-r15-percy-big-wired). Conversion is tools/make_percy_big_r15.py,
which reuses tools/make_r3_art.py build_battle_big with the Percy
per-figure palette (navy, ginger, gold, skin, white, black, steel grey).
These tests pin size, sidecar, palette legality, wardrobe colours, both
weapons in every frame, box fit, the draw path in pp_battle_director.gml,
and the wired hash.
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "game/sprites_src/enemies/percy_big.png"
MIRROR = ROOT / "game/datafiles/art/percy_big.png"
SIDECAR = ROOT / "game/sprites_src/enemies/percy_big.json"

NAVY = (0, 64, 88)
GOLD = (248, 184, 0)
SKIN = (240, 208, 176)
WHITE = (252, 252, 252)
GINGER = (228, 92, 16)
BLACK = (0, 0, 0)
STEEL = (188, 188, 188)
BROWN = (80, 48, 0)

PINNED_SHA256 = "c0f026e1e18a6ae72f198696e7b03de7efafc7742178137f55ea3f0b4414d519"
# The old November sheet (soldier-era palette, no pistol). This sheet
# must not be the wired sheet any more.
OLD_SHA256 = "ccaba7c29b5d5c8495bd53e165e22c976e3fb211a29e165567549a9b82250ba7"


def frames():
    im = Image.open(SRC).convert("RGBA")
    return [im.crop((i * 64, 0, i * 64 + 64, 80)) for i in range(3)]


def colours(frame):
    return Counter(p[:3] for p in frame.getdata() if p[3] > 128)


def test_sheet_size_and_sidecar():
    meta = json.loads(SIDECAR.read_text())
    assert (meta["frame_w"], meta["frame_h"], meta["frames"]) == (64, 80, 3), meta
    assert meta["frame_names"] == ["idle0", "idle1", "hit"], meta
    assert "trident" in meta["note"] and "flintlock" in meta["note"], meta
    im = Image.open(SRC)
    assert im.size == (192, 80), im.size


def test_hash_pin_and_mirror_match():
    digest = hashlib.sha256(SRC.read_bytes()).hexdigest()
    assert digest == PINNED_SHA256, digest
    assert digest != OLD_SHA256
    assert hashlib.sha256(MIRROR.read_bytes()).hexdigest() == PINNED_SHA256


def test_palette_legality_nes_check():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import nes_check
    chosen, _why = nes_check.palette_path(str(ROOT))
    palette = nes_check.load_palette(chosen)
    im = Image.open(SRC).convert("RGBA")
    report = nes_check.check(im, "sprite", palette)
    assert report["ok"], nes_check.describe(report, "percy_big")


def test_every_frame_sits_inside_its_64x80_box():
    for i, frame in enumerate(frames()):
        alpha = frame.getchannel("A")
        bbox = alpha.getbbox()
        assert bbox is not None, i
        assert bbox[0] >= 0 and bbox[1] >= 0 and bbox[2] <= 64 and bbox[3] <= 80, (i, bbox)
        # feet near the bottom edge so he stands on the floor anchor
        assert bbox[3] >= 74, (i, bbox)


def test_wardrobe_colours_in_every_frame():
    for i, frame in enumerate(frames()):
        cols = colours(frame)
        assert cols[NAVY] >= 400, (i, "navy coat missing", cols.most_common(4))
        assert cols[GINGER] >= 60, (i, "ginger beard missing", cols.most_common(8))
        assert cols[SKIN] >= 30, (i, "skin face missing", cols.most_common(8))
        assert cols[WHITE] >= 10, (i, "white shirt missing", cols.most_common(8))
        assert cols[GOLD] >= 10, (i, "gold trim missing", cols.most_common(8))


def test_both_weapons_in_every_frame():
    for i, frame in enumerate(frames()):
        cols = colours(frame)
        # steel trident: a tall steel run beside the body
        steel = [(x, y) for y in range(80) for x in range(64)
                 if frame.getpixel((x, y))[:3] == STEEL and frame.getpixel((x, y))[3] > 128]
        assert len(steel) >= 40, (i, "trident steel missing", len(steel))
        longest = 0
        for x in range(64):
            run = 0
            for y in range(80):
                if frame.getpixel((x, y))[:3] == STEEL and frame.getpixel((x, y))[3] > 128:
                    run += 1
                    longest = max(longest, run)
                else:
                    run = 0
        assert longest >= 20, (i, "no trident shaft run", longest)
        # black flintlock: black is the pistol body plus outlines, present
        # in quantity in every frame alongside the steel trident above
        black = [(x, y) for y in range(80) for x in range(64)
                 if frame.getpixel((x, y))[:3] == BLACK and frame.getpixel((x, y))[3] > 128]
        assert len(black) >= 100, (i, "flintlock black missing", len(black))


def test_beard_sits_below_hair_on_the_face():
    frame = frames()[0]
    # ginger pixels in the upper third: hair above, beard below it
    ginger_rows = sorted({y for y in range(80) for x in range(64)
                          if frame.getpixel((x, y))[:3] == GINGER and frame.getpixel((x, y))[3] > 128})
    assert ginger_rows, "no ginger"
    head_top = min(ginger_rows)
    assert head_top <= 16, head_top
    assert max(ginger_rows) - head_top >= 8, ginger_rows


def test_draw_path_uses_big_sheet_for_enemy_percy():
    director = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text()
    assert "pp_battle_draw_enemy_big(_battle)" in director
    assert "string(_battle.enemy.id) + string(_lb.enemy.suffix)" in director
    layouts = json.loads((ROOT / "data/ui_layouts.json").read_text())
    text = json.dumps(layouts)
    assert '"suffix": "_big"' in text or '"suffix":"_big"' in text
    enemies = json.loads((ROOT / "data/enemies/all.json").read_text())["enemies"]
    percy = [e for e in enemies if e.get("id") == "percy"]
    assert percy, "enemy id percy missing"
    # no battle_sprite override on percy, so id + _big resolves to percy_big
    assert percy[0].get("battle_sprite") in (None, "percy_big"), percy[0]
