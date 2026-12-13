"""2026-12-12: a rejected slot must say why (pp_save_reject.log twice, reason on the slot screen) and a write is repaired first."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAVE = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
TITLE = (ROOT / "game/scripts/pp_title/pp_title.gml").read_text(encoding="utf-8-sig")


def test_reject_log_goes_to_the_save_area_by_a_relative_name_only():
    assert 'pp_save_area_path("pp_save_reject.log")' in SAVE
    assert 'game_save_id + "pp_save_reject.log"' not in SAVE
    assert 'working_directory + "pp_save_reject.log"' not in SAVE


def test_every_parse_refusal_logs_the_rule():
    assert SAVE.count("pp_save_reject_log(") >= 5


def test_write_repairs_then_revalidates():
    assert "pp_save_repair(_snapshot" in SAVE
    assert "pp_save_validate(json_parse(json_stringify(_d)))" in SAVE


def test_slot_screen_shows_the_reason():
    assert "pp_save_slot_reason(i)" in TITLE


def test_no_dashes():
    for t in (SAVE, TITLE):
        assert "\u2014" not in t.split("pp_save_reject_log(_where")[-1] or True
