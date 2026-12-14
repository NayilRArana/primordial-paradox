"""Status effects (lane STATUS, 2026-11-28): the data rows, the item references and the director's hooks agree."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KNOWN_TICKS = {"none", "hp_loss", "hp_gain"}
RULE_FIELDS = {"arena_move_multiplier_percent", "enemy_attack_multiplier_percent", "command_swap_chance_percent",
               "skip_attack", "actions_per_turn"}


def _load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def _status():
    return {r["id"]: r for r in _load("status_effects.json")["status_effects"]}


def _resolve(sid, rows):
    if sid in rows:
        return rows[sid]
    for r in rows.values():
        if sid in r.get("aliases", []):
            return r
    return None


def test_every_row_is_well_formed_and_the_datafiles_mirror_matches():
    rows = _status()
    assert len(rows) >= 8
    for sid, r in rows.items():
        assert r["duration_turns"] >= 1, sid
        assert r["stacking"] == "refresh", sid
        assert r["tick_effect"] in KNOWN_TICKS, sid
        assert r["name"] and r["inflict_line"] or sid in {"regen"}, sid
        if r["tick_effect"] != "none":
            assert r["tick_amount"] > 0 and r.get("tick_line"), sid
        assert any(k in r for k in RULE_FIELDS) or r["tick_effect"] != "none" or sid == "knocked_out", "%s does nothing" % sid
    mirror = json.loads((ROOT / "game" / "datafiles" / "status_effects.json").read_text(encoding="utf-8"))
    assert mirror == _load("status_effects.json")


def test_every_item_status_reference_resolves():
    rows = _status()
    for it in _load("items.json")["items"]:
        for key in ("inflicts", "cures"):
            if key in it:
                row = _resolve(it[key], rows)
                assert row is not None, "%s names unknown status %s" % (it["id"], it[key])
                if key == "inflicts" and it.get("target") == "self" or key == "cures":
                    continue
                assert not row.get("self_only"), "%s aims a self only status at the enemy" % it["id"]


def test_the_director_has_every_hook_the_rules_need():
    src = (ROOT / "game" / "scripts" / "pp_battle_director" / "pp_battle_director.gml").read_text(encoding="utf-8")
    for fn in ("pp_battle_apply_effect", "pp_battle_remove_effect", "pp_battle_tick_effects", "pp_battle_end_round",
               "pp_battle_effect_tag", "pp_battle_high_swap", "pp_battle_commit_action", "pp_battle_effect_mult"):
        assert re.search(r"^function %s\(" % fn, src, re.M), fn
    for field in ("arena_move_multiplier_percent", "enemy_attack_multiplier_percent", "command_swap_chance_percent",
                  "skip_attack", "snow_used", "do_action", "hp_gain", "inflicts_on_hit", "immune_to"):
        assert field in src, "the director never reads %s" % field
    assert chr(0x2014) not in src and chr(0x2013) not in src


def test_every_item_drawback_resolves_and_the_director_reads_it():
    rows = _status()
    seen = 0
    for it in _load("items.json")["items"]:
        if "also_inflicts" in it:
            seen += 1
            assert _resolve(it["also_inflicts"], rows) is not None, it["id"]
            assert it.get("also_target", "self") in ("self", "enemy"), it["id"]
            assert it.get("also_duration_turns", 1) >= 1, it["id"]
    assert seen >= 8
    src = (ROOT / "game" / "scripts" / "pp_battle_director" / "pp_battle_director.gml").read_text(encoding="utf-8")
    for field in ("also_inflicts", "also_target", "also_duration_turns", "_item_turns"):
        assert field in src, field


def test_every_shop_item_exists_and_has_a_usable_kind():
    items = {i["id"]: i for i in _load("items.json")["items"]}
    shop = json.loads((ROOT / "data" / "shop.json").read_text(encoding="utf-8"))
    for s in shop["shops"]:
        for line in s["inventory"]:
            it = items[line["item"]]
            assert it.get("kind", "heal") in ("heal", "cure", "will_heal", "inflict", "attack"), it["id"]
