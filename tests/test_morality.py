"""MORAL 2026-11-30: the consequences of the spare or kill record.

1. Sky Splitter is locked behind pp_all_encounters_killed() and strong enough to matter against Percy.
2. Percy's possessed voice has a variant per kill tier (and a pleading one for a pacifist).
3. Regular enemies grow afraid as kills rise: dialogue variants plus the Frightened and Terrified statuses.
"""
from __future__ import annotations

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return json.load(fh)


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


DIALOGUE = {r["id"]: r for r in load("data", "dialogue", "all.json")["dialogue"]}
ENCOUNTERS = load("data", "encounters", "all.json")["encounters"]
ENEMIES = {e["id"]: e for e in load("data", "enemies", "all.json")["enemies"]}
FLAGS = load("data", "flags.json")["flags"]
POWERS = {p["id"]: p for p in load("data", "powers.json")["powers"]}
DIRECTOR = read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
LEDGER = read("game", "scripts", "pp_ledger", "pp_ledger.gml")

PERCY_BASES = ["quay_percy_intro", "talk_percy", "talk_percy_phase2", "percy_phase2_line",
               "talk_percy_phase3", "percy_phase3_line"]


def lines_of(row):
    if "lines" in row:
        return row["lines"]
    return [ln for page in row["pages"] for ln in page["lines"]]


def counted():
    return [e for e in ENCOUNTERS if not e.get("forced_defeat") and not e.get("unlock_exempt")]


# ---- 1. the unlock -------------------------------------------------------------------------------------------

def test_every_counted_encounter_has_a_kill_flag_and_the_unlock_flag_exists():
    assert counted(), "there is something to kill"
    for e in counted():
        assert "kill_" + e["id"] in FLAGS, e["id"]
    assert "all_encounters_killed" in FLAGS
    # Percy is the fight the power is for, so it cannot be a condition of it; the scripted loss never can be killed.
    assert not any(e["id"] == "percy" for e in counted())
    assert not any(e["id"] == "deck_collapse" for e in counted())
    assert "kill_percy" not in FLAGS


def test_sky_splitter_is_locked_and_hits_percy_hard_but_not_dead():
    power = POWERS["sky_splitter"]
    assert power["unlock_flag"] == "all_encounters_killed"
    assert power["unlock_line"].startswith("* ") and len(power["unlock_line"]) <= 28
    hp = ENEMIES["percy"]["max_hp"]
    assert 0.4 * hp <= power["power"] < hp, "a large share of Percy's hp, never an instant kill"
    assert power["power"] % 1 == 0


def test_unlock_helpers_exist_and_gate_the_power_list():
    for name in ("pp_all_encounters_killed", "pp_all_encounters_killed_latch", "pp_power_unlocked",
                 "pp_encounter_kill_flag", "pp_kill_tier", "pp_morality_dialogue_id"):
        assert re.search(r"function %s\(" % name, LEDGER), name
    assert "pp_monster_gone(global.pp_ledger, _list[i].id)" in LEDGER, "the gate is the monsters, spares of humans never block it"
    member = DIRECTOR[DIRECTOR.index("function pp_battle_member_power"):]
    member = member[:member.index("\n}\n")]
    assert "pp_power_unlocked(_row)" in member
    record = DIRECTOR[DIRECTOR.index("function pp_battle_record"):]
    record = record[:record.index("\n}\n")]
    assert "pp_encounter_kill_flag(_battle.encounter.id)" in record
    assert "pp_all_encounters_killed_latch()" in record
    assert "_battle.unlock_line" in DIRECTOR[DIRECTOR.index("function pp_battle_enter_result"):]


def py_all_killed(counters_spared, kill_flags):
    """A python mirror of pp_all_encounters_killed over the shipped encounter data."""
    if counters_spared > 0:
        return False
    return all(("kill_" + e["id"]) in kill_flags for e in counted())


def test_the_rule_in_a_python_mirror():
    every = {"kill_" + e["id"] for e in counted()}
    assert py_all_killed(0, every)
    assert not py_all_killed(1, every), "one spare anywhere spoils it"
    assert not py_all_killed(0, set(list(every)[1:])), "one missed encounter spoils it"


# ---- 2. Percy ------------------------------------------------------------------------------------------------

def test_percy_has_a_variant_for_every_tier_and_keeps_the_shape():
    for base in PERCY_BASES:
        for suffix in ("__k0", "__k1", "__k2", "__k3"):
            row = DIALOGUE[base + suffix]
            src = DIALOGUE[base]
            assert row.get("speaker") == src.get("speaker")
            assert row.get("portrait") == src.get("portrait")
            # R8: the Percy intro variants now open with the same title page
            # as the base row, so every variant matches the base shape.
            if "pages" in src:
                assert len(lines_of(row)) == len(lines_of(src))
                assert len(row["pages"]) == len(src["pages"])
            else:
                assert len(lines_of(row)) == len(lines_of(src)) if "lines" in src else len(lines_of(row)) == 3
            for ln in lines_of(row):
                assert len(ln) <= 28, (row["id"], ln)
                assert ln.startswith("* "), (row["id"], ln)
            if "pages" in src and base != "quay_percy_intro":
                assert len(row["pages"]) == 1


def test_percy_quoted_speech_stays_all_caps():
    for base in PERCY_BASES[1:]:
        for suffix in ("__k0", "__k1", "__k2", "__k3"):
            for ln in lines_of(DIALOGUE[base + suffix]):
                m = re.search(r'"([^"]+)"', ln)
                if m:
                    assert m.group(1) == m.group(1).upper(), (base + suffix, ln)


# ---- 3. fear -------------------------------------------------------------------------------------------------

def regular_enemies():
    return [e for e in ENEMIES.values() if e.get("route_kind") == "regular" and e["id"] != "morgan"]


def test_every_regular_enemy_has_three_fear_tiers_in_intro_and_talk():
    tiers = ("__k1", "__k2", "__k3")
    intro_ids = {e["intro_dialogue"] for e in ENCOUNTERS if e.get("intro_dialogue", "").startswith("battle_intro")}
    intro_ids.discard("battle_intro_hound") if False else None
    for e in regular_enemies():
        talk = e["talk_dialogue"]
        for t in tiers:
            assert talk + t in DIALOGUE, talk + t
    assert len(intro_ids) >= 8
    for intro in intro_ids:
        for t in tiers:
            assert intro + t in DIALOGUE, intro + t


def test_fear_variants_fit_and_have_no_dashes():
    for rid, row in DIALOGUE.items():
        if re.search(r"__k[0-3]$", rid):
            for ln in lines_of(row):
                assert len(ln) <= 28, (rid, ln)
                assert "\u2014" not in ln and "\u2013" not in ln, (rid, ln)


def test_fear_statuses_and_tiers_are_data_driven():
    status = {s["id"]: s for s in load("data", "status_effects.json")["status_effects"]}
    assert status["frightened"]["enemy_attack_multiplier_percent"] < 100
    assert status["terrified"]["skip_attack"] is True and status["terrified"]["duration_turns"] == 1
    assert load("data", "project.json")["kill_tiers"] == [1, 3, 6]
    assert "immune_to" in ENEMIES["morgan"] and "frightened" in ENEMIES["morgan"]["immune_to"]
    body = DIRECTOR[DIRECTOR.index("function pp_battle_apply_fear"):]
    body = body[:body.index("\n}\n")]
    # R16 (2026-12-04): fear follows police HEAT, not the kill tier. No fear
    # below heat 3, short scaling turns from heat 3 up, terrified at heat 4+.
    assert "_kind != \"regular\"" in body and "pp_police_heat()" in body
    assert "pp_battle_fear_turns(_heat)" in body and "_heat >= 4" in body
    assert "pp_battle_apply_fear(_battle);" in DIRECTOR


def test_variants_are_selected_at_every_dialogue_entry_point():
    assert "pp_morality_dialogue_id(_enemy.talk_dialogue)" in DIRECTOR
    assert "pp_morality_dialogue_id(_row.talk_set)" in DIRECTOR
    assert "pp_morality_dialogue_id(_row.line_id)" in DIRECTOR
    assert "pp_morality_dialogue_id(_battle.encounter.intro_dialogue)" in DIRECTOR
