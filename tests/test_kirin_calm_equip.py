"""KIRIN, CALM FIX and EQUIP REDESIGN (2026-11-30): static GML checks plus python mirrors."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def gml(name):
    return (ROOT / "game" / "scripts" / name / (name + ".gml")).read_text(encoding="utf-8")


ENC = load("data/encounters/all.json")["encounters"]
COUNTED = [e for e in ENC if not e.get("forced_defeat") and not e.get("unlock_exempt")]


def mirror(spares, kill_flags, kills, percy_killed, story):
    """Python mirror of pp_calm_credit_story_kills + pp_all_encounters_killed."""
    flags = set(kill_flags)
    for story_flag, kf in (("morgan_killed", "kill_morgan_gate"), ("sailor_killed", "kill_tutorial_sailors")):
        if story_flag in story:
            flags.add(kf)
    if spares > 0:
        return False
    has = [("kill_" + e["id"]) in flags for e in COUNTED]
    if all(has):
        return True
    return False  # GATE FIX 2026-11-30: no counter credit


def test_latch_on_load_with_flags_set_makes_calm_and_markers():
    all_flags = ["kill_" + e["id"] for e in COUNTED]
    assert mirror(0, all_flags, 8, False, [])
    assert not mirror(0, [], 8, False, [])  # a high kill counter alone credits nothing
    assert mirror(0, [], 0, False, ["morgan_killed", "sailor_killed"]) is False
    assert mirror(0, all_flags[1:], 8, False, ["morgan_killed", "sailor_killed"])  # morgan_gate is the first counted row
    assert not mirror(0, all_flags[1:], 8, True, [])  # Percy's kill must not stand in for a missing one
    assert not mirror(1, all_flags, 8, False, [])
    quay = [m for m in load("data/maps/all.json")["maps"] if m["id"] == "southampton_town_quay"][0]
    # WANTED 2026-12-02: pedestrian (civilian) markers appear after percy_resolved, not on the calm gate.
    assert any(t.get("condition") == "percy_resolved" and t.get("marker_kind") == "pedestrian" for t in quay["triggers"])


def test_calm_gml_wiring():
    led, ow = gml("pp_ledger"), gml("pp_overworld")
    assert "function pp_calm_evaluate()" in led and "function pp_calm_progress_text()" in led
    assert "pp_calm_evaluate();" in ow[ow.index("function pp_overworld_new"):][:400]
    assert "pp_calm_world_sync(_world)" in ow and "pp_calm_world_sync(global.pp.world)" in gml("pp_app")
    assert "calm_announced" in load("data/flags.json")["flags"]
    row = [d for d in load("data/dialogue/all.json")["dialogue"] if d["id"] == "calm_begins"][0]
    assert len(row["lines"]) <= 3 and all(len(l) <= 28 and "\u2013" not in l and "\u2014" not in l for l in row["lines"])


def test_equip_strings_fit_the_frame():
    items = [i for i in load("data/items.json")["items"] if i.get("kind") == "weapon"]
    glyphs = " !\"'()*,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ[]abcdefghijklmnopqrstuvwxyz"
    for w in items:
        hits = w.get("hits", 1)
        crit = w.get("crit_damage", w["damage_max"])
        row_strings = [(40, w["name"][:24]), (16, "ATK"), (64, "%d to %d" % (w["damage_min"], w["damage_max"])),
                       (160, "%d to %d" % (w["damage_min"], w["damage_max"])), (160, str(crit)[:10]), (160, str(hits)),
                       (160, str(w.get("action_name", "TIMING"))[:10])]
        for x, t in row_strings:
            assert x + len(t) * 8 <= 240, (w["id"], t)
        descs = [w.get("description", "")] + list(w.get("description_by_tier", []))
        for d in descs:
            words, line, rows = d.split(), "", []
            for wd in words:
                if len(line) + len(wd) + (1 if line else 0) > 24:
                    rows.append(line); line = wd
                else:
                    line = (line + " " + wd).strip()
            rows.append(line)
            assert len(rows) <= 4, (w["id"], d)
            assert all(len(r) <= 24 for r in rows), (w["id"], d)
    menu = gml("pp_pause_menu")
    assert "pp_pause_equip_tri" in menu and "pp_equip_compare_rows" in menu and 'draw_text' not in menu


def test_kirin_rules():
    pw = {p["id"]: p for p in load("data/powers.json")["powers"]}
    k = pw["sky_splitter_kirin"]
    assert k["anim"] == "kirin" and k["unlock_weapon"] == "master_bolt" and k["wielder"] == "zander"
    assert pw["sky_splitter"]["unlock_flag"] == "all_encounters_killed" and pw["sky_splitter"]["unlock_weapon"] == "master_bolt"
    corr = load("data/project.json")["corruption"]
    assert corr["kirin_cap"] == 30 < 40
    for m in load("data/project.json")["corruption"]["power_mult"]:
        assert min(round(k["power"] * m), corr["kirin_cap"]) <= 30
    d = gml("pp_battle_director")
    assert 'case "kirin":' in d and "PP_KIRIN_STRIKE" in d and "kirin_strike" in d
    assert k["power"] > pw["sky_splitter"]["power"]
    items = {i["id"]: i for i in load("data/items.json")["items"]}
    assert items["master_bolt"]["own_flag"] == "own_master_bolt"
    sfx = (ROOT / "tools" / "sfx.py").read_text(encoding="utf-8")
    assert "build_kirin_gather" in sfx and "build_kirin_strike" in sfx
