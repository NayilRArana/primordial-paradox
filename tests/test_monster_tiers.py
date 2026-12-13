"""Tiers 2026-12-13 (Nayil): monsters (storm encounters that are not Morgan or Percy) always have to be killed and do not count
toward the mercy mechanic; Sky Splitter and the calm quay need only the monsters gone. Python mirror of the pure rules plus
pins on the GML text."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]


def gml(p):
    return (ROOT / p).read_text(encoding="utf-8")


ENC = json.loads((ROOT / "data/encounters/all.json").read_text(encoding="utf-8"))["encounters"]
MON = [e["id"] for e in ENC if e.get("tier") == "monster"]
LED, DIR = gml("game/scripts/pp_ledger/pp_ledger.gml"), gml("game/scripts/pp_battle_director/pp_battle_director.gml")


def gone(flags, i):
    return bool(flags.get("kill_" + i) or flags.get("dealt_" + i))


def sky_splitter(flags):          # pp_all_encounters_killed
    return all(gone(flags, i) for i in MON)


def calm(flags):                  # pp_calm_condition
    return sky_splitter(flags) and any(flags.get(f) for f in ("percy_killed", "kill_percy", "percy_spared", "percy_resolved"))


def record_exit(ledger, kind, exit_):       # pp_ledger_record_exit
    if kind == "monster":
        return
    ledger["spared" if exit_ == "spared" else "killed"] += 1


def migrate(flags, spares):       # pp_storm_migrate_legacy
    if flags.get("storm_dealt_migrated"):
        return 0
    accounted = sum(1 for i in MON if flags.get("dealt_" + i)) + sum(1 for f in ("morgan_spared", "percy_spared", "sailor_spared", "kronos_spared") if flags.get(f))
    credit, given = spares - accounted, 0
    for i in MON:
        if credit <= 0:
            break
        if gone(flags, i):
            continue
        flags["dealt_" + i] = True
        credit -= 1
        given += 1
    flags["storm_dealt_migrated"] = True
    return given


def test_tier_tag_is_one_field_on_the_five_quay_monsters():
    assert MON == ["quay_gull", "quay_rats", "quay_knot", "quay_officer", "quay_wave"]
    assert not [e["id"] for e in ENC if "tier" in e and e["id"] not in MON]
    for i in ("morgan_gate", "percy"):
        assert next(e for e in ENC if e["id"] == i).get("tier", "human") == "human"
    assert (ROOT / "game/datafiles/encounters/all.json").read_text(encoding="utf-8") == (ROOT / "data/encounters/all.json").read_text(encoding="utf-8")


def test_sky_splitter_and_calm_need_only_the_monsters():
    f = {"kill_" + i: True for i in MON}
    assert sky_splitter(f)                     # Morgan never needed, nobody's spare counted
    assert not calm(f)                         # calm waits for Percy to be out of the story
    for p in ("percy_killed", "percy_spared", "percy_resolved"):
        assert calm({**f, p: True})
    f.pop("kill_quay_wave")
    assert not sky_splitter(f) and not calm({**f, "percy_killed": True})
    assert calm({**f, "dealt_quay_wave": True, "percy_killed": True})      # an older save's spared monster counts as gone


def test_monsters_move_no_counter_humans_still_do():
    c = {"killed": 0, "spared": 0}
    for _ in range(5):
        record_exit(c, "monster", "down")
    assert c == {"killed": 0, "spared": 0}
    record_exit(c, "regular", "spared")
    record_exit(c, "boss", "down")
    assert c == {"killed": 1, "spared": 1}


def test_old_save_with_a_spared_monster_is_counted_gone_and_never_stuck():
    f = {"kill_" + i: True for i in MON[:3]}
    f["percy_killed"] = True
    assert not calm(f)
    assert migrate(f, spares=2) == 2 and calm(f)
    assert migrate(f, spares=9) == 0
    g = {"kill_quay_gull": True, "percy_spared": True}
    assert migrate(g, spares=1) == 0 and migrate({**g, "storm_dealt_migrated": False}, spares=2) == 1   # Percy accounts for one spare; only the rest is credited


def test_gml_pins():
    for needle in ("function pp_encounter_is_monster(_enc)", "function pp_encounter_id_is_monster(_id)", "function pp_monster_gone(_ledger, _id)",
                   "function pp_monster_count(_ledger)", "if (_kind == \"monster\") return _ledger;",
                   "if (!pp_encounter_is_monster(_list[i])) continue;", "pp_ledger_flag(_ledger, \"dealt_\" + string(_id))"):
        assert needle in LED, needle
    assert 'var _spared' not in LED[LED.index("function pp_calm_first_missing"):LED.index("function pp_calm_condition")]
    assert "bosses_spared + _c.regulars_spared > 0" not in LED
    assert 'if (pp_encounter_is_monster(_battle.encounter)) _kind = "monster";' in DIR
    assert "if (pp_encounter_is_monster(_battle.encounter)) {" in DIR            # the spare action guard
    cmds = gml("game/scripts/pp_battle_commands/pp_battle_commands.gml")
    assert 'if (pp_encounter_is_monster(_battle.encounter)) return { enabled: false, reason: "it will not stop" };' in cmds
    assert "pp_encounter_is_monster(_battle.encounter)) _battle.talk_mercy = _before;" in gml("game/scripts/pp_battle_text/pp_battle_text.gml")
    assert "pp_encounter_is_monster(_battle.encounter)) _battle.talk_mercy = _before;" in gml("game/scripts/pp_talk_live/pp_talk_live.gml")
    # calm quay: PP-18 replaces PP-03 and the storm sounds stop with the storm
    au = gml("game/scripts/pp_audio/pp_audio.gml")
    assert "_cue == PP_AUDIO_STORM_ROOM_CUE && pp_world_calm()" in au and '#macro PP_AUDIO_CALM_QUAY_CUE "PP-18"' in au
    assert "if (pp_world_calm()) return false;" in gml("game/scripts/pp_storm/pp_storm.gml")
    ow = gml("game/scripts/pp_overworld/pp_overworld.gml")
    assert "_world.calm_state = _calm;\n        // TIERS 2026-12-13" in ow
    pm = gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")
    assert 'PP_OBJ_MONSTER_TEXT "Get rid of the monsters to calm the storm."' in pm and "pp_monster_count(_ledger)" in pm


def test_calm_cue_is_a_finished_cue():
    cue = next(c for c in json.loads((ROOT / "data/audio.json").read_text(encoding="utf-8"))["cues"] if c["id"] == "PP-18")
    assert cue["pending"] is False and cue["delivered_file"] and (ROOT / cue["delivered_file"]).exists()
    assert next(m for m in json.loads((ROOT / "data/maps/all.json").read_text(encoding="utf-8"))["maps"] if m["id"] == "southampton_town_quay")["music"] == "PP-03"


def test_no_dashes_in_the_new_text():
    for t in (LED, DIR):
        blk = t[t.index("TIERS 2026-12-13"):][:3000]
        assert "\u2013" not in blk and "\u2014" not in blk


def test_monsters_have_no_spare_text_and_the_bolt_row_points_at_the_main_quest():
    enemies = {r["id"]: r for r in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}
    dlg = {r["id"] for r in json.loads((ROOT / "data/dialogue/all.json").read_text(encoding="utf-8"))["dialogue"]}
    for e in (x for x in ENC if x.get("tier") == "monster"):
        assert "win_dialogue_spare" not in e
        assert e["enemies"][0] + "_win_spare" not in dlg
        row = enemies[e["enemies"][0]]
        assert not [k for k in ("spare_hint", "spare_ready_hint", "spare_refusal") if k in row]
    assert (ROOT / "game/datafiles/dialogue/all.json").read_text(encoding="utf-8") == (ROOT / "data/dialogue/all.json").read_text(encoding="utf-8")
    pm = gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")
    assert 'progress: "MONSTERS: SEE MAIN QUEST"' in pm and 'targets: [ { label: "MORGAN", state: _morgan } ]' in pm
    assert "DEALT WITH" not in pm.split("// OBJECTIVES card")[1].split("/// One step of the open menu")[0].replace("DEALT WITH N of M", "")
    assert "win_dialogue_spare" in gml("tools/check_data.py") and "a monster cannot be spared" in gml("tools/check_data.py")
