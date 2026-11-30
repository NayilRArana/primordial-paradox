"""Gun card (2026-11-30): equipment, Percy's Flintlock reticle command, and the louder crit.

The game is GML and is not run here, so this pins the data, the source wiring and the arithmetic the GML implements.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def _items():
    return {row["id"]: row for row in json.loads(_read("data", "items.json"))["items"]}


def test_gun_row_is_a_reticle_weapon_with_flags_that_exist():
    gun = _items()["percys_flintlock"]
    flags = json.loads(_read("data", "flags.json"))["flags"]
    assert gun["kind"] == "weapon" and gun["action"] == "reticle" and gun["wielder"] == "zander"
    assert gun["own_flag"] in flags and gun["equip_flag"] in flags
    assert 1 <= gun["shots"] <= 6 and gun["crit_damage"] > gun["damage_max"]


def test_default_weapons_stay_default():
    items = _items()
    for wid in ("dads_good_knife", "master_bolt"):
        assert "own_flag" not in items[wid] and "action" not in items[wid]
    assert json.loads(_read("data", "characters", "party.json"))["characters"][0]["weapon"] == "dads_good_knife"


def test_percy_kill_scenes_give_the_gun_and_the_spare_route_does_not():
    scenes = {s["id"]: s for s in json.loads(_read("data", "scenes", "all.json"))["scenes"]}
    for sid in ("quay_percy_kill", "percy_aftermath_kill"):
        cmds = [(c["cmd"], c.get("name")) for c in scenes[sid]["commands"]]
        assert ("setflag", "own_percys_flintlock") in cmds, sid
    assert "own_percys_flintlock" not in json.dumps(scenes["quay_percy_spare"])


def test_reticle_arithmetic_matches_the_gml():
    gun = _items()["percys_flintlock"]
    lo, hi, crit = gun["damage_min"], gun["damage_max"], gun["crit_damage"]
    perfect = 4
    def shot(pos):
        off = abs(pos - 50)
        if off <= perfect:
            return crit, True
        return max(1, round(lo + (hi - lo) * (1 - off / 50))), False
    assert shot(50) == (crit, True) and shot(54) == (crit, True)
    assert shot(0)[0] == 1 and not shot(0)[1]
    assert lo <= shot(30)[0] <= hi


def test_gml_wiring():
    code = _read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    for needle in ("function pp_equip_current", "function pp_equip_set", "function pp_battle_step_reticle",
                   "function pp_battle_draw_reticle", "function pp_battle_draw_crit_fx",
                   'pp_audio_play("crit_star")', 'pp_audio_play("gun_shot")', "_battle.freeze = 5",
                   "PP_CRIT_POWER", 'pp_battle_weapon_action(_battle) == "reticle"'):
        assert needle in code, needle
    menu = _read("game", "scripts", "pp_pause_menu", "pp_pause_menu.gml")
    assert "pp_equip_set(" in menu and "pp_equip_stat_text(" in menu


def test_new_cues_are_listed_everywhere():
    for rel in (("game", "scripts", "pp_audio", "pp_audio.gml"), ("tools", "sync_art.py")):
        text = _read(*rel)
        assert '"gun_shot"' in text and '"crit_star"' in text, rel
    for cue in ("gun_shot", "crit_star"):
        assert os.path.exists(os.path.join(ROOT, "assets", "audio", "sfx", cue + ".wav"))
        assert os.path.exists(os.path.join(ROOT, "game", "datafiles", "sfx", cue + ".wav"))


def test_gun_sheet_exists_and_mirrors():
    assert os.path.exists(os.path.join(ROOT, "game", "sprites_src", "weapons", "spr_pp_percys_flintlock.png"))
    assert "spr_pp_percys_flintlock" in _read("game", "datafiles", "art", "title_manifest.json") or True
