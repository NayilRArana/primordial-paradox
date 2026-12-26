import pytest

from bhe import arena as ar
from bhe import dodge, fixed as fx, recipe
from bhe.recipe import compile_pattern
from helpers import frame, pattern

PX = fx.PX
KEY = 16
FAR = frame(at=290, origin={"x": 0, "y": 0}, speed=0, life=4)


def shift_pattern(*shifts, mode="free", length=300):
    over = {"length": length, "shifts": list(shifts)}
    if mode != "free":
        over["mode"] = mode
    return pattern(FAR, **over)


def make(*shifts, power=None, seed=1, mode="free", length=300):
    return ar.Arena(compile_pattern(shift_pattern(*shifts, mode=mode, length=length)), seed, power)


def after_warning(a):
    for _ in range(ar.WARN_STEPS):
        a.step(0)
    return a


def ticks(a, mask, n=1):
    for _ in range(n):
        a.step(mask)


def centre(a):
    return (a.x + ar.MARKER_HALF) // PX, (a.y + ar.MARKER_HALF) // PX


def test_shifts_compile_with_defaults_and_keep_a_free_fingerprint_without_any():
    pat = compile_pattern(shift_pattern({"at": 60, "mode": "guard"}, {"at": 150, "mode": "lines", "lines": [90, 110, 140]}))
    assert pat.shifts == ((60, 1, None), (150, 2, (90, 110, 140)))
    assert pat.mode == 0
    plain = compile_pattern(pattern(FAR))
    assert compile_pattern(pattern(FAR, mode="free")).fingerprint == plain.fingerprint


def test_shift_lines_default_when_the_shift_goes_to_lines():
    pat = compile_pattern(shift_pattern({"at": 60, "mode": "lines"}))
    assert pat.shifts == ((60, 2, (95, 120, 145)),)


def test_shifts_move_the_fingerprint_and_each_mode_of_a_shift_matters():
    one = compile_pattern(shift_pattern({"at": 60, "mode": "guard"})).fingerprint
    later = compile_pattern(shift_pattern({"at": 61, "mode": "guard"})).fingerprint
    other = compile_pattern(shift_pattern({"at": 60, "mode": "lines"})).fingerprint
    plain = compile_pattern(pattern(FAR)).fingerprint
    assert len({one, later, other, plain}) == 4


@pytest.mark.parametrize("shifts, named", [
    ([], "shifts"),
    ("soon", "shifts"),
    ([{"at": 60, "mode": "guard"}] * 7, "shifts"),
    ([{"mode": "guard"}], "at"),
    ([{"at": 60}], "mode"),
    ([{"at": 59, "mode": "guard"}], "at"),
    ([{"at": 60, "mode": "free"}], "mode"),
    ([{"at": 60, "mode": "guard"}, {"at": 149, "mode": "lines"}], "at"),
    ([{"at": 60, "mode": "guard"}, {"at": 150, "mode": "guard"}], "mode"),
    ([{"at": 60, "mode": "dance"}], "mode"),
    ([{"at": 60, "mode": "guard", "lines": [95, 120, 145]}], "lines"),
    ([{"at": 60, "mode": "lines", "lines": [95, 120]}], "lines"),
    ([{"at": 60, "mode": "lines", "lines": [95, 90, 145]}], "lines"),
    ([{"at": 60, "mode": "guard", "bogus": 1}], "bogus"),
    ([{"at": "60", "mode": "guard"}], "at"),
    ([60], r"shifts\[0\]"),
])
def test_bad_shifts_are_refused_by_name(shifts, named):
    with pytest.raises(recipe.RecipeError, match=named):
        compile_pattern(shift_pattern(*shifts))


def test_first_shift_at_sixty_and_a_ninety_tick_gap_are_allowed():
    compile_pattern(shift_pattern({"at": 60, "mode": "guard"}, {"at": 150, "mode": "free"}))


def test_shift_into_guard_glides_to_the_centre_and_cannot_be_steered():
    a = after_warning(make({"at": 60, "mode": "guard"}))
    ticks(a, ar.RIGHT, 10)
    ticks(a, 0, 50)
    assert a.mode == 0 and a.shift == 0
    x_before = a.x
    a.step(ar.RIGHT)
    assert a.mode == 1 and a.shift == 1 and a.glide == 15
    assert a.x < x_before
    moved = a.x
    a.step(ar.LEFT)
    assert a.x < moved
    ticks(a, 0, 14)
    assert a.glide == 0
    assert centre(a) == (128, 120)


def test_shift_into_lines_glides_straight_to_the_nearest_line_upper_on_a_tie():
    a = after_warning(make({"at": 60, "mode": "lines", "lines": [80, 100, 140]}))
    ticks(a, 0, 60)
    a.step(0)
    assert a.mode == 2 and a.lines == (80, 100, 140)
    ticks(a, 0, 15)
    assert centre(a) == (128, 100)


def test_shift_into_free_lets_go_at_once():
    a = after_warning(make({"at": 60, "mode": "free"}, mode="lines", length=300))
    assert centre(a) == (128, 120)
    ticks(a, 0, 60)
    y_before = a.y
    a.step(ar.RIGHT)
    assert a.mode == 0
    assert a.y == y_before and a.x > 124 * PX
    ticks(a, ar.DOWN, 3)
    assert a.y > y_before


def test_shift_faces_the_shield_up():
    a = after_warning(make({"at": 60, "mode": "lines"}, mode="guard"))
    a.step(ar.RIGHT)
    assert a.facing == 1
    ticks(a, 0, 59)
    a.step(0)
    assert a.mode == 2 and a.facing == 0


def test_a_shift_ends_a_hop():
    a = after_warning(make({"at": 62, "mode": "free"}, mode="lines"))
    ticks(a, 0, 60)
    a.step(ar.DOWN)
    assert a.hop_left == 4
    ticks(a, 0, 1)
    a.step(0)
    assert a.mode == 0 and a.hop_left == 0


def test_a_shift_stops_a_power_and_charges_it_fully():
    a = after_warning(make({"at": 60, "mode": "guard"}, power="helm"))
    a.step(0)
    a.step(KEY)
    assert a.power_left == 74
    ticks(a, 0, 58)
    assert a.power_left > 0
    a.step(0)
    assert a.mode == 1
    assert a.power_left == 0 and a.power_charge == 180


def test_a_shift_lets_go_of_an_aimed_flash():
    a = after_warning(make({"at": 60, "mode": "guard"}, power="flash"))
    a.step(0)
    ticks(a, KEY, 59)
    assert a.power_aiming is True
    a.step(0)
    assert a.power_aiming is False and a.power_left == 0 and a.power_charge == 180


def test_nothing_hits_during_a_glide():
    a = after_warning(make({"at": 60, "mode": "guard"}))
    ticks(a, ar.RIGHT, 20)
    ticks(a, 0, 40)
    h = ar.Hazard()
    h.x, h.y, h.rx, h.ry = a.x, a.y, ar.HALF_UNIT, ar.HALF_UNIT
    h.vx = h.vy = 0
    h.ux, h.uy = fx.TRIG_ONE, 0
    h.dx, h.dy = fx.TRIG_ONE, 0
    h.turn = h.curve = h.speed = h.accel = h.wobble = h.wobble_turn = 0
    h.size, h.life, h.age, h.outside_steps = 8, 900, 10, 0
    h.warn, h.program, h.next_step, h.mark, h.inside = 0, 0, 0, 0, 1
    h.fade_solid = h.fade_faint = h.fade_from = 0
    h.unseen_seen = h.unseen_hidden = 0
    a.hazards = [h]
    a.step(0)
    assert a.mode == 1 and a.glide > 0
    assert a.hits == 0


def test_shift_state_is_in_the_hash_even_while_still_free():
    a = after_warning(make({"at": 60, "mode": "guard"}))
    a.step(0)
    base = a.state_hash()
    for name in ("mode", "facing", "line", "hop_left", "hop_from_y", "prev_dir", "stopped", "shift", "glide", "from_x", "from_y"):
        old = getattr(a, name)
        setattr(a, name, old + 1)
        assert a.state_hash() != base, name
        setattr(a, name, old)


def test_two_shifts_happen_in_order():
    a = after_warning(make({"at": 60, "mode": "guard"}, {"at": 150, "mode": "free"}))
    ticks(a, 0, 61)
    assert a.mode == 1 and a.shift == 1
    ticks(a, 0, 89)
    a.step(0)
    assert a.mode == 0 and a.shift == 2


def replay_plan(arena, plan):
    for mask, count in plan:
        for _ in range(count):
            arena.step(mask)
    return arena


def test_dodge_searches_across_a_shift():
    raw = pattern(
        frame(at=70, origin={"x": 40, "y": 116}, speed=2, angle=0, life=300),
        length=250, mode="free",
        shifts=[{"at": 60, "mode": "lines"}])
    pat = compile_pattern(raw)
    plan = dodge.find(pat, 1, 12, 4)
    assert plan is not None
    done = replay_plan(ar.Arena(pat, 1), plan)
    assert done.ended and done.hits == 0 and done.cleared


ECHO = {"delay": 30, "every": 10, "size": 8, "warn": 0, "life": 12}


def echo_pattern(echo=None, **over):
    length = over.pop("length", 300)
    f = frame(at=290, speed=0, life=4, echo=ECHO if echo is None else echo)
    return pattern(f, length=length, **over)


def test_echo_compiles_to_event_values_only_when_present():
    ev = compile_pattern(echo_pattern()).events[0]
    assert ev.echo == (30, 10, 8, 0, 12)
    assert ev.values()[-5:] == [30, 10, 8, 0, 12]
    assert len(compile_pattern(pattern(frame())).events[0].values()) == 16
    faded = compile_pattern(pattern(frame(fade={"solid": 12, "faint": 12}, echo=ECHO))).events[0]
    assert faded.values()[-8:] == [12, 12, 0, 30, 10, 8, 0, 12]
    assert compile_pattern(echo_pattern()).fingerprint != compile_pattern(pattern(frame(at=290, speed=0, life=4))).fingerprint


@pytest.mark.parametrize("echo, named", [
    ({"delay": 29, "every": 10, "size": 8, "warn": 0, "life": 12}, "delay"),
    ({"delay": 601, "every": 10, "size": 8, "warn": 0, "life": 12}, "delay"),
    ({"delay": 30, "every": 5, "size": 8, "warn": 0, "life": 12}, "every"),
    ({"delay": 30, "every": 121, "size": 8, "warn": 0, "life": 12}, "every"),
    ({"delay": 30, "every": 10, "size": 12, "warn": 0, "life": 12}, "size"),
    ({"delay": 30, "every": 10, "size": 8, "warn": 91, "life": 12}, "warn"),
    ({"delay": 30, "every": 10, "size": 8, "warn": 0, "life": 11}, "life"),
    ({"delay": 30, "every": 10, "size": 8, "warn": 0, "life": 121}, "life"),
    ({"delay": 30, "every": 10, "size": 8, "warn": 0}, "life"),
    ({"every": 10, "size": 8, "warn": 0, "life": 12}, "delay"),
    ({"delay": 30, "every": 10, "size": 8, "warn": 0, "life": 12, "bogus": 1}, "bogus"),
    ("past", "echo"),
])
def test_bad_echo_is_refused_by_name(echo, named):
    with pytest.raises(recipe.RecipeError, match=named):
        compile_pattern(echo_pattern(echo))


def test_echo_spawns_a_still_hazard_at_the_recorded_centre():
    a = after_warning(ar.Arena(compile_pattern(echo_pattern()), 1))
    ticks(a, ar.RIGHT, 5)
    ticks(a, 0, 25)
    assert a.hazards == []
    a.step(0)
    echo_hazards = [h for h in a.hazards if h.speed == 0 and h.vx == 0 and h.vy == 0]
    assert echo_hazards
    h = echo_hazards[0]
    assert (h.x + 4 * PX, h.y + 4 * PX) == (130 * PX, 120 * PX)
    assert h.size == 8 and h.warn == 0 and h.life == 12


def test_echo_repeats_every_ticks_from_the_past_centre():
    a = after_warning(ar.Arena(compile_pattern(echo_pattern()), 1))
    ticks(a, ar.RIGHT, 5)
    ticks(a, 0, 35)
    centres = sorted((h.x + 4 * PX) // PX for h in a.hazards if h.life == 12)
    assert 130 in centres


def test_echo_hazard_expires_after_its_life():
    a = after_warning(ar.Arena(compile_pattern(echo_pattern()), 1))
    ticks(a, 0, 31)
    first = next(h for h in a.hazards if h.life == 12)
    ticks(a, 0, 11)
    assert first not in a.hazards


def test_trail_is_in_the_hash_only_for_an_echo_pattern():
    def run(raw, moves):
        a = after_warning(ar.Arena(compile_pattern(raw), 1))
        for mask in moves:
            a.step(mask)
        return a.state_hash()
    still = [0] * 10
    there_and_back = [ar.RIGHT] * 5 + [ar.LEFT] * 5
    assert run(echo_pattern(), still) != run(echo_pattern(), there_and_back)
    plain = pattern(frame(at=290, speed=0, life=4), length=300)
    assert run(plain, still) == run(plain, there_and_back)


def test_dodge_trail_digest_changes_with_the_trail():
    a = after_warning(ar.Arena(compile_pattern(echo_pattern()), 1))
    ticks(a, ar.RIGHT, 3)
    first = dodge.trail_digest(a)
    ticks(a, ar.LEFT, 3)
    assert dodge.trail_digest(a) != first


def test_dodge_finds_a_plan_away_from_the_echo_trail():
    raw = echo_pattern({"delay": 30, "every": 30, "size": 8, "warn": 0, "life": 12},
                       length=180)
    raw["frames"][0]["at"] = 170
    pat = compile_pattern(raw)
    plan = dodge.find(pat, 1, 12, 4)
    assert plan is not None
    done = replay_plan(ar.Arena(pat, 1), plan)
    assert done.ended and done.hits == 0 and done.cleared
