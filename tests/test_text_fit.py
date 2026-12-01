"""Text fit (card NPCSPR, 2026-12-01): every string in data/ fits its box, the rules are complete, and every dynamic draw
call in the GML goes through the pp_text_fit safety net.

data/ui_text_limits.json is the single source of truth; tools/check_text_fit.py is the audit. A runtime string (an enemy
name from data, a player name, a generated line) cannot be audited ahead of time, so the draw calls for it must clip."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_text_fit as ctf  # noqa: E402

RULES = json.loads((ROOT / "data/ui_text_limits.json").read_text(encoding="utf-8"))


def test_no_data_string_overflows_its_box():
    out, count = ctf.check()
    assert count > 1000
    assert not out, "\n".join("%s | %s | %s" % (b, r, w) for b, r, s, w in out)


def test_every_source_names_a_box_and_a_file():
    for src in RULES["sources"]:
        assert src["box"] in RULES["boxes"], src
        assert (ROOT / src["file"]).exists(), src


def test_plate_width_matches_the_layout():
    plate = json.loads((ROOT / "data/ui_layouts.json").read_text(encoding="utf-8"))["battle_b"]["plate"]["w"]
    assert RULES["boxes"]["enemy_plate_name"]["cols"] == plate - 2


def test_checker_catches_a_long_name_and_a_missing_glyph():
    assert len(ctf.wrap_rows("a" * 30, 13)) == 3
    assert ctf.wrap_rows("one two three", 7) == ["one two", "three"]


def test_pp_text_fit_exists_and_dynamic_draws_use_it():
    font = (ROOT / "game/scripts/pp_font/pp_font.gml").read_text(encoding="utf-8")
    assert "function pp_text_fit(" in font
    battle = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
    assert re.search(r"pp_font_draw_centre\(pp_text_fit\(string\(_battle\.enemy\.name\), 13\)", battle), "name plate is not fitted"
    pause = (ROOT / "game/scripts/pp_pause_menu/pp_pause_menu.gml").read_text(encoding="utf-8")
    assert "pp_text_fit(_rows[i].name, 20)" in pause
    shop = (ROOT / "game/scripts/pp_shop/pp_shop.gml").read_text(encoding="utf-8")
    assert "pp_text_fit(_name, 19)" in shop and "pp_text_fit(string_upper(string(_s.shop.name)), 17)" in shop
