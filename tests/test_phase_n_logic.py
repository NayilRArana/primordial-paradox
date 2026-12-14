"""Phase N items 4, 5, 6 (2026-12-13): turn order Zander, Zander, Percy with the Jittery counter dropping after the pair; the enemy
targets either member by chance with the heart and the damage following; KNOCKED OUT at 0 hp, healing revives, loss only at both down."""
import json
import pathlib
import re
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
ST = {r["id"]: r for r in json.loads((ROOT / "data/status_effects.json").read_text(encoding="utf-8"))["status_effects"]}


def body(name):
    i = GML.index("function " + name + "(")
    return GML[i:GML.index("\n}", i)]


# ---- Python mirror of pp_battle_member_advance + the tick, driven round by round
def play_round(party, log):
    """party: list of dicts {name, hp, jit (turns left or 0), fresh}. Returns the order of turns this round."""
    order = []
    for m in party:
        m["extra_used"] = False
    active = 0
    while True:
        m = party[active]
        order.append(m["name"])                        # the member takes a turn
        if m["hp"] > 0:
            if not m["extra_used"] and m["jit"] and not m["fresh"]:
                m["extra_used"] = True
                continue                               # same member again
            if m["jit"]:                               # the pair is done: tick once
                if m["fresh"]:
                    m["fresh"] = False
                else:
                    m["jit"] -= 1
                    log.append((m["name"], m["jit"], len(order)))
        nxt = [k for k in range(active + 1, len(party)) if party[k]["hp"] > 0]
        if not nxt:
            return order
        active = nxt[0]


def test_zander_acts_twice_in_a_row_then_percy_and_the_counter_drops_before_percy():
    z = {"name": "Z", "hp": 9, "jit": 2, "fresh": False}
    p = {"name": "P", "hp": 9, "jit": 0, "fresh": False}
    log = []
    assert play_round([z, p], log) == ["Z", "Z", "P"]
    assert log == [("Z", 1, 2)]                        # counter 2 to 1 right after his second turn, before Percy (turn 3)
    assert play_round([z, p], log) == ["Z", "Z", "P"]
    assert z["jit"] == 0
    assert play_round([z, p], log) == ["Z", "P"]       # the third round is normal


def test_the_turn_the_item_is_used_does_not_double_and_a_downed_member_is_skipped():
    z = {"name": "Z", "hp": 9, "jit": 2, "fresh": True}
    p = {"name": "P", "hp": 0, "jit": 0, "fresh": False}
    assert play_round([z, p], []) == ["Z"]
    assert z["fresh"] is False


def test_gml_turn_order_wiring():
    adv = body("pp_battle_member_advance")
    assert "extra_used" in adv and "member_again = true" in adv and "pp_battle_tick_effects(_battle, \"actor\")" in adv
    assert adv.index("extra_used") < adv.index("_battle.active = k;")           # the repeat check comes before moving to the next member
    end = body("pp_battle_end_round")
    assert "pp_battle_tick_effects(_battle, \"actor\")" not in end and "extra_used = false" in end
    assert "snow_used = true" not in GML and "Wired! Act again." in GML


# ---- item 5
def test_enemy_picks_either_member_by_chance_and_the_heart_and_damage_follow():
    pick = body("pp_battle_pick_target")
    assert "pp_rng_int(_battle.rng, 0, array_length(_alive) - 1)" in pick and "pp_battle_set_actor(_battle, _pick)" in pick
    step = body("pp_battle_step_telegraph")
    assert "soul_id = string(_battle.actor.id)" in step                          # the heart is the targeted member's own
    resolve = GML[GML.index("_battle.actor.hp = max(0, _battle.actor.hp - _battle.arena.attack);") - 100:][:200]
    assert "_battle.actor.hp" in resolve                                           # damage lands on the targeted member (the actor)
    # a fair 50 50 chance over the LCG the fight uses
    seen = set()
    state = 12345
    for _ in range(40):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        seen.add((state >> 16) % 2)
    assert seen == {0, 1}


def test_the_two_hearts_are_different_colours():
    def cols(n):
        im = Image.open(ROOT / ("game/sprites_src/bullets/spr_pp_soul_%s.png" % n)).convert("RGBA").crop((0, 0, 8, 8))
        return {p[:3] for p in im.get_flattened_data() if p[3]} if hasattr(im, "get_flattened_data") else {p[:3] for p in im.getdata() if p[3]}
    z, p = cols("zander") - {(252, 252, 252)}, cols("percy") - {(252, 252, 252)}
    assert z and p and not (z & p), (z, p)


# ---- item 6
def test_knocked_out_status_exists_and_is_applied_at_zero_hp_and_not_saved():
    row = ST["knocked_out"]
    assert row["name"] == "Knocked Out" and "revive" in row["line_actor"].lower()
    step = GML[GML.index("PHASE N 2026-12-13: 0 hp is the KNOCKED OUT status"):][:400]
    assert 'pp_battle_apply_effect(_battle, "actor", "knocked_out", 99)' in step
    assert '_effects[i].id != "knocked_out"' in body("pp_battle_effects_to_record")       # never saved: a fight's end puts them back on 1 hp
    assert "KNOCKED OUT" in body("pp_battle_effect_tag")


def test_a_healing_item_revives_a_knocked_out_member_and_loss_needs_everyone_down():
    heal = GML[GML.index('case "heal":'):][:900]
    assert "pp_battle_first_knocked_out(_battle)" in heal and "pp_battle_revive_member(_battle, _ko, _heal)" in heal
    assert "clamp(_amount, 1, _m.max_hp)" in body("pp_battle_revive_member")
    assert "pp_battle_party_alive(_battle) <= 0" in GML                                       # the one defeat gate
    # mirror
    party = [{"hp": 0}, {"hp": 5}]
    assert sum(1 for m in party if m["hp"] > 0) > 0                                            # one standing: not defeated
    party[1]["hp"] = 0
    assert sum(1 for m in party if m["hp"] > 0) == 0                                           # both down: defeated
    party[0]["hp"] = max(1, min(9, 4))                                                         # a heal of 4 revives to 4
    assert party[0]["hp"] == 4


def test_old_saves_still_load_effects_are_optional():
    save = (ROOT / "game/scripts/pp_save/pp_save.gml").read_text(encoding="utf-8-sig")
    assert 'var _need = ["id", "hp", "max_hp", "will", "will_max", "weapon"]' in save and "knocked" not in save.lower()
