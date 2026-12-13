"""Trident card 2026-12-13: Percy's thrust (hold to draw back, release in the gold window, press at impact to twist).
Python mirror of the pure functions in pp_battle_director.gml (pp_thr_*), the balance numbers against the knife and the
flintlock, a drive of the whole state machine for the soft lock cases, and pins on the GML text."""
import json
import pathlib
import random
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
ITEMS = {r["id"]: r for r in json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))["items"] if isinstance(r, dict)}


def macro(name):
    return float(re.search(r"#macro %s ([0-9.]+)" % name, GML).group(1))


FULL, LO, HI = macro("PP_THR_FULL_STEPS"), macro("PP_THR_WIN_LO"), macro("PP_THR_WIN_HI")
TRAVEL, SPAN, TIMEOUT = int(macro("PP_THR_TRAVEL")), int(macro("PP_THR_TWIST_SPAN")), int(macro("PP_THR_WAIT_TIMEOUT"))
LEAD = int(macro("PP_THR_TWIST_LEAD"))
CRIT_MULT, FULL_DMG = macro("PP_THR_CRIT_MULT"), int(macro("PP_THR_FULL_DAMAGE"))


def charge(steps):
    return min(100, max(0, steps) * 100 / FULL)


def grade(c):
    if c < 8: return "tap"
    if c < 25: return "weak"
    if c < LO: return "part"
    if c <= HI: return "full"
    return "over"


def rnd(x):  # GML round is half away from zero for positives
    return int(x + 0.5)


def base(c):
    g = grade(c)
    return {"tap": 1, "weak": 2, "full": FULL_DMG, "over": 4}.get(g) or 2 + rnd((c - 25) / (LO - 25) * 7)


def twist_ok(rel):
    return TRAVEL - LEAD <= rel <= TRAVEL + SPAN


def hit(c, twisted):
    d = base(c)
    return rnd(d * CRIT_MULT) if twisted and grade(c) == "full" else d


# ---------------------------------------------------------------- charge, window, crit maths

def test_charge_builds_to_100_and_caps():
    assert charge(0) == 0 and charge(FULL) == 100 and charge(FULL * 3) == 100
    assert all(charge(i + 1) > charge(i) for i in range(int(FULL)))


def test_grades_by_charge():
    assert [grade(c) for c in (0, 7.9, 8, 24.9, 25, 59.9, 60, 72, 85, 85.1, 100)] == \
        ["tap", "tap", "weak", "weak", "part", "part", "full", "full", "full", "over", "over"]


def test_window_is_reachable_and_forgiving():
    steps_in = [s for s in range(int(FULL) + 1) if grade(charge(s)) == "full"]
    assert len(steps_in) >= 12            # at least 0.2 s of frames to let go in
    assert steps_in[0] > 30               # needs a real draw back, not a tap


def test_damage_by_grade_and_early_release_is_clearly_weak():
    assert base(0) == 1 and base(10) == 2 and base(25) == 2 and base(59.9) == 9
    assert base(72) == FULL_DMG == 12 and base(95) == 4
    assert all(base(c) < base(72) / 2 + 1 for c in range(0, 25))
    assert base(30) < base(50) < base(59)    # part climbs with the charge


def test_twist_crit_only_on_a_full_thrust():
    assert hit(72, True) == 18 == ITEMS["trident"]["crit_damage"] and hit(72, False) == 12
    for c in (5, 20, 40, 95):
        assert hit(c, True) == hit(c, False)     # a twist anywhere else does nothing


def test_twist_window_centres_on_impact():
    assert [r for r in range(0, 30) if twist_ok(r)] == list(range(TRAVEL - LEAD, TRAVEL + SPAN + 1))
    assert not twist_ok(TRAVEL - LEAD - 1) and not twist_ok(TRAVEL + SPAN + 1)


# ---------------------------------------------------------------- the state machine cannot soft lock

def run(press_at=None, hold_for=None, twist_rel=None, max_steps=2000):
    """Mirror of pp_thrust_step: press_at = step of the first press (None never), hold_for = steps held."""
    st, steps, ch, rel, twisted, hold = "wait", 0, 0.0, 0, False, 0
    for n in range(max_steps):
        pressed = (press_at is not None and n == press_at)
        held = press_at is not None and press_at <= n < press_at + (hold_for if hold_for is not None else 10 ** 6)
        if st == "wait":
            steps += 1
            if pressed: st, steps = "draw", 0
            elif steps >= TIMEOUT: ch, st, rel = 0, "stab", 0
        elif st == "draw":
            steps += 1
            ch = charge(steps)
            if not held or ch >= 100: st, rel = "stab", 0
        elif st == "stab":
            rel += 1
            if not twisted and twist_rel is not None and rel == twist_rel and twist_ok(rel): twisted = True
            if rel >= TRAVEL + SPAN: st, hold, dmg = "hold", 16, hit(ch, twisted)
        elif st == "hold":
            hold -= 1
            if hold <= 0: return n, grade(ch), dmg, twisted
    raise AssertionError("soft lock")


def test_never_pressing_ends_as_a_weak_fumble():
    n, g, d, t = run(press_at=None)
    assert g == "tap" and d == 1 and n < TIMEOUT + 60


def test_holding_forever_lets_go_by_itself_as_over():
    n, g, d, t = run(press_at=0, hold_for=None)
    assert g == "over" and d == 4


def test_early_release_is_weak_and_a_late_twist_is_ignored():
    assert run(press_at=0, hold_for=10)[1:3] == ("weak", 2)
    assert run(press_at=0, hold_for=50, twist_rel=TRAVEL + SPAN + 5)[3] is False


def test_perfect_run_twists_for_the_crit():
    assert run(press_at=0, hold_for=50, twist_rel=TRAVEL)[1:] == ("full", 18, True)
    assert run(press_at=0, hold_for=50)[1:] == ("full", 12, False)


def test_every_release_and_twist_timing_terminates():
    for hold_for in range(1, 90, 3):
        for tw in (None, 0, TRAVEL - LEAD, TRAVEL, TRAVEL + SPAN, 40):
            run(press_at=0, hold_for=hold_for, twist_rel=tw)


# ---------------------------------------------------------------- balance against the knife and the flintlock

def knife_ev():            # uniform bar power, 2 to 12 linear, crit band is the same number
    return sum(2 + 10 * p / 100 for p in range(101)) / 101


def flintlock_ev(rng, n=4000):
    r0, ctr, perfect, miss = [30, 36, 26], 6, 2, 2
    row = ITEMS["percys_flintlock"]
    tot = 0
    for _ in range(n):
        for shot in range(3):
            pos = rng.uniform(miss, r0[shot])
            off = abs(pos - ctr) * (2 if pos < ctr else 1)
            if off <= perfect: tot += row["crit_damage"]
            else: tot += max(1, rnd(row["damage_min"] + (row["damage_max"] - row["damage_min"]) * max(0, min(1, 1 - off / (r0[shot] - ctr)))))
    return tot / n


def trident_ev(twist_rate):
    cs = [c * 0.1 for c in range(0, 1001)]
    tot = 0
    for c in cs:
        d = base(c)
        tot += d + (hit(c, True) - d) * twist_rate if grade(c) == "full" else d
    return tot / len(cs)


def test_balance_numbers():
    k, f = knife_ev(), flintlock_ev(random.Random(7))
    t0, t5, t1 = trident_ev(0), trident_ev(0.5), trident_ev(1.0)
    print("EV knife %.2f flintlock %.2f trident random release: no twist %.2f half twist %.2f all twist %.2f" % (k, f, t0, t5, t1))
    # a thoughtless trident is a little under the knife, a skilled one is clearly above it, never above the gun's ceiling
    assert 0.7 * k <= t5 <= 1.05 * k
    assert 18 > 12 and 18 < 3 * ITEMS["percys_flintlock"]["crit_damage"]
    assert t5 > t0


def test_data_row():
    t = ITEMS["trident"]
    assert t["action"] == "thrust" and t["action_name"] == "THRUST" and t["wielder"] == "percy"
    assert t["damage_max"] == FULL_DMG == 12 and t["damage_min"] == 2
    assert "action" not in ITEMS["dads_good_knife"]            # Zander keeps the knife bar
    assert ITEMS["percys_flintlock"]["action"] == "reticle"     # and the flintlock rings
    assert len(t["equip_blurb"]) <= 24


# ---------------------------------------------------------------- GML pins

def test_gml_wiring():
    for needle in ('pp_battle_weapon_action(_battle) == "thrust") pp_thrust_begin(_battle)',
                   "pp_thrust_step(_battle);", "pp_thrust_draw(_battle);", "thr: undefined,",
                   "function pp_thr_charge(_steps)", "function pp_thr_grade(_charge)", "function pp_thr_base_damage(_charge)",
                   "function pp_thr_twist_in_window(_rel)", "function pp_thr_hit_damage(_charge, _twisted)",
                   'pp_released("confirm") || !pp_action("confirm") || _t.charge >= 100',
                   "_t.steps >= PP_THR_WAIT_TIMEOUT", "_battle.freeze = max(_battle.freeze", 'pp_audio_play("trident_thrust")',
                   'pp_audio_play("tidal_whoosh")', 'pp_audio_play("splash")', "_battle.actor.power_multiplier"):
        assert needle in GML, needle
    assert GML.count("pp_thrust_begin(") == 2     # the definition and the one call
    assert not [m for m in re.findall(r'pp_audio_play\("([a-z_]+)"\)', GML[GML.index("function pp_thrust_release"):GML.index("function pp_thrust_draw")])
                if m not in ("trident_thrust", "tidal_whoosh", "splash")]
    cues = (ROOT / "game/scripts/pp_audio/pp_audio.gml").read_text(encoding="utf-8")
    for c in ("trident_thrust", "tidal_whoosh", "splash", "crit_star"):
        assert '"%s"' % c in cues and (ROOT / ("assets/audio/sfx/%s.ogg" % c)).exists(), c


def test_no_new_save_fields_and_no_dashes():
    block = GML[GML.index("// The trident's thrust"):GML.index("/// The reticle command (gun")]
    assert "pp_ledger_set_flag" not in block and "global.pp_ledger" not in block
    assert "\u2013" not in block and "\u2014" not in block
    glyphs = set(" !\"'()*,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ[]abcdefghijklmnopqrstuvwxyz")
    for s in ("HOLD Z", "LET GO IN THE GOLD", "Z AT THE IMPACT TO TWIST", "TWIST", "TAP", "WEAK", "PART", "FULL", "OVER"):
        assert set(s) <= glyphs, s
