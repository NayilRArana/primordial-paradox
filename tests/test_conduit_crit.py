"""Playtest batch 2026-12-13, phase A: the shared crit helper, the Master Bolt conduit, and the TALK line on a monster."""
import json
import pathlib
import random
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
ITEMS = {r["id"]: r for r in json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))["items"] if isinstance(r, dict)}


def macro(n):
    return float(re.search(r"#macro %s ([0-9.]+)" % n, GML).group(1))


LEAD = [int(x) for x in re.search(r"#macro PP_CDT_LEAD \[([0-9, ]+)\]", GML).group(1).split(",")]
PERFECT, GOOD, LATE = int(macro("PP_CDT_PERFECT")), int(macro("PP_CDT_GOOD")), int(macro("PP_CDT_LATE"))
D = {"perfect": int(macro("PP_CDT_DMG_PERFECT")), "good": int(macro("PP_CDT_DMG_GOOD")), "graze": int(macro("PP_CDT_DMG_GRAZE")), "miss": 0}
BONUS, BEATS = int(macro("PP_CDT_CRIT_BONUS")), int(macro("PP_CDT_BEATS"))


def grade(err):
    return "perfect" if abs(err) <= PERFECT else ("good" if abs(err) <= GOOD else "graze")


def play(presses):
    """presses: per pulse, the step of the press or None. Returns (grades, total)."""
    grades, total = [], 0
    for b in range(BEATS):
        p = presses[b]
        g = "miss" if p is None or p > LEAD[b] + LATE else grade(p - LEAD[b])
        grades.append(g)
        total += D[g]
    if all(g == "perfect" for g in grades):
        total += BONUS
    return grades, total


def test_grades_and_damage():
    assert [grade(e) for e in (0, 2, -2, 3, -5, 6, -20, 9)] == ["perfect", "perfect", "perfect", "good", "good", "graze", "graze", "graze"]
    assert D == {"perfect": 4, "good": 3, "graze": 1, "miss": 0}


def test_perfect_run_is_the_crit_and_one_slip_is_not():
    g, t = play(LEAD)
    assert g == ["perfect"] * 4 and t == 4 * 4 + BONUS == 36
    g, t = play([LEAD[0], LEAD[1], LEAD[2] + 4, LEAD[3]])
    assert t == 4 + 4 + 3 + 4 == 15 and "good" in g


def test_never_pressing_ends_on_its_own_with_zero():
    g, t = play([None] * 4)
    assert g == ["miss"] * 4 and t == 0
    worst = 14 + sum(l + LATE + 1 + 10 for l in LEAD) + 14 + 1
    assert worst < 250


def test_balance_against_the_knife():
    rng = random.Random(3)
    tot = 0
    n = 20000
    for _ in range(n):
        tot += play([rng.randint(0, LEAD[b] + LATE) for b in range(BEATS)])[1]
    ev = tot / n
    print("conduit random EV %.2f" % ev)
    assert 5.5 <= ev <= 8.5                       # the knife's random EV is 7.0
    assert ITEMS["master_bolt"]["action"] == "conduit" and ITEMS["master_bolt"]["crit_damage"] == 16 + BONUS
    # PHASE I 2026-12-13 (Nayil: Master Bolt crits do not hit hard enough): the storm god's crit is the hardest weapon hit.
    # Landed figures, same enemy, party multiplier 1.0, no defence: bolt 36, flintlock 27, trident twisted 18, knife 11 or 12,
    # bident and scythe (the bar, 2 to 12) 12. The non crit expected value is unchanged (the test above).
    others = {k: ITEMS[k].get("crit_damage", ITEMS[k]["damage_max"]) for k in ("percys_flintlock", "trident", "dads_good_knife", "bident", "adamantine_scythe")}
    assert 16 + BONUS == 36 and others == {"percys_flintlock": 9 * 3 // 1 if False else 9, "trident": 18, "dads_good_knife": 12, "bident": 12, "adamantine_scythe": 12}
    assert 36 > 9 * 3 > 18 > 12


def test_every_weapon_path_lands_through_the_one_crit_helper():
    assert GML.count("function pp_battle_crit_feedback(_battle)") == 1
    assert "    pp_battle_crit_feedback(_battle);" in GML[GML.index("function pp_battle_hurt_enemy"):][:900]
    helper = GML[GML.index("function pp_battle_crit_feedback"):GML.index("function pp_battle_hurt_enemy")]
    for needle in ('pp_audio_play("crit_star")', "_battle.crit_flash = 14", "_battle.crit_fx = 50", "PP_CRIT_FREEZE", "_battle.shake"):
        assert needle in helper, needle
    assert GML.count('pp_audio_play("crit_star")') == 1        # nowhere else
    paths = {"bar (knife)": "_battle.crit_pending = (_battle.power >=", "reticle (flintlock)": "_battle.crit_pending = _shot.crit;",
             "thrust (trident)": "_battle.crit_pending = _crit;", "conduit (master bolt)": "_battle.crit_pending = true;"}
    for name, needle in paths.items():
        i = GML.index(needle)
        assert "pp_battle_hurt_enemy(_battle," in GML[i:i + 700], name
    # every weapon action in the data names a path above
    assert {r.get("action", "bar") for r in ITEMS.values() if r.get("kind") == "weapon"} <= {"bar", "reticle", "thrust", "conduit"}
    lines = GML[GML.index("function pp_battle_fight_lines"):][:2800]
    assert 'array_insert(_lines, 1, "* CRITICAL HIT!");' in lines and "_w.crit_line" in lines


def test_talk_on_a_monster_is_a_reminder_that_costs_no_turn():
    i = GML.index("case PPCommand.talk:")
    blk = GML[i:i + 2000]
    assert "pp_encounter_is_monster(_battle.encounter)" in blk and "Monsters cannot be talked down or spared. Just kill it." in blk
    assert '"menu");' in blk and blk.index("break;") < blk.index("_battle.trust += ")


def test_conduit_wiring_and_text():
    for needle in ('pp_battle_weapon_action(_battle) == "conduit") pp_conduit_begin(_battle);', "pp_conduit_step(_battle);", "pp_conduit_draw(_battle);",
                   "cdt: undefined,", 'pp_audio_play("zap")', 'pp_audio_play("thunder_crack")'):
        assert needle in GML, needle
    block = GML[GML.index("// The Master Bolt's conduit"):GML.index("// The trident's thrust")]
    assert "\u2013" not in block and "\u2014" not in block and "pp_ledger_set_flag" not in block
    for s in ("Z AS IT HITS THE GOLD", "THE BOLT FALLS", "ARCS", "! o . x -"):
        assert set(s) <= set(" !\"'()*,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ[]abcdefghijklmnopqrstuvwxyz"), s
