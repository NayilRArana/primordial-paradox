"""Round 12 regression tests: invisible wall at Morgan's old spot, Zander sheet restore.

Wall: pedestrian markers on the quay (walk_soton_student) are hidden until Percy is
resolved (pp_overworld_marker_hidden), but pp_world_blocked used to treat every
non-touch trigger as solid without checking that gate, so a hidden pedestrian at
(10,9), in front of the blue house at the top left where Morgan used to stand,
blocked the walker with nothing visible at its tile. The fix is
pp_overworld_trigger_hidden, which mirrors the draw and fire gates, and
pp_world_blocked now skips hidden triggers.

Zander: round 9's make_zander_battle_r9.py overwrote the Castlevania style
sheet (art/make_cv_sprites_v9.py, HEAD c224e91, sha256 a77dcd50...) with a
sheet whose frames touch the right edge of the 24x32 battle slot.
R13 correction: the vision judge on contact-r12-zander-candidates.png
showed the c224e91 sheet is the flat monochrome silhouette Nayil complained
about, while the detailed R9 sheet is the Castlevania one. So the R9 sheet
is reinstated and fitted inside the box by tools/make_zander_battle_fit.py,
and the r9 generator stays retired.
"""
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OVERWORLD = (ROOT / "game" / "scripts" / "pp_overworld" / "pp_overworld.gml").read_text(encoding="utf-8")
ZANDER_SHA = "c54e364f6c6ee6d7bdae99ea2c3c2d90999627ceb118c0c7ec89e41340d738de"


def function_body(src, name):
    start = src.index(f"function {name}")
    nxt = src.find("\nfunction ", start + 1)
    return src[start:nxt if nxt != -1 else len(src)]


def test_blocked_skips_hidden_triggers():
    body = function_body(OVERWORLD, "pp_world_blocked")
    assert "pp_overworld_trigger_hidden" in body, body


def test_trigger_hidden_mirrors_draw_and_fire_gates():
    body = function_body(OVERWORLD, "pp_overworld_trigger_hidden")
    assert "pp_overworld_marker_hidden" in body
    assert "pp_world_calm" in body
    assert "pp_ledger_flag" in body
    assert "pp_overworld_trigger_seen" in body


def test_no_solid_collision_on_floor_art_on_any_map():
    maps = json.loads((ROOT / "data" / "maps" / "all.json").read_text(encoding="utf-8"))["maps"]
    ship = json.loads((ROOT / "data" / "maps" / "ship_sample.json").read_text(encoding="utf-8"))["maps"]
    bad = []
    for m in list(maps) + list(ship):
        legend = m.get("tile_legend", {})
        for y, row in enumerate(m["collision"]):
            for x, c in enumerate(row):
                if c in "12" and legend.get(m["tiles"][y][x]) == "floor":
                    bad.append((m["id"], x, y))
    assert bad == [], bad


def test_quay_pedestrian_in_front_of_top_left_house_is_gated():
    maps = json.loads((ROOT / "data" / "maps" / "all.json").read_text(encoding="utf-8"))["maps"]
    quay = [m for m in maps if m["id"] == "southampton_town_quay"][0]
    ped = [t for t in quay["triggers"] if t.get("marker_kind") == "pedestrian"]
    assert any(t["x"] == 10 and t["y"] == 9 for t in ped)
    hidden = function_body(OVERWORLD, "pp_overworld_marker_hidden")
    assert "percy_resolved" in hidden


def test_zander_sheet_is_the_fitted_castlevania_sheet_pinned_by_hash():
    data = (ROOT / "game" / "sprites_src" / "chars" / "zander_battle.png").read_bytes()
    assert hashlib.sha256(data).hexdigest() == ZANDER_SHA


def test_zander_frames_fit_the_24x32_battle_slot():
    im = Image.open(ROOT / "game" / "sprites_src" / "chars" / "zander_battle.png").convert("RGBA")
    assert im.size == (168, 32)
    for f in range(7):
        bbox = im.crop((f * 24, 0, f * 24 + 24, 32)).getchannel("A").getbbox()
        assert bbox is not None
        assert bbox[0] >= 1 and bbox[2] <= 23, (f, bbox)
        assert bbox[1] >= 0 and bbox[3] <= 32, (f, bbox)


def test_r9_generator_is_retired():
    tools = ROOT / "tools"
    assert not (tools / "make_zander_battle_r9.py").exists()
    retired = tools / "make_zander_battle_r9.py.retired"
    assert retired.exists()
    assert "RETIRED R12" in retired.read_text(encoding="utf-8")
