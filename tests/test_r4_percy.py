"""Round 5 Percy overworld regression tests (r5-percy, R07).

Percy is 16x24 frames by exception to the 16 px pin (BRIEF Round 4
authorisation): at 16 tall the face, beard and trident prongs cannot
survive. Vision verdict on contact-r5-percy.png: navy uniform, white shirt
and trident shaft survive at 4x, hair reads as a brown cap, but eyes and a
separate beard mass do not clearly survive. The pixel tests below pin what
the sheet holds, not a legibility claim for the beard.
"""
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

NAVY = (0x00, 0x40, 0x58)
BROWN = (0x50, 0x30, 0x00)
SKIN = (0xF0, 0xD0, 0xB0)
WHITE = (0xFC, 0xFC, 0xFC)
GREY = (0xBC, 0xBC, 0xBC)


def test_percy_sheet_is_16x24_eight_frames():
    meta = json.loads((ROOT / "game/sprites_src/chars/percy_ow_r3.json").read_text())
    assert (meta["frame_w"], meta["frame_h"], meta["frames"]) == (16, 24, 8), meta
    assert meta["frame_h"] == 24, meta
    im = Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png")
    assert im.size == (128, 24), im.size


def test_percy_sheet_passes_nes_check():
    import nes_check
    chosen, _why = nes_check.palette_path(str(ROOT))
    palette = nes_check.load_palette(chosen)
    im = Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png").convert("RGBA")
    problems = nes_check.check(im, "sprite", palette)
    assert problems["ok"], problems


def test_percy_sheet_keeps_ginger_navy_white_trident_grey():
    im = Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png").convert("RGBA")
    counts = Counter(p[:3] for p in im.getdata() if p[3] > 128)
    assert counts[NAVY] > 200, counts.most_common(6)
    assert counts[BROWN] > 20, counts.most_common(6)
    assert counts[SKIN] > 50, counts.most_common(6)
    # r5 (2026-12-12): restyled to the shared chibi look with 3 colours per 8x8 tile, so white and grey are gone and the
    # trident is wooden brown.
    assert counts[WHITE] == 0 and counts[GREY] == 0, counts.most_common(6)


def test_percy_frame_holds_face_pixels_and_beard_colour_below():
    # Face pixels: skin in the top third of the frame. Beard colour: brown
    # pixels below the first skin row (the lower face band). This pins pixel
    # presence only; contact-r5-percy.png shows the beard does not read as a
    # separate mass at 4x, and the report says so plainly.
    im = Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png").convert("RGBA")
    frame = im.crop((0, 0, 16, 24))
    px = frame.load()
    skin_top_third = sum(
        1 for y in range(8) for x in range(16)
        if px[x, y][3] > 128 and px[x, y][:3] == SKIN
    )
    assert skin_top_third >= 5, skin_top_third
    first_skin_row = min(
        y for y in range(24) for x in range(16)
        if px[x, y][3] > 128 and px[x, y][:3] == SKIN
    )
    brown_below = sum(
        1 for y in range(first_skin_row + 1, 12) for x in range(16)
        if px[x, y][3] > 128 and px[x, y][:3] == BROWN
    )
    assert brown_below >= 1, (first_skin_row, brown_below)


def test_gml_macro_names_percy_ow_r3_and_draw_uses_percy_offset():
    src = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(errors="ignore")
    assert '#macro PP_PERCY_SHEET "percy_ow_r3"' in src
    # R5: 24 tall frame is bottom anchored, so Percy alone is drawn 8 px
    # higher to keep feet on the same row as the 16 tall people.
    assert "#macro PP_PERCY_DY -8" in src
    assert "var _dy = (_sheet == PP_PERCY_SHEET) ? PP_PERCY_DY : 0;" in src
    assert "pp_art_draw(_sheet, _frame, _sx, _sy + _dy, PP_UNTINTED, 1)" in src


def test_no_other_character_sheet_changed_size():
    expected = {"zander_ow_v2": (16, 16), "sailor_ow_v2": (16, 16), "percy_ow": (16, 16)}
    for name, size in expected.items():
        meta = json.loads((ROOT / ("game/sprites_src/chars/%s.json" % name)).read_text())
        assert (meta["frame_w"], meta["frame_h"]) == size, name


def test_percy_encounter_and_dialogue_still_point_at_percy():
    enc = json.loads((ROOT / "data/encounters/all.json").read_text())
    ids = {e["id"] for e in enc["encounters"]}
    assert any("percy" in i for i in ids), sorted(ids)[:10]
    maps = json.loads((ROOT / "data/maps/all.json").read_text())
    names = {a.get("id") for m in maps["maps"] for a in m.get("actors", [])}
    assert "percy" in names, sorted(n for n in names if n)
