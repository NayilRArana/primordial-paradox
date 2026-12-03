"""The shop menu must say what is selected and how to buy (playtest note): gold header and key hint footer."""
from pathlib import Path

GML = (Path(__file__).resolve().parent.parent / "game" / "scripts" / "pp_shop" / "pp_shop.gml").read_text(encoding="utf-8")


def test_shop_draws_gold_header_and_hint_footer():
    assert '"GOLD "' in GML
    assert '"Z BUY LEFT/RIGHT SELL X LEAVE"' in GML
    assert '"Z SELL LEFT/RIGHT BUY X LEAVE"' in GML


def test_shop_has_cursor_feedback_and_struck_rows():
    for needle in ("spr_pp_menu_cursor", "pp_font_draw_struck", "Not enough gold", "Pockets full", "Bought ",
                   "menu_move", "menu_select", "menu_cancel"):
        assert needle in GML, needle
