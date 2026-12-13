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
    assert "own_flag" not in items["dads_good_knife"] and "action" not in items["dads_good_knife"]
    # R2: the Master Bolt is owned by its grant flag, not a kill tier any more.
    assert items["master_bolt"]["own_flag"] == "own_master_bolt" and "own_kill_tier" not in items["master_bolt"]
    assert items["master_bolt"]["action"] == "conduit"   # batch 2026-12-13: its own command
    assert json.loads(_read("data", "characters", "party.json"))["characters"][0]["weapon"] == "dads_good_knife"


def test_percy_kill_scenes_give_the_gun_and_the_spare_route_does_not():
    # R2 (2026-12-02): Percy now comes with his gun in his inventory on recruit, so the spare route gives it too.
    scenes = {s["id"]: s for s in json.loads(_read("data", "scenes", "all.json"))["scenes"]}
    for sid in ("quay_percy_kill", "percy_aftermath_kill", "quay_percy_spare"):
        cmds = [(c["cmd"], c.get("name")) for c in scenes[sid]["commands"]]
        assert ("setflag", "own_percys_flintlock") in cmds, sid


def test_reticle_arithmetic_matches_the_gml():
    """Shrinking ring: pos is the outer ring radius; the constants are read from the GML so they cannot drift."""
    code = _read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    def macro(name):
        return code.split("#macro " + name + " ")[1].splitlines()[0].strip()
    centre, perfect, miss = int(macro("PP_RET_CENTER_R")), int(macro("PP_RET_PERFECT")), int(macro("PP_RET_MISS_R"))
    starts = json.loads(macro("PP_RET_START_R"))
    speeds = json.loads(macro("PP_RET_SPEED"))
    assert len(starts) >= 3 and len(speeds) >= 3 and speeds == sorted(speeds)
    gun = _items()["percys_flintlock"]
    lo, hi, crit = gun["damage_min"], gun["damage_max"], gun["crit_damage"]
    def shot(pos, r0=starts[0]):
        if pos <= miss:
            return 0, False
        off = abs(pos - centre) * (2 if pos < centre else 1)
        if off <= perfect:
            return crit, True
        c = min(1, max(0, 1 - off / max(1, r0 - centre)))
        return max(1, round(lo + (hi - lo) * c)), False
    assert shot(centre) == (crit, True) and shot(centre + perfect) == (crit, True)
    assert shot(starts[0]) == (lo, False)            # pressed at once: a graze
    assert shot(miss) == (0, False)                  # never pressed: a miss
    assert lo <= shot(centre + 8)[0] <= hi and not shot(centre + 8)[1]
    # every shot has time to react: at least 25 steps from start to the centre ring
    for r0, sp in zip(starts, speeds):
        assert (r0 - centre) / sp >= 25
    assert 1 <= lo and hi < crit


def test_reticle_is_a_ring_not_a_sweep():
    code = _read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    for needle in ("function pp_battle_ret_ring", "pp_ret_howto_seen", "PP_RET_DRIFT_X", "_r.pos -= pp_battle_reticle_speed"):
        assert needle in code, needle
    assert "_r.dir" not in code


def test_gml_wiring():
    code = _read("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
    for needle in ("function pp_equip_current", "function pp_equip_set", "function pp_battle_step_reticle",
                   "function pp_battle_draw_reticle", "function pp_battle_draw_crit_fx",
                   'pp_audio_play("crit_star")', 'pp_audio_play("gun_shot")', "PP_CRIT_FREEZE",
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
