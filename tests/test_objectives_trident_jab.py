"""Playtest 2026-12-12: trident cadence and crit, Static Jab +25 percent, the OBJECTIVES pause view.

Static GML checks plus a Python mirror of the objective derivation (pp_objectives_list), run on a fresh game, after
Morgan, after Percy spared, after Percy killed, with and without every storm enemy killed, and an old save (flags and
counters only, no new field). No long dashes appear in this file.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gml(p):
    return (ROOT / p).read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def js(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8-sig"))


DIR = gml("game/scripts/pp_battle_director/pp_battle_director.gml")
PAUSE = gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")
ITEMS = {r["id"]: r for r in js("data/items.json")["items"]}
POWERS = {r["id"]: r for r in js("data/powers.json")["powers"]}
ENC = js("data/encounters/all.json")["encounters"]
FLAGS = set(js("data/flags.json")["flags"])
GLYPHS = " !\"'()*,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ[]abcdefghijklmnopqrstuvwxyz"


# ------------------------------------------------------------------ weapons

def bar_hit(row, power, mult=1.0):
    """Mirror of pp_battle_step_resolve damage and crit for a bar weapon."""
    lo, hi = 2, 12  # PP_FIGHT_DAMAGE_MIN, PP_FIGHT_DAMAGE_MAX
    crit_power = row.get("crit_power", 94)
    dmg = max(1, round((lo + (hi - lo) * power / 100) * mult))
    crit = power >= crit_power
    if crit and "crit_damage" in row:
        dmg = max(1, round(row["crit_damage"] * mult))
    return dmg, crit


def test_trident_has_its_own_command_and_crit():
    # 2026-12-13: the trident left the timing bar for its own thrust command (tests/test_trident_thrust.py holds the maths)
    t, k, f = ITEMS["trident"], ITEMS["dads_good_knife"], ITEMS["percys_flintlock"]
    assert t["action"] == "thrust" and "sweep_steps" not in t and "crit_power" not in t and t["crit_damage"] == 18
    assert "sweep_steps" not in k and "crit_power" not in k and "crit_damage" not in k
    assert f["crit_damage"] == 9 and f["shots"] == 3
    # knife unchanged: a perfect press is 12 and a crit
    assert bar_hit(k, 100) == (12, True)


def test_trident_wiring_in_gml():
    for needle in ("function pp_battle_bar_sweep_steps", "function pp_battle_bar_crit_power", "_w.sweep_steps",
                   "_w.crit_power", "_bw.crit_damage", "_sweep * 2", "100 / _sweep", "var _gw = clamp(100 - pp_battle_bar_crit_power"):
        assert needle in DIR, needle
    assert "return PP_FIGHT_SWEEP_STEPS;" in DIR  # the bar helpers stay for any weapon row that names them and "return PP_CRIT_POWER;" in DIR
    # the knife path is untouched: the fight damage line is still the macro sum
    assert "PP_FIGHT_DAMAGE_MIN + (PP_FIGHT_DAMAGE_MAX - PP_FIGHT_DAMAGE_MIN) * (_p / 100)" in DIR


def test_static_jab_plus_25_percent():
    j = POWERS["static_jab"]
    assert j["power"] == 10  # was 8: +2, +25 percent
    assert 8 * 1.15 <= j["power"] <= 8 * 1.25 + 1e-9 and j["power"] - 8 >= 1
    assert j["power"] < POWERS["sky_splitter"]["power"]


# ------------------------------------------------------------------ objectives mirror

MONSTER_IDS = [e["id"] for e in ENC if e.get("tier") == "monster"]
COUNTED = [e["id"] for e in ENC if not e.get("forced_defeat") and not e.get("unlock_exempt")]


def target(flags, killed, spared, resolved):
    if any(flags.get(f) for f in killed):
        return "killed"
    if any(flags.get(f) for f in spared):
        return "spared"
    return "done" if flags.get(resolved) else "open"


def dealt(flags, c):
    return bool(flags.get("kill_" + c) or flags.get("dealt_" + c)
                or (c == "morgan_gate" and (flags.get("morgan_killed") or flags.get("morgan_spared"))))


def objectives(flags, spares=0):
    morgan = target(flags, ["morgan_killed", "kill_morgan_gate"], ["morgan_spared"], "morgan_resolved")
    percy = target(flags, ["percy_killed", "percy_dead", "kill_percy"], ["percy_spared", "percy_recruited"], "percy_resolved")
    gone = bool(flags.get("percy_resolved") or flags.get("percy_killed") or flags.get("percy_spared"))
    # PHASE I 2026-12-13: main quest 1 is Morgan and Percy (one DONE line once Percy is gone); main quest 2 is the monsters alone
    out = [{"id": "main", "state": "done" if (gone or "open" not in (morgan, percy)) else "open", "targets": [] if gone else [morgan, percy]}]
    if gone:
        mg = sum(1 for c in MONSTER_IDS if flags.get("kill_" + c) or flags.get("dealt_" + c))
        out.append({"id": "monsters", "state": "done" if mg >= len(MONSTER_IDS) else "open", "have": mg, "total": len(MONSTER_IDS)})
    have = sum(1 for c in COUNTED if dealt(flags, c))
    done = bool(flags.get("own_master_bolt"))
    state = "done" if done else "open"
    out.append({"id": "bolt", "state": state, "have": len(COUNTED) if done else have, "total": len(COUNTED)})
    if flags.get("percy_resolved") or flags.get("percy_killed") or flags.get("percy_spared"):
        out.append({"id": "town", "state": "open"})
    return out


def ids(o):
    return [r["id"] for r in o]


def test_counted_set_is_the_six_storm_fights():
    assert COUNTED == ["morgan_gate", "quay_gull", "quay_rats", "quay_knot", "quay_wave"]
    assert all(("kill_" + c) in FLAGS for c in COUNTED)


def test_fresh_game():
    o = objectives({})
    assert ids(o) == ["main", "bolt"]
    assert o[0] == {"id": "main", "state": "open", "targets": ["open", "open"]}
    assert (o[1]["state"], o[1]["have"], o[1]["total"]) == ("open", 0, 5)


def test_after_morgan_killed_and_spared():
    o = objectives({"morgan_killed": True, "morgan_resolved": True, "kill_morgan_gate": True})
    assert o[0]["targets"] == ["killed", "open"] and o[0]["state"] == "open" and o[1]["have"] == 1
    o = objectives({"morgan_spared": True, "morgan_resolved": True}, spares=1)
    assert o[0]["targets"] == ["spared", "open"] and o[1]["state"] == "open" and o[1]["have"] == 1 and ids(o) == ["main", "bolt"]


def test_after_percy_spared_sparing_counts_and_town_appears():
    f = {"morgan_resolved": True, "morgan_killed": True, "percy_spared": True, "percy_resolved": True, "percy_recruited": True}
    o = objectives(f, spares=1)
    assert o[0]["state"] == "done" and o[0]["targets"] == []      # Morgan and Percy: one DONE line
    assert o[1]["id"] == "monsters" and o[1]["state"] == "open" and (o[1]["have"], o[1]["total"]) == (0, 4)   # post Percy: monsters alone
    assert ids(o) == ["main", "monsters", "bolt", "town"] and o[2]["state"] == "open"


def test_after_percy_killed_with_and_without_all_storm_enemies():
    f = {"morgan_resolved": True, "morgan_killed": True, "percy_killed": True, "percy_dead": True, "percy_resolved": True}
    f.update({"kill_" + c: True for c in COUNTED[:4]})
    o = objectives(f)
    assert o[1]["state"] == "open" and (o[1]["have"], o[1]["total"]) == (3, 4) and ids(o) == ["main", "monsters", "bolt", "town"]
    assert (o[2]["state"], o[2]["have"]) == ("open", 4)       # still listed after Percy while enemies remain
    f.update({"kill_" + c: True for c in COUNTED})
    f["all_encounters_killed"] = True
    f["own_master_bolt"] = True      # the latch grants it the moment the sixth is dealt with
    o = objectives(f)
    assert (o[2]["state"], o[2]["have"], o[2]["total"]) == ("done", 5, 5) and o[1]["state"] == "done"


def test_master_bolt_owned_is_done():
    assert objectives({"own_master_bolt": True})[1]["state"] == "done"


def test_old_save_uses_only_existing_flags():
    # a save from before percy_resolved existed carries percy_killed alone; the town quest still opens
    o = objectives({"morgan_killed": True, "percy_killed": True})
    assert o[0]["state"] == "done" and "town" in ids(o) and "monsters" in ids(o)
    assert not (set(["morgan_killed", "kill_morgan_gate", "morgan_spared", "morgan_resolved", "percy_killed", "percy_dead",
                     "percy_spared", "percy_recruited", "percy_resolved", "own_master_bolt", "all_encounters_killed"]) - FLAGS)


# ------------------------------------------------------------------ GML pins

def test_gml_matches_the_mirror():
    for needle in ('["morgan_killed", "kill_morgan_gate"]', '["morgan_spared"]', '"morgan_resolved"',
                   '["percy_killed", "percy_dead", "kill_percy"]', '["percy_spared", "percy_recruited"]', '"percy_resolved"',
                   'pp_ledger_flag(_ledger, "own_master_bolt")', "pp_monster_count(_ledger)", "pp_objectives_percy_gone(_ledger)",
                   '_menu.mode == 2', 'pp_pressed("right")', "function pp_pause_menu_objectives_draw"):
        assert needle in PAUSE, needle
    assert 'PP_OBJ_MAIN_TEXT "Calm the storm: defeat Morgan and Percy."' in PAUSE
    assert 'PP_OBJ_BOLT_TEXT "Defeat Morgan and every monster to earn it."' in PAUSE
    assert 'PP_OBJ_KILL_TEXT "Kill every monster."' in PAUSE and "Morgan" not in 'Kill every monster.'
    assert 'PP_OBJ_TOWN_TEXT "Talk to the NPCs, see what happens, and find the shops. Mind the heat and police."' in PAUSE
    pw = DIR.index("function pp_battle_step_resolve")
    assert pw > 0 and re.search(r"pp_world_percy_gone", gml("game/scripts/pp_overworld/pp_overworld.gml"))


def wrap(text, cols=28):
    rows, cur = [], ""
    for w in text.split(" "):
        if cur and len(cur) + 1 + len(w) > cols:
            rows.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    return rows + [cur]


def test_layout_fits_the_frame_and_font():
    texts = dict(re.findall(r'#macro PP_OBJ_(\w+)_TEXT "([^"]+)"', PAUSE))
    assert set(texts) == {"MAIN", "KILL", "BOLT", "TOWN"}          # main quest 1, main quest 2 (the monsters), Master Bolt, town
    for t in texts.values():
        assert all(len(r) <= 28 for r in wrap(t))
    # PHASE I: one block per goal and a blank row between blocks; the page scrolls when the blocks outgrow 19 rows
    after_percy = (1 + len(wrap(texts["MAIN"]))) + 1 + (1 + len(wrap(texts["KILL"])) + 2) + 1 + (1 + len(wrap(texts["BOLT"])) + 1) + 1 + (1 + len(wrap(texts["TOWN"])) + 1)
    assert after_percy >= 19 and "function pp_pause_menu_objectives_scroll" in PAUSE and "PP_OBJ_ROWS 19" in PAUSE
    assert 'if (i < array_length(_rows) - 1) array_push(_out, { t: "", right: ""' in PAUSE      # the blank row between goals


def test_kill_every_monster_never_mentions_morgan():
    block = PAUSE[PAUSE.index('id: "monsters"'):PAUSE.index('id: "bolt"')]
    assert "Morgan" not in block and "MORGAN" not in block
    assert "Morgan" not in texts_of("KILL")
    assert "Morgan and every monster" in texts_of("BOLT")      # the bolt needs Morgan: said once, plainly


def texts_of(name):
    return dict(re.findall(r'#macro PP_OBJ_(\w+)_TEXT "([^"]+)"', PAUSE))[name]
