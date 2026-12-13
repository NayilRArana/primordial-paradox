"""Round 2 (2026-12-02) regression tests. Source and data tests in the repo's usual style:
read the GML and data the game loads and assert the round 2 shape, so a revert fails.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gml(rel):
    return (ROOT / rel).read_text(errors="ignore")


def data(rel):
    return json.loads((ROOT / rel).read_text())


def test_hero_is_zander_not_aeson():
    hero = data("data/characters/party.json")["characters"][0]
    assert hero["name"] == "Zander"
    assert "Aeson" not in gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")


def test_police_immune_to_terrified():
    for e in data("data/enemies/all.json")["enemies"]:
        if e["id"].startswith("police_"):
            assert "terrified" in (e.get("immune_to") or []), e["id"]
    src = gml("game/scripts/pp_battle_director/pp_battle_director.gml")
    assert 'string_pos("police_", string(_battle.enemy.id)) == 1' in src


def test_equip_sharing_and_trident_pass():
    items = {i["id"]: i for i in data("data/items.json")["items"]}
    assert items["dads_good_knife"]["wielders"] == ["zander"]  # 2026-12-12: dad's good knife is Zander's alone
    assert items["percys_flintlock"]["wielders"] == ["zander", "percy"]
    assert items["trident"]["wielder"] == "percy"
    assert items["trident"]["pass_on_death_to"] == "zander"
    assert items["master_bolt"]["wielder"] == "zander"
    assert items["master_bolt"]["own_flag"] == "own_master_bolt"
    assert "own_kill_tier" not in items["master_bolt"]
    src = gml("game/scripts/pp_battle_director/pp_battle_director.gml")
    assert "function pp_equip_wields" in src
    assert "own_master_bolt" in src and "bolt_granted" in src
    flags = data("data/flags.json")["flags"]
    for f in ("own_master_bolt", "percy_dead", "fight_ask_yes", "percy_healed_mystery"):
        assert f in flags, f


def test_gun_on_recruit():
    scenes = {s["id"]: s for s in data("data/scenes/all.json")["scenes"]}
    cmds = [(c["cmd"], c.get("name")) for c in scenes["quay_percy_spare"]["commands"]]
    assert ("setflag", "percy_recruited") in cmds
    assert ("setflag", "own_percys_flintlock") in cmds


def test_shop_sell():
    src = gml("game/scripts/pp_shop/pp_shop.gml")
    assert "function pp_shop_sell(" in src
    assert "function pp_shop_sell_list(" in src
    assert "_s.mode == 1" in src and "pp_pressed(\"left\")" in src
    shop = data("data/shop.json")
    assert all(s.get("sell_rate_percent") == 50 for s in shop["shops"])


def test_battle_text_waits_for_confirm():
    src = gml("game/scripts/pp_battle_text/pp_battle_text.gml")
    assert 'pp_text_reveal_begin(_units, "", false)' in src


def test_pause_help_uses_words_not_lr():
    src = gml("game/scripts/pp_pause_menu/pp_pause_menu.gml")
    assert "L/R" not in src
    assert "LEFT/RIGHT" in src
    assert "HEAT " in src and "MERCY " in src
    assert "function pp_pause_menu_mercy_text" in src


def test_police_reset_and_separation():
    src = gml("game/scripts/pp_police/pp_police.gml")
    assert "_world.police[i].px = _world.police[i].hx * PP_TILE" in src
    assert "pp_world_boxes_overlap(pp_world_feet_box(_hero.px, _hero.py)" in src
    assert "_world.trigger_lock <= 0" not in src.split("function pp_police_step")[1].split("function ")[0] \
        or "trigger_lock" not in src.split("function pp_police_step")[1].split("function ")[0]
    heat = data("data/project.json")["heat"]
    assert heat["touch_grace_steps"] == 90 and heat["entry_grace_steps"] == 120


def test_overworld_hud_shows_heat_and_mercy_always():
    src = gml("game/scripts/pp_police/pp_police.gml")
    hud = src.split("function pp_police_hud_draw")[1]
    assert "if (_heat <= 0) return" not in hud
    assert "MERCY " in hud


def test_fight_ask():
    src = gml("game/scripts/pp_overworld/pp_overworld.gml")
    assert "function pp_overworld_fight_ask" in src
    assert "function pp_overworld_actor_encounter" in src
    assert "fight_ask_yes" in src
    dlg = data("data/dialogue/all.json")
    rows = dlg if isinstance(dlg, list) else dlg.get("dialogue", [])
    by = {r["id"]: r for r in rows}
    assert "fight_ask" in by and "fight_ask_yes_line" in by and "fight_ask_no_line" in by
    labels = [c["label"] for c in by["fight_ask"]["choices"]]
    assert labels == ["YES", "NO"]
    # Morgan and Percy never ask
    enc_fn = src.split("function pp_overworld_actor_encounter")[1].split("function ")[0]
    assert '"morgan"' in enc_fn and '"percy"' in enc_fn


def test_door_and_pedestrian_blocking():
    src = gml("game/scripts/pp_overworld/pp_overworld.gml")
    blocked = src.split("function pp_world_blocked")[1].split("function ")[0]
    assert "pp_trigger_is_touch" in blocked and "pedestrian" in blocked


def test_mercy_nhs_and_storm_spare():
    src = gml("game/scripts/pp_overworld/pp_overworld.gml")
    assert "function pp_overworld_spare_effect" in src
    assert "mercy_nhs" in src and "999999" in src and "percy_healed_mystery" in src
    dlg = data("data/dialogue/all.json")
    rows = dlg if isinstance(dlg, list) else dlg.get("dialogue", [])
    assert "mercy_nhs" in {r["id"] for r in rows}
    src2 = gml("game/scripts/pp_battle_director/pp_battle_director.gml")
    assert "damage_done" in src2 and "pp_battle_damage_done" in src2


def test_every_enemy_has_a_reward():
    # R19 ships drops on every enemy (drops rows of id plus chance_percent) alongside rewards. The engine reward
    # field is rewards (schema enemies.schema.json); both must be present, and each drop names a shipped item
    # with a chance in the 1 to 100 band.
    items = {i["id"] for i in data("data/items.json")["items"]}
    for e in data("data/enemies/all.json")["enemies"]:
        rewards = e.get("rewards") or []
        assert rewards and rewards[0].get("kind") in ("item", "power", "health"), e["id"]
        drops = e.get("drops") or []
        assert drops, e["id"]
        for drop in drops:
            assert drop.get("id") in items, (e["id"], drop)
            chance = drop.get("chance_percent")
            assert isinstance(chance, (int, float)) and 1 <= chance <= 100, (e["id"], drop)


def test_faster_transition():
    cfg = gml("game/scripts/pp_config/pp_config.gml")
    assert "#macro PP_INTRO_FLASH_STEPS 12" in cfg
    assert "#macro PP_FRAME_SLIDE_STEPS 6" in cfg
    assert "#macro PP_BATTLE_HOLD_STEPS 15" in gml("game/scripts/pp_overworld/pp_overworld.gml")


def test_brothers_and_dad_and_horizon():
    dlg = data("data/dialogue/all.json")
    rows = dlg if isinstance(dlg, list) else dlg.get("dialogue", [])
    by = {r["id"]: r for r in rows}
    for rid in ("c_quay_zander", "c_quay_look"):
        assert "Konrad" not in json.dumps(by[rid]), rid
        assert "Dad" in json.dumps(by[rid]), rid
    assert "brother" in json.dumps(by["quay_percy_pre"]).lower()
    assert "Dad" in json.dumps(by["quay_percy_after_spare"])
    assert "quay_arrival_horizon" in by
    scenes = {s["id"]: s for s in data("data/scenes/all.json")["scenes"]}
    cmds = scenes["quay_arrival"]["commands"]
    assert {"cmd": "say", "id": "quay_arrival_horizon"} in cmds


def test_boss_title_and_gun_pattern():
    dlg = data("data/dialogue/all.json")
    rows = dlg if isinstance(dlg, list) else dlg.get("dialogue", [])
    by = {r["id"]: r for r in rows}
    # Bug fix 2026-12-12: the banner draws the title, so the dialogue must not say it a second time.
    assert "PERCY SKYE" not in json.dumps(by["quay_percy_intro"])
    assert "Reincarnation of Poseidon" not in json.dumps(by["quay_percy_intro"])
    pats = {p["id"] for p in data("data/patterns/all.json")["patterns"]}
    assert "percy_gun_volley" in pats
    percy = next(e for e in data("data/enemies/all.json")["enemies"] if e["id"] == "percy")
    assert "percy_gun_volley" in percy["patterns"]


def test_morgan_transform_and_rum_cutlass():
    dlg = data("data/dialogue/all.json")
    rows = dlg if isinstance(dlg, list) else dlg.get("dialogue", [])
    by = {r["id"]: r for r in rows}
    blob = json.dumps(by["morgan_phase2_line"]).lower()
    assert "what am i even witnessing" in blob
    morgan = next(e for e in data("data/enemies/all.json")["enemies"] if e["id"] == "morgan")
    pats = set(morgan["patterns"]) | {morgan["phases"][0]["pattern_id"]}
    assert "rum_bottle_lob" in pats and "cutlass_sweep" in pats


def test_clipboard_gags_replaced():
    dlg = data("data/dialogue/all.json")
    rows = dlg if isinstance(dlg, list) else dlg.get("dialogue", [])
    blob = json.dumps(rows).lower()
    assert "clipboard is bone dry" not in blob and "clipboard slips away" not in blob


def test_dealer_and_ped_looks():
    maps = {m["id"]: m for m in data("data/maps/all.json")["maps"]}
    quay = maps["southampton_town_quay"]
    dealer = next(a for a in quay["actors"] if a.get("kind") == "dealer")
    assert dealer["id"] == "bloke_bins" and dealer["x"] == 41 and dealer["y"] == 18
    assert "look" not in dealer, "actor look is not in maps.schema.json and the engine hardcodes dealer frame 7"
    assert "_frame = 7" in gml("game/scripts/pp_overworld/pp_overworld.gml")
    looks = [t["look"] for t in quay["triggers"] if t.get("marker_kind") == "pedestrian"]
    assert len(looks) == 8 and len(set(looks)) == 8 and all(8 <= v <= 15 for v in looks)
    # map sizes unchanged
    assert quay["width"] == 48 and quay["height"] == 45
    assert len(quay["tiles"]) == 45 and len(quay["tiles"][0]) == 48
