import pytest

from bhe import arena as ar
from bhe import bots, fixed as fx, recipe
from bhe.recipe import compile_pattern
from helpers import frame, pattern

PX = fx.PX
KEY = 16
FAR = frame(at=290, origin={"x": 0, "y": 0}, speed=0, life=4)


def make(power=None, seed=1, mode="free", **over):
    raw_over = {}
    if mode != "free":
        raw_over["mode"] = mode
    raw_over.update(over)
    pat = compile_pattern(pattern(FAR, length=300, **raw_over))
    return ar.Arena(pat, seed, power)


def after_warning(a):
    for _ in range(ar.WARN_STEPS):
        a.step(0)
    return a


def ticks(a, mask, n=1):
    hits = []
    for _ in range(n):
        hits.append(a.step(mask))
    return hits


def release_start_key(a):
    """The power key starts held, so one tick with it up clears that before a press can count."""
    a.step(0)


def park_hazard(a, cx_px, cy_px, size=8, age=10, speed=0, vx=0, vy=0, fade_solid=0, fade_faint=0, fade_from=0, warn=0):
    h = ar.Hazard()
    h.x, h.y, h.rx, h.ry = (cx_px - size // 2) * PX, (cy_px - size // 2) * PX, ar.HALF_UNIT, ar.HALF_UNIT
    h.vx, h.vy = vx, vy
    h.ux, h.uy = fx.TRIG_ONE, 0
    h.dx, h.dy = fx.TRIG_ONE, 0
    h.turn, h.curve, h.speed, h.accel = 0, 0, speed, 0
    h.wobble, h.wobble_turn = 0, 0
    h.size, h.life, h.age, h.outside_steps = size, 900, age, 0
    h.warn, h.program, h.next_step, h.mark, h.inside = warn, 0, 0, 0, 1
    h.fade_solid, h.fade_faint, h.fade_from = fade_solid, fade_faint, fade_from
    h.unseen_seen, h.unseen_hidden = 0, 0
    a.hazards = [h]
    return h


def centre(a):
    return (a.x + ar.MARKER_HALF) // PX, (a.y + ar.MARKER_HALF) // PX


def test_power_kinds_charge_start_and_bad_names():
    for name, kind in (("flash", 1), ("tide", 2), ("helm", 3), ("slow", 4)):
        a = make(power=name)
        assert a.power_kind == kind and a.power_charge == 180 and a.power_left == 0
    assert make().power_kind == 0
    for bad in ("zap", 1, True, ""):
        with pytest.raises(ValueError):
            make(power=bad)


def test_no_power_arena_hash_is_the_seed_only_hash():
    pat = compile_pattern(pattern(frame(at=0, speed=1)))
    plain = ar.Arena(pat, 7)
    none_power = ar.Arena(pat, 7, None)
    for _ in range(40):
        plain.step(ar.RIGHT)
        none_power.step(ar.RIGHT)
    assert plain.state_hash() == none_power.state_hash()


@pytest.mark.parametrize("power, duration, rate", [
    ("tide", 40, 6),
    ("helm", 75, 4),
    ("slow", 120, 4),
])
def test_edge_powers_start_on_key_down_drop_to_zero_and_recharge(power, duration, rate):
    a = after_warning(make(power=power))
    release_start_key(a)
    a.step(KEY)
    assert a.power_left == duration - 1
    assert a.power_charge == 0
    ticks(a, 0, duration - 1)
    assert a.power_left == 0 and a.power_charge == 0
    ticks(a, 0, 10)
    assert a.power_charge == 10 * rate
    ticks(a, 0, 100)
    assert a.power_charge == 180


def test_flash_recharges_at_eight_a_tick_after_sixteen_ticks():
    a = after_warning(make(power="flash"))
    release_start_key(a)
    ticks(a, KEY, 1)
    assert a.power_aiming is True and a.power_left == 0
    a.step(0)
    assert a.power_left == 15
    ticks(a, 0, 15)
    assert a.power_left == 0 and a.power_charge == 0
    ticks(a, 0, 10)
    assert a.power_charge == 80


def test_power_needs_a_full_charge():
    a = after_warning(make(power="helm"))
    release_start_key(a)
    a.power_charge = 40
    a.step(KEY)
    assert a.power_left == 0
    a.step(0)
    assert a.power_charge == 48


def test_key_starts_held_so_a_first_press_does_not_count():
    a = after_warning(make(power="helm"))
    a.step(KEY)
    assert a.power_left == 0
    a.step(0)
    a.step(KEY)
    assert a.power_left == 74


def test_flash_free_aims_while_held_and_walks_on():
    a = after_warning(make(power="flash"))
    release_start_key(a)
    x0 = a.x
    a.step(KEY | ar.RIGHT)
    assert a.power_aiming is True and a.power_left == 0 and a.x > x0


def test_flash_free_release_travels_ten_px_a_tick_for_four_ticks():
    a = after_warning(make(power="flash"))
    release_start_key(a)
    ticks(a, KEY, 3)
    x0, y0 = a.x, a.y
    a.step(ar.RIGHT)
    assert a.power_left == 15 and a.x == x0 + 10 * PX
    ticks(a, 0, 3)
    assert a.x == x0 + 40 * PX and a.y == y0
    ticks(a, 0, 12)
    assert a.power_left == 0


def test_flash_free_falls_back_to_the_last_direction_pressed():
    a = after_warning(make(power="flash"))
    release_start_key(a)
    a.step(ar.RIGHT)
    a.step(KEY)
    x0 = a.x
    a.step(0)
    ticks(a, 0, 3)
    assert a.x == x0 + 40 * PX


def test_flash_let_go_before_charge_is_full_costs_nothing():
    a = after_warning(make(power="flash"))
    release_start_key(a)
    a.power_charge = 100
    a.step(KEY)
    a.step(0)
    assert a.power_aiming is False and a.power_left == 0 and a.power_charge < 180


def test_flash_target_shows_the_landing_with_the_last_ticks_keys():
    a = after_warning(make(power="flash"))
    release_start_key(a)
    a.step(ar.RIGHT)
    assert a.flash_target() == (a.x + 40 * PX, a.y)
    a.step(ar.DOWN)
    assert a.flash_target() == (a.x, a.y + 40 * PX)


def test_flash_free_nothing_hits_for_sixteen_ticks():
    a = after_warning(make(power="flash"))
    release_start_key(a)
    a.step(KEY)
    a.step(ar.RIGHT)
    cx, cy = centre(a)
    park_hazard(a, cx, cy)
    assert ticks(a, 0, 14) == [False] * 14
    assert a.hits == 0
    ticks(a, 0, 2)
    assert a.power_left == 0
    a.hazards[0].x, a.hazards[0].y = a.x, a.y
    a.step(0)
    assert a.hits == 1


def test_flash_guard_parry_lasts_fourteen_ticks_stops_every_side_and_refills_on_a_stop():
    a = after_warning(make(power="flash", mode="guard"))
    release_start_key(a)
    park_hazard(a, 128 - 16, 120)
    a.step(KEY)
    assert a.power_left == 13
    assert a.power_charge == 180
    assert a.hazards == []
    assert a.stopped == 1


def test_flash_lines_aiming_chooses_a_line_and_release_hops_there():
    a = after_warning(make(power="flash", mode="lines"))
    release_start_key(a)
    assert a.line == 1
    a.step(KEY | ar.DOWN)
    assert a.power_aiming is True and a.power_line == 2 and a.line == 1
    y0 = a.y
    a.step(0)
    assert a.power_left == 15
    ticks(a, 0, 4)
    assert a.line == 2
    assert a.y == 145 * PX - ar.MARKER_HALF


def test_flash_lines_same_line_release_moves_forty_px_along():
    a = after_warning(make(power="flash", mode="lines"))
    release_start_key(a)
    a.step(KEY)
    x0 = a.x
    a.step(ar.RIGHT)
    ticks(a, 0, 3)
    assert a.x == x0 + 40 * PX and a.line == 1


def test_tide_free_starts_at_three_and_a_half_and_eases_to_two_and_three_quarters():
    a = after_warning(make(power="tide"))
    release_start_key(a)
    a.step(KEY | ar.RIGHT)
    assert a.power_vx == 229376 and a.power_vy == 0
    x1 = a.x
    a.step(ar.RIGHT)
    want = 229376 + fx.round_div(180224 - 229376, 10)
    assert a.power_vx == want
    assert a.x > x1


def test_tide_free_keeps_its_velocity_with_no_direction_held():
    a = after_warning(make(power="tide"))
    release_start_key(a)
    a.step(KEY | ar.RIGHT)
    vx = a.power_vx
    a.step(0)
    assert a.power_vx == vx


def test_tide_free_washes_away_near_bullets_that_can_hit():
    a = after_warning(make(power="tide"))
    release_start_key(a)
    a.step(KEY)
    cx, cy = centre(a)
    park_hazard(a, cx + 10, cy)
    a.step(0)
    assert a.hazards == []
    park_hazard(a, cx + 10, cy, fade_solid=12, fade_faint=12, age=20)
    a.step(0)
    assert len(a.hazards) == 1
    park_hazard(a, cx + 10, cy, warn=30, age=10)
    a.step(0)
    assert len(a.hazards) == 1


def test_tide_free_nothing_hits():
    a = after_warning(make(power="tide"))
    release_start_key(a)
    a.step(KEY)
    cx, cy = centre(a)
    park_hazard(a, cx, cy, fade_solid=12, fade_faint=12, age=20)
    assert a.step(0) is False
    assert a.hits == 0


def test_tide_guard_lasts_one_hundred_eighty_ticks_with_a_far_side_shield():
    a = after_warning(make(power="tide", mode="guard"))
    release_start_key(a)
    a.step(KEY)
    assert a.power_left == 179
    assert a.facing == 0
    park_hazard(a, 128, 120 + 16)
    a.step(0)
    assert a.hazards == []


def test_tide_lines_wave_destroys_along_its_line_and_grows():
    a = after_warning(make(power="tide", mode="lines"))
    release_start_key(a)
    a.step(KEY)
    assert a.power_left == 39
    cx, cy = centre(a)
    near = park_hazard(a, cx + 10, cy)
    a.step(0)
    assert a.hazards == []
    far = park_hazard(a, cx + 30, cy)
    a.step(0)
    assert a.hazards == [far]
    ticks(a, 0, 4)
    assert a.hazards == []
    other = park_hazard(a, cx, cy + 25)
    a.step(0)
    assert a.hazards == [other]


def test_tide_lines_player_can_still_be_hit_off_the_wave_line():
    a = after_warning(make(power="tide", mode="lines"))
    release_start_key(a)
    a.step(KEY)
    a.y = 145 * PX - ar.MARKER_HALF
    a.line = 2
    park_hazard(a, 128, 145)
    assert a.step(0) is True
    assert a.hits == 1


def test_helm_free_nothing_hits_and_the_shot_stays():
    a = after_warning(make(power="helm"))
    release_start_key(a)
    a.step(KEY)
    assert a.power_left == 74
    cx, cy = centre(a)
    park_hazard(a, cx, cy)
    assert a.step(0) is False
    assert a.hits == 0 and len(a.hazards) == 1


def test_helm_guard_has_no_shield_and_a_touching_shot_vanishes_for_forty_charge():
    a = after_warning(make(power="helm", mode="guard"))
    release_start_key(a)
    a.step(KEY)
    park_hazard(a, 128 - 16, 120)
    a.step(0)
    assert len(a.hazards) == 1 and a.stopped == 0
    park_hazard(a, 128, 120)
    a.step(0)
    assert a.hazards == [] and a.power_charge == 40 and a.hits == 0


def test_helm_lines_a_touching_shot_vanishes_for_forty_charge():
    a = after_warning(make(power="helm", mode="lines"))
    release_start_key(a)
    a.step(KEY)
    park_hazard(a, 128, 120)
    a.step(0)
    assert a.hazards == [] and a.power_charge == 40


def test_slow_moves_the_world_every_other_tick_and_the_player_every_tick():
    a = after_warning(make(power="slow"))
    release_start_key(a)
    a.step(KEY)
    a.hazards = []
    h = park_hazard(a, 60, 120, speed=fx.SPEED_PX)
    h.vx, h.vy = fx.VEL_PX, 0
    xs = []
    for _ in range(6):
        a.step(ar.RIGHT)
        xs.append(h.x)
    moved = [xs[i] != xs[i - 1] for i in range(1, len(xs))]
    assert moved.count(True) == 2


def test_slow_guard_each_stopped_shot_adds_sixteen_ticks_up_to_one_twenty():
    a = after_warning(make(power="slow", mode="guard"))
    release_start_key(a)
    a.step(KEY | ar.RIGHT)
    assert a.facing == 1 and a.power_left == 119
    a.power_left = 50
    park_hazard(a, 128 + 16, 120)
    a.step(0)
    assert a.hazards == []
    assert a.power_left == 50 + 16 - 1
    while a.tick % 2:
        a.step(0)
    a.power_left = 119
    park_hazard(a, 128 + 16, 120)
    a.step(0)
    assert a.power_left == 119


def test_power_fields_are_in_the_hash():
    a = after_warning(make(power="helm"))
    a.step(0)
    base = a.state_hash()
    for name in ("power_kind", "power_charge", "power_left", "power_vx", "power_vy", "power_aiming",
                 "power_last_dir", "power_line"):
        old = getattr(a, name)
        setattr(a, name, (old + 1) if isinstance(old, int) else (not old))
        assert a.state_hash() != base, name
        setattr(a, name, old)


def test_script_z_is_the_power_key():
    class At:
        tick = 0
    source = bots.script("Z3 ZR2 N1 R1")
    got = []
    for At.tick in range(7):
        got.append(source(At))
    assert got == [KEY, KEY, KEY, KEY | ar.RIGHT, KEY | ar.RIGHT, 0, ar.RIGHT]
    with pytest.raises(ValueError):
        bots.script("Z")
    with pytest.raises(ValueError):
        bots.script("3")


def test_wander_presses_the_power_key_for_two_ticks_of_every_thirty_seven():
    class At:
        tick = 0
        power_kind = 2
    source = bots.wander(5)
    got = []
    for At.tick in list(range(0, 4)) + list(range(35, 40)):
        got.append(bool(source(At) & KEY))
    assert got == [True, True, False, False, False, False, True, True, False]


def test_wander_without_a_power_never_presses_the_key():
    class At:
        tick = 0
        power_kind = 0
    source = bots.wander(5)
    assert all(not (source(type("A", (), {"tick": t, "power_kind": 0})()) & KEY) for t in range(80))
