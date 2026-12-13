"""2026-12-12: no file write may receive an absolute path built from game_save_id, working_directory or an env variable.

GameMaker prefixes its save area onto every file name, so an absolute path lands in a nested copy of the profile path
(laptop evidence: LOCALAPPDATA/PrimordialParadox/AppData/Local/PrimordialParadox/...). Writes use pp_save_area_path or a
plain relative literal. Reads of bundled files may still start from working_directory. No dashes in this file.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"
WRITERS = ("file_text_open_write", "file_text_open_append", "file_bin_open", "buffer_save", "buffer_save_async",
           "file_copy", "file_delete", "file_rename", "directory_create", "ini_open", "file_text_open_from_string")
ABSOLUTE = re.compile(r"game_save_id|working_directory|program_directory|temp_directory|cache_directory|environment_get_variable")


def gml_files():
    for d in ("scripts", "objects", "rooms"):
        for p in (GAME / d).rglob("*.gml"):
            yield p


def calls(src):
    for w in WRITERS:
        for m in re.finditer(r"\b" + w + r"\s*\(", src):
            depth, i = 1, m.end()
            while i < len(src) and depth:
                depth += (src[i] == "(") - (src[i] == ")")
                i += 1
            yield w, src[m.start():i]


def test_no_write_call_gets_an_absolute_path():
    bad = []
    for p in gml_files():
        for w, text in calls(p.read_text(encoding="utf-8-sig")):
            if ABSOLUTE.search(text):
                bad.append((p.name, text[:100]))
    assert not bad, bad


def test_the_detector_would_catch_the_old_code():
    assert list(calls('var _f = file_text_open_append(game_save_id + "x.log");'))
    assert ABSOLUTE.search(list(calls('file_text_open_write(working_directory + "pp_crash.log")'))[0][1])


def test_one_path_helper_and_migration_exist():
    s = (GAME / "scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
    assert "function pp_save_area_path(" in s
    assert "function pp_save_migrate_old(" in s
    assert "pp_save_migrate_old();" in s
    folders = s[s.index("function pp_save_old_folders"):s.index("function pp_save_peek")]
    assert '"default/"' in folders and "AppData/Local/PrimordialParadox/" in folders
    assert ":" not in re.sub(r'"[^"]*"', "", folders).replace("{", "")  # no drive letter or absolute folder


def test_exit_zero_is_valid_and_the_validator_takes_int64():
    s = (GAME / "scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
    body = s[s.index("function pp_save_number"):s.index("function pp_save_boolish")]
    assert "is_numeric(_value)" in body and "is_real(_value)" not in body.replace("// ", "").split("\n", 6)[-1]
    cfg = (GAME / "scripts/pp_config/pp_config.gml").read_text(encoding="utf-8-sig")
    assert re.search(r"enum PPExit \{\s*down = 0,\s*spared = 1,\s*turned = 2", cfg)
    assert "SAVE REPAIR FIRED" in s


def test_enemy_killed_flags_are_allowed_so_the_repair_does_not_drop_them():
    s = (GAME / "scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
    body = s[s.index("function pp_save_flag_allowed"):s.index("function pp_save_counter_keys")]
    assert '"_killed"' in body
    ow = (GAME / "scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8-sig")
    assert '+ "_killed", true' in ow  # the producer that makes <enemy>_killed
