"""Phase K 2026-12-13: Jittery lasts the NEXT two turns (the turn that uses the item is spent), a defeated officer rolls its drop
once on its own stream, and every weapon crit reaches the one shared flash and jingle."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8").replace("\r\n", "\n")
ST = {r["id"]: r for r in json.loads((ROOT / "data/status_effects.json").read_text(encoding="utf-8"))["status_effects"]}
ITEMS = {r["id"]: r for r in json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))["items"]}
ENEMIES = {r["id"]: r for r in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}


def body(name):
    i = GML.index("function %s(" % name)
    j = GML.index("\n}\n", i)
    return GML[i:j]


# ---- item 2: the turn sequence, a Python mirror of pp_status_end_of_turn and the double action rule ----

def end_of_turn(turns_left, fresh):
    if fresh:
        return dict(ticks=False, turns_left=turns_left, expired=False, extra_action=False)
    left = turns_left - 1
    return dict(ticks=True, turns_left=left, expired=left <= 0, extra_action=True)


def play(turns, use_on):
    """Return, per turn, how many actions the side gets (1 or 2), for an item used on turn `use_on` (1 based)."""
    eff = None
    seq = []
    hp_lost = []
    for t in range(1, turns + 1):
        # the double action is decided while the turn runs: a fresh effect does not count yet
        actions = 2 if (eff and not eff["fresh"]) else 1
        if t == use_on:
            eff = dict(turns_left=ST["jittery"]["duration_turns"], fresh=True)
            actions = 1
        seq.append(actions)
        lost = 0
        if eff:
            r = end_of_turn(eff["turns_left"], eff["fresh"])
            if r["ticks"]:
                lost = ST["jittery"]["tick_amount"]
            eff["fresh"] = False
            eff["turns_left"] = r["turns_left"]
            if r["expired"]:
                eff = None
        hp_lost.append(lost)
    return seq, hp_lost


def test_jittery_turn_sequence_use_double_double_normal():
    seq, hp = play(5, use_on=1)
    assert seq == [1, 2, 2, 1, 1], seq           # use turn, turn 2 double, turn 3 double, turn 4 normal
    assert hp == [0, 2, 2, 0, 0], hp             # no dip on the turn the item is used; one after each of the two double turns


def test_pure_step_never_counts_down_the_turn_it_was_applied():
    r = end_of_turn(2, True)
    assert r == dict(ticks=False, turns_left=2, expired=False, extra_action=False)
    assert end_of_turn(2, False)["turns_left"] == 1 and not end_of_turn(2, False)["expired"]
    assert end_of_turn(1, False)["expired"] and end_of_turn(1, False)["turns_left"] == 0


def test_the_gml_matches_the_mirror_and_the_row_defers():
    step = body("pp_status_end_of_turn")
    assert "if (_fresh) return { ticks: false, turns_left: _turns_left, expired: false, extra_action: false };" in step
    assert "var _left = _turns_left - 1;" in step
    assert ST["jittery"]["defer_first_tick"] is True and ST["jittery"]["duration_turns"] == 2 and ST["jittery"]["actions_per_turn"] == 2
    assert [k for k, v in ST.items() if v.get("defer_first_tick")] == ["jittery"]       # Snow and the rest are unchanged
    tick = body("pp_battle_tick_effects")
    assert "pp_status_end_of_turn(_inst.turns_left" in tick and "if (!_plan.ticks) { _inst.fresh = false; continue; }" in tick
    mx = body("pp_battle_effect_max")
    assert '_field == "actions_per_turn" and variable_struct_exists(_list[i], "fresh") and _list[i].fresh' in mx
    assert "fresh: pp_status_defers_first_tick(_effect)" in body("pp_battle_apply_effect") and "_list[i].fresh = pp_status_defers_first_tick(_effect)" in body("pp_battle_apply_effect")
    assert ITEMS["snow_day_powder"]["inflicts"] == "jittery" and ITEMS["snow_day_powder"]["duration_turns"] == 2


def test_the_status_text_states_the_new_duration():
    j = ST["jittery"]
    assert "next two turns" in j["description"] and "spent" in j["description"]
    assert len(j["plain"]) <= 56 and len(j["hint_actor"]) <= 28
    assert "—" not in json.dumps(j) and "–" not in json.dumps(j)
    assert (ROOT / "data/status_effects.json").read_bytes() == (ROOT / "game/datafiles/status_effects.json").read_bytes()


def test_the_tick_and_the_effect_lists_are_side_agnostic_so_an_enemy_would_follow_the_same_turns():
    tick = body("pp_battle_tick_effects")
    assert "pp_battle_effect_list(_battle, _target)" in tick and "pp_status_end_of_turn" in tick
    # Enemies cannot be made jittery today (self_only); if a row ever allows it, the same step applies, and no enemy gets an extra action
    assert ST["jittery"]["self_only"] is True
    assert 'pp_battle_effect_max(_battle, "enemy", "actions_per_turn")' not in GML


# ---- item 3: black coffee ----

MOD = 4294967296


def drop_seed(seed, exits, turn):
    return seed + 7919 * (exits + 1) + 104729 * (turn + 1)


def first_roll(seed):
    s = seed % MOD
    s = (s * 1664525 + 1013904223) % MOD
    return int((s / MOD) * 100)


def test_the_old_fixed_seed_made_every_officer_roll_the_same():
    seed = 202612011
    # the same seed and the same number of earlier draws gave the same number every time
    assert len({first_roll(seed) for _ in range(50)}) == 1


def test_a_defeated_officer_rolls_once_on_its_own_stream_at_about_the_row_chance():
    for eid in ("police_pcso", "police_constable", "police_inspector"):
        chance = [d for d in ENEMIES[eid]["drops"] if d["id"] == "black_coffee"][0]["chance_percent"]
        seed = 202612011
        wins = sum(1 for k in range(2000) if first_roll(drop_seed(seed, k, 3 + k % 4)) < chance)
        assert abs(wins / 2000 - chance / 100) < 0.06, (eid, wins)
    # not every officer: consecutive kills do not all agree
    outcomes = [first_roll(drop_seed(202612011, k, 3)) < 30 for k in range(40)]
    assert 0 < sum(outcomes) < 40
    roll = body("pp_battle_roll_drop")
    assert "_battle.rng = pp_rng_new(pp_drop_seed(_battle.encounter.seed, array_length(_battle.ledger.exits), _battle.turn));" in roll
    assert "return _seed + 7919 * (_exits + 1) + 104729 * (_turn + 1);" in body("pp_drop_seed")


def test_at_most_one_coffee_stack_per_defeat():
    rec = body("pp_battle_record")
    assert rec.count("pp_battle_roll_drop(_battle)") == 1
    assert "if (_battle.recorded)" in GML or "!_battle.recorded" in GML
    for eid in ("police_pcso", "police_constable", "police_inspector"):
        coffee = [d for d in ENEMIES[eid]["drops"] if d["id"] == "black_coffee"]
        assert len(coffee) == 1 and coffee[0].get("count", 1) == 1


# ---- item 1: every weapon crit reaches the shared flash and cue ----

def test_every_weapon_crit_path_reaches_the_shared_flash_and_cue():
    fb = body("pp_battle_crit_feedback")
    assert 'pp_audio_play("crit_star")' in fb and "_battle.crit_flash = 14;" in fb and "_battle.freeze = max(_battle.freeze, PP_CRIT_FREEZE);" in fb
    hurt = body("pp_battle_hurt_enemy")
    assert "pp_battle_crit_feedback(_battle);" in hurt
    # every place that raises crit_pending is in a function that goes on to pp_battle_hurt_enemy
    for m in re.finditer(r"_battle\.crit_pending = ([^;]+);", GML):
        start = GML.rfind("\nfunction ", 0, m.start())
        end = GML.index("\n}\n", m.start())
        fn = GML[start:end]
        if m.group(1).strip() == "false":
            continue
        assert "pp_battle_hurt_enemy(" in fn[m.start() - start:], fn[:80]
    # the draw reads crit_flash once, for all of them, over everything the weapons draw
    assert GML.count("if (_battle.crit_flash > 0 &&") == 1
    for weapon in ("dads_good_knife", "adamantine_scythe", "bident"):
        assert ITEMS[weapon].get("action") in (None, "bar")           # all three share the bar path
    assert {ITEMS[w]["action"] for w in ("master_bolt", "percys_flintlock", "trident")} == {"conduit", "reticle", "thrust"}


def test_the_cue_and_flash_assets_exist_in_the_sources():
    sfx = json.loads((ROOT / "game/datafiles/sfx/sfx.json").read_text(encoding="utf-8"))
    assert "crit_star" in {c["id"] for c in sfx["cues"]}
    assert (ROOT / "game/datafiles/sfx/crit_star.wav").exists()
    assert '"gun_shot", "crit_star"' in (ROOT / "game/scripts/pp_audio/pp_audio.gml").read_text(encoding="utf-8")
