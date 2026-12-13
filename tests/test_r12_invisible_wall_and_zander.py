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
R14 correction (2026-12-04, coordinator): Nayil complained while playing
build 22:19, which already contained the R9 blond sheet, so the R9 sheet
is the old terrible non Castlevania version. His accepted Castlevania
sheet is the CVv9 sheet at c224e91. It is restored exactly (a77dcd50...),
the R9 fit generator is retired too, and the box fit is fixed in the
layout instead: the party panel moved to y 112 h 7 so a 24x32 sprite
drawn at party_y sits wholly inside the panel box.
"""
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OVERWORLD = (ROOT / "game" / "scripts" / "pp_overworld" / "pp_overworld.gml").read_text(encoding="utf-8")
ZANDER_SHA = "a77dcd50b0004983b5fcc416d7de2bddd5dbae9dbc93dd19c91a8c2e91994d3c"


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
    # The gate is pp_world_percy_gone (percy_resolved, percy_killed or percy_spared), not a literal flag in the body.
    assert "pp_world_percy_gone()" in hidden
    gone = function_body(OVERWORLD, "pp_world_percy_gone")
    assert "percy_resolved" in gone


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


def test_r13_fit_generator_is_retired_r14():
    tools = ROOT / "tools"
    assert not (tools / "make_zander_battle_fit.py").exists()
    retired = tools / "make_zander_battle_fit.py.retired"
    assert retired.exists()
    assert "RETIRED R14" in retired.read_text(encoding="utf-8")


def test_party_drawn_rect_sits_wholly_inside_the_panel_box_r14():
    # R14: r13-battle-zander2.png showed Zander standing on top of his
    # party plate, head above it. The drawn rect is party_x/party_y with
    # the sheet size 24x32, for every slot and party size (step is fixed).
    layouts = json.loads((ROOT / "data" / "ui_layouts.json").read_text(encoding="utf-8"))
    panel = layouts["battle_b"]["panel"]
    top = panel["y"]
    bottom = panel["y"] + panel["h"] * 8
    assert panel["party_y"] >= top + 8, "sprite top is over the panel border"
    assert panel["party_y"] + 32 <= bottom - 8, "sprite bottom is over the panel border"
    assert panel["name_y"] >= panel["party_y"] + 32
    assert panel["name_y"] + 8 <= bottom
    assert bottom <= 168, "panel must not reach into the command band"
    # HP and WILL text and bars must be inside the panel too, so they stay
    # readable in the panel and in the dodge phase strip (test_battle_hud).
    assert panel["hp_y"] >= top and panel["will_bar_y"] + panel["bar_h"] <= bottom
    for i in range(4):
        left = panel["party_x"] + i * panel["party_step"]
        assert left >= 0 and left + 24 <= 256
        assert left + 24 <= panel["rule_x"] or i >= 3
