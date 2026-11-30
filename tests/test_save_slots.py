"""Three save slots, the kill route save and the save stars (2026-11-30). Text and data level, no GameMaker."""
import json
import os
import re

import test_save as ts

ROOT = ts.ROOT
OW = os.path.join("game", "scripts", "pp_overworld", "pp_overworld.gml")
TITLE = os.path.join("game", "scripts", "pp_title", "pp_title.gml")


def macro_int(name):
    return int(re.search(r"#macro %s (\d+)" % name, ts.read_text(ts.CONFIG_GML)).group(1))


def test_slot_one_is_the_old_file_and_three_slots_exist():
    assert macro_int("PP_SAVE_SLOTS") == 3
    code = ts.read_code(ts.SAVE_GML)
    body = ts.function_body(code, "pp_save_slot_file")
    assert "if (_slot <= 1) return PP_SAVE_SLOT;" in body, "slot 1 must stay pp_save_01.json (migration)"
    assert '"pp_save_0" + string(min(_slot, PP_SAVE_SLOTS)) + ".json"' in body
    assert ".bak" in ts.function_body(code, "pp_save_name_backup")
    write = ts.function_body(code, "pp_save_write")
    assert "_s.io_slot = _s.slot;" in write, "a write goes to the current slot"
    assert "slot_present" in write


def test_summary_line_fits_the_256_px_frame_with_the_8_px_font():
    cols = macro_int("PP_SAVE_SUMMARY_COLS")
    assert cols * 8 <= 256 - 2 * 16
    body = ts.function_body(ts.read_code(ts.SAVE_GML), "pp_save_slot_summary")
    assert "PP_SAVE_SUMMARY_COLS - string_length(_head) - string_length(_tail)" in body
    # Mirror of the worst case: every real map name, a long clock and a full party.
    maps = json.load(open(os.path.join(ROOT, "data", "maps", "all.json"), encoding="utf-8"))["maps"]
    glyphs = " !\"'()*,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ[]abcdefghijklmnopqrstuvwxyz"
    for m in maps:
        head, tail = "3 ", " 999:59 P4 K99"
        line = head + m["name"].upper()[:max(1, cols - len(head) - len(tail))] + tail
        line = line[:cols]
        assert len(line) * 8 <= 256 - 32, line
        assert all(c in glyphs for c in line), "font has no glyph for %r" % line


def test_kill_route_writes_a_save_before_the_credits():
    body = ts.function_body(ts.read_code(OW), "pp_flow_credits_start")
    assert 'string(_variant) == "kill"' in body and '"own_percys_flintlock"' in body
    assert '"percy killed"' in body and "pp_save_write(" in body and "true, true" in body
    assert "try {" in body and "pp_recruit_save_error.txt" in body, "same robust logging as the spare route"
    assert body.index("pp_save_write(") < body.index("pp_credits_start")


def test_kill_route_save_round_trips_the_ledger_flags():
    flags = {"percy_killed": True, "own_percys_flintlock": True, "equip_percys_flintlock": True,
             "kill_quay_gull": True, "kill_quay_rats": True, "kill_morgan_gate": True,
             "scene_quay_percy_kill": True, "corrupt_seen_1": True}
    doc = ts._save_document(map="southampton_town_quay", spawn="start", x=23, y=36, flags=flags,
                            seen_scenes=["quay_percy_kill"],
                            counters={"bosses_killed": 2, "bosses_spared": 0, "regulars_killed": 5, "regulars_spared": 0})
    assert ts.save_document_errors(doc) == []
    again = json.loads(json.dumps(doc))
    for name in flags:
        assert again["flags"][name] is True
    for name in ("percy_killed", "own_percys_flintlock", "equip_percys_flintlock", "kill_quay_gull", "corrupt_seen_1"):
        assert name in ts._load_json("flags.json")["flags"] or name.startswith("scene_")


def test_save_stars_are_placed_on_free_walkable_tiles_and_wired():
    maps = {m["id"]: m for m in json.load(open(os.path.join(ROOT, "data", "maps", "all.json"), encoding="utf-8"))["maps"]}
    placed = 0
    for mid, m in maps.items():
        for a in m.get("actors", []):
            if a["kind"] != "save_point":
                continue
            placed += 1
            assert m["collision"][a["y"]][a["x"]] == "0", (mid, a)
            assert a["dialogue"] == "save_point_ask"
            assert not any(t["x"] == a["x"] and t["y"] == a["y"] for t in m["triggers"])
            assert mid != "halls_car_park"
    assert placed >= 3
    assert any(a["id"] == "save_star_quay" for a in maps["southampton_town_quay"]["actors"])
    assert any(a["id"] == "save_star_bridge" for a in maps["southampton_town_quay"]["actors"])
    d = {e["id"]: e for e in json.load(open(os.path.join(ROOT, "data", "dialogue", "all.json"), encoding="utf-8"))["dialogue"]}
    assert [c["label"] for c in d["save_point_ask"]["choices"]] == ["YES", "NO"]
    assert d["save_point_ask"]["choices"][0]["goto"] == "save_point_done"
    flags = ts._load_json("flags.json")["flags"]
    assert "save_point_yes" in flags and "save_point_no" in flags
    body = ts.function_body(ts.read_code(OW), "pp_savepoint_after_dialogue")
    for needle in ("pp_ledger.hp = _party.max_hp", 'pp_audio_play("save_jingle")', "pp_save_write("):
        assert needle in body
    assert os.path.exists(os.path.join(ROOT, "game", "datafiles", "art", "save_star_ow.png"))
    man = json.load(open(os.path.join(ROOT, "game", "datafiles", "art", "title_manifest.json"), encoding="utf-8"))
    assert "save_star_ow" in json.dumps(man)


def test_slot_picker_keeps_keyboard_and_pad_actions():
    code = ts.read_code(TITLE)
    body = ts.function_body(code, "pp_title_step_slots")
    for action in ('pp_pressed("confirm")', 'pp_pressed("cancel")', 'pp_menu_axis("up", "down")'):
        assert action in body
    assert "OVERWRITE SLOT" in ts.function_body(code, "pp_title_draw_slots")
