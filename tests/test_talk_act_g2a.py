#!/usr/bin/env python3
"""Pins for team G2A (2026-12-17): ACT label, act data door, mercy out of 100, Morgan transition.

Reads GML source and JSON data only (the project's own harness shape); opens no window.
Run: python -m pytest tests/test_talk_act_g2a.py -q
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMANDS = "game/scripts/pp_battle_commands/pp_battle_commands.gml"
ACT = "game/scripts/pp_battle_act/pp_battle_act.gml"
TEXT = "game/scripts/pp_battle_text/pp_battle_text.gml"
DIRECTOR = "game/scripts/pp_battle_director/pp_battle_director.gml"
LIVE = "game/scripts/pp_talk_live/pp_talk_live.gml"


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def src(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def scale(value, old_max):
    v = round(value / old_max * 100) if old_max else value
    return max(-100, min(100, v))


def old_max(enc, enemy):
    talk = enc.get("talk") or {}
    if talk.get("mercy_to_spare"):
        return talk["mercy_to_spare"]
    if isinstance(enc.get("talk_mercy"), dict):
        return 100
    if enemy and enemy.get("trust_to_spare"):
        return max(20, enemy["trust_to_spare"] * 20)
    return 60


def test_act_label_present_and_no_talk_label():
    t = src(COMMANDS)
    assert 'label: "ACT"' in t
    assert 'label: "TALK"' not in t
    assert "MORE TALKS" not in src("data/enemies/all.json")


def test_mercy_max_100_everywhere_in_code():
    assert "function pp_act_mercy_max() { return 100; }" in src(ACT)
    d = src(DIRECTOR)
    assert "var _mercy_max = max(1, pp_act_mercy_max());" in d
    assert d.count("pp_act_mercy_max()") >= 3  # hud state plus both plates
    assert "trust_to_spare * 20" not in d.split("pp_battle_draw_plate_b")[1].split("function")[0]
    assert "clamp(_before + _delta, 0, pp_act_mercy_max())" in src(LIVE)


def test_scaled_grants_in_range_for_all_encounters():
    enemies = {e["id"]: e for e in load("data/enemies/all.json")["enemies"]}
    for enc in load("data/encounters/all.json")["encounters"]:
        enemy = enemies.get((enc.get("enemies") or [""])[0])
        om = old_max(enc, enemy)
        grants = []
        talk = enc.get("talk") or {}
        if "mercy_per_option" in talk:
            grants.append(talk["mercy_per_option"])
        if "mercy_to_spare" in talk:
            grants.append(talk["mercy_to_spare"])
            assert scale(talk["mercy_to_spare"], om) == 100, enc["id"]
        for v in (enc.get("talk_mercy") or {}).values():
            grants.append(v)
        for g in grants:
            s = scale(g, om)
            assert -100 <= s <= 100, (enc["id"], g, s)
    assert scale(20, 60) == 33 and scale(5, 60) == 8 and scale(-10, 60) == -17
    assert scale(50, 100) == 50 and scale(35, 100) == 35


def test_sample_act_file_matches_contract_and_filters():
    doc = load("data/encounters/act/deck_hound.json")
    assert doc["enemy_id"] == "deck_hound" and doc["mercy_max"] == 100
    for a in doc["acts"]:
        assert set(a) >= {"id", "label", "actor", "kind", "player_text", "enemy_reply", "mercy", "flags"}
        assert a["kind"] in ("action", "talk")
        assert -100 <= a["mercy"] <= 100
        assert a["enemy_reply"]
    for actor in ("zander", "percy", "hadrian", "konrad"):
        got = [a for a in doc["acts"] if a["actor"] in (actor, "any")]
        assert got and all(a["actor"] in (actor, "any") for a in got)
    zander_ids = {a["id"] for a in doc["acts"] if a["actor"] in ("zander", "any")}
    assert "zander_ask_kindly" in zander_ids
    assert "percy_naval_salute" not in zander_ids
    t = src(ACT)
    assert "encounters/act/" in t and '"Type..."' in t
    assert 'asset_get_index("scr_act_freetype_open")' in t
    assert "_who != \"any\" && _who != _actor" in t


def test_morgan_trigger_at_half_hp_and_half_mercy():
    enemy = next(e for e in load("data/enemies/all.json")["enemies"] if e["id"] == "morgan")
    row = enemy["phases"][0]
    assert row["hp_at_or_below"] == 50 and row["mercy_at_or_above"] == 50
    assert row["sprite"] == "morgan_pirate_big" and row["transition_steps"] > 0
    assert row["quip"] and row["quip"].count("\n") == 0 and len(row["quip"].strip('* "')) <= 28
    assert row["pattern_id"] == "morgan_cutlass_lanes"
    d = src(DIRECTOR)
    assert "mercy_at_or_above" in d and "_hp_hit || _mercy_hit" in d
    assert "phase_pending_sprite" in d and "phase_flash_steps" in d and "phase_quip" in d
    # exactly once: the counter increments before the crossing applies, and the sprite lands
    # only from the pending slot, cleared as it lands.
    sync = d.split("function pp_battle_enemy_phase_sync")[1].split("function ")[0]
    assert sync.index("_battle.enemy_phase += 1") < sync.index("phase_pending_sprite =")
    after = d.split("function pp_battle_after_message")[1].split("function ")[0]
    assert "_battle.enemy_battle_sprite = _battle.phase_pending_sprite" in after
    assert "_battle.phase_pending_sprite = \"\"" in after


def test_act_panel_wiring():
    t = src(TEXT)
    assert "_battle.talk_options = pp_act_options(_battle);" in t
    assert "pp_act_freetype_open_call(pp_talk_enemy_id(_battle), pp_act_actor_id(_battle))" in t
    assert "pp_battle_enemy_phase_sync(_battle)" in t
    assert 'PP_ACT_PROMPT "WHAT DO YOU DO?"' in t


if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("PASS", name)
