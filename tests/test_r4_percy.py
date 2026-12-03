"""Round 4 Percy overworld regression tests (r4-percy)."""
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


def test_percy_sheet_is_16x16_eight_frames():
    meta = json.loads((ROOT / "game/sprites_src/chars/percy_ow_r3.json").read_text())
    assert (meta["frame_w"], meta["frame_h"], meta["frames"]) == (16, 16, 8), meta
    im = Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png")
    assert im.size == (128, 16), im.size


def test_percy_sheet_passes_nes_check():
    import nes_check
    chosen, _why = nes_check.palette_path(str(ROOT))
    palette = nes_check.load_palette(chosen)
    im = Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png").convert("RGBA")
    problems = nes_check.check(im, "sprite", palette)
    assert problems["ok"], problems


def test_percy_sheet_keeps_ginger_beard_navy_trident_grey():
    im = Image.open(ROOT / "game/sprites_src/chars/percy_ow_r3.png").convert("RGBA")
    counts = Counter(p[:3] for p in im.getdata() if p[3] > 128)
    assert counts[NAVY] > 100, counts.most_common(6)
    assert counts[BROWN] > 20, counts.most_common(6)
    assert counts[SKIN] > 50, counts.most_common(6)
    assert counts[WHITE] > 20, counts.most_common(6)
    assert counts[GREY] > 5, counts.most_common(6)


def test_gml_macro_names_percy_ow_r3_and_draw_is_generic():
    src = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(errors="ignore")
    assert '#macro PP_PERCY_SHEET "percy_ow_r3"' in src
    # Hitbox and walk speed are not in this file's Percy branch: the actor
    # draw is generic over the sheet frame (pp_art_draw with _frame), so a
    # 16x16 sheet needs no draw change. Assert the generic call exists.
    assert "pp_art_draw(_sheet, _frame, _sx, _sy, PP_UNTINTED, 1)" in src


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
