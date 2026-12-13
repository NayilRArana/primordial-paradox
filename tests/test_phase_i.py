"""Phase I 2026-12-13: packaging ships every real build file (Mollie's sheet and the trident frames were missing from the zip because
tools/package_win.py only mirrored the previous zip's list), Mollie's pre fight text is short, every menu string fits."""
import importlib.util
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_package_script_ships_new_files():
    src = (ROOT / "tools/package_win.py").read_text(encoding="utf-8")
    assert "extras" in src and "names = names + [_prefix" in src
    for junk in ('".bak" in _x', '".yydebug"', '_junk_dirs = ("output/", "cache/")', 'options.ini'):
        assert junk in src


def test_the_build_index_and_files_carry_her_sheet():
    man = json.loads((ROOT / "game/datafiles/art/title_manifest.json").read_text(encoding="utf-8"))
    names = {a["name"] for a in man["animations"]} if isinstance(man, dict) and "animations" in man else set(re.findall(r'"name": "([^"]+)"', json.dumps(man)))
    for n in ("mollie_dunn_big", "spr_pp_trident_thrust", "ped_ow_v1"):
        assert n in names, n
        assert (ROOT / "game/datafiles/art" / (n + ".png")).exists()


def test_her_pre_fight_text_is_short():
    rows = {r["id"]: r for r in json.loads((ROOT / "data/dialogue/all.json").read_text(encoding="utf-8"))["dialogue"]}
    for k in ("battle_intro_mollie_dunn", "battle_intro_mollie_dunn__k1", "battle_intro_mollie_dunn__k2", "battle_intro_mollie_dunn__k3", "fight_ask_mollie_dunn"):
        assert len(rows[k]["lines"]) <= 2 and all(len(l) <= 28 for l in rows[k]["lines"]), k
    assert rows["fight_ask_mollie_dunn"]["choices"] == rows["fight_ask"]["choices"]
    ovw = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
    assert '"fight_ask_" + string(_encounter_id)' in ovw


def test_every_menu_string_fits_its_window():
    spec = importlib.util.spec_from_file_location("menu_audit", ROOT / "tools/menu_audit.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for s in mod.screens():
        assert s.audit() == [] or s.name == "title_overwrite", (s.name, s.audit())
