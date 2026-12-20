import math

import pytest

from bhe import arena as ar
from bhe import fixed as fx
from bhe.recipe import compile_pattern
from helpers import frame, pattern

PX = fx.PX


def make(*frames, seed=1, **over):
    return ar.Arena(compile_pattern(pattern(*frames, **over)), seed)


def after_warning(a):
    for _ in range(ar.WARN_STEPS):
        a.step(0)
    return a


FAR = frame(at=99, origin={"x": 0, "y": 0}, speed=0, life=4)       # never matters; recipes need one frame


def test_warning_ignores_input_and_spawns_nothing():
    a = make(frame(at=0))
    start = (a.x, a.y)
    for _ in range(12):
        a.step(ar.RIGHT)
        assert (a.x, a.y) == start and a.hazards == [] and a.elapsed == 0
    a.step(ar.RIGHT)
    assert a.x == start[0] + 2 * PX and len(a.hazards) == 1


def test_marker_speed_is_equal_in_all_eight_directions():
    for mask in (1, 2, 4, 8, 5, 6, 9, 10):
        a = after_warning(make(FAR))
        x, y = a.x, a.y
        for _ in range(20):
            a.step(mask)
        assert math.hypot(a.x - x, a.y - y) / PX == pytest.approx(40, abs=0.01)


def test_opposite_directions_cancel():
    a = after_warning(make(FAR))
    x, y = a.x, a.y
    a.step(15)
    assert (a.x, a.y) == (x, y)


def test_walls_stop_the_marker_without_jitter():
    for mask, want in ((ar.LEFT | ar.UP, (48, 70)), (ar.RIGHT | ar.DOWN, (200, 162))):
        a = after_warning(make(FAR))
        seen = []
        for _ in range(80):
            a.step(mask)
            seen.append((a.x, a.y, a.rx, a.ry))
        assert seen[-1] == (want[0] * PX, want[1] * PX, ar.HALF_UNIT, ar.HALF_UNIT) and len(set(seen[-10:])) == 1


def test_motion_does_not_drift():
    """After 100 ticks at 1.2 px the hazard is at 120 px, not at 100 rounded steps."""
    from fractions import Fraction
    a = after_warning(make(frame(origin={"x": 50, "y": 72}, speed=Fraction("1.2")), length=200))
    for _ in range(100):
        a.step(0)
    assert abs(a.hazards[0].x - 170 * PX) <= 1


@pytest.mark.parametrize("size", [8, 16, 32])
def test_hit_boundary_is_strict(size):
    """Reach is size / 2 from centre to centre: touching is a miss, one unit closer is a hit, on each side and axis."""
    a = after_warning(make(FAR))
    mx, my = a.x + 4 * PX, a.y + 4 * PX
    half = size * PX // 2
    for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1)):
        for inside in (0, 1):
            h = ar.Hazard()
            h.size, h.wobble = size, 0
            h.x, h.y = mx - half + ax * (half - inside), my - half + ay * (half - inside)
            a.hazards = [h]
            assert a._overlaps() is bool(inside)


def test_one_hit_then_thirty_ticks_of_safety():
    a = after_warning(make(frame(origin={"x": 96, "y": 116}, speed=2), length=900))
    while not a.step(0):
        pass
    a.hazards[0].vx = 0                 # park the hazard on the marker
    first, again = a.tick, None
    while again is None:
        if a.step(0):
            again = a.tick
    assert again - first == ar.INVULN_STEPS and a.hits == 2


def test_no_spawn_inside_the_exclusion_radius():
    """Every origin point near the marker, aimed and fixed, lands at 24 px or more, and at 24 px when it was pushed."""
    for x in range(95, 160, 3):
        for y in range(90, 150, 3):
            for size in (8, 16, 32):
                nx, ny = ar._fit_spawn(x * PX, y * PX, size * PX // 2, ar.CX, ar.CY)
                d = math.hypot(nx + size * PX // 2 - ar.CX, ny + size * PX // 2 - ar.CY)
                assert d >= 24 * PX
                if (nx, ny) != (x * PX, y * PX):
                    assert d < 24 * PX + 2


def test_aim_reads_the_marker_at_spawn_and_never_homes():
    a = after_warning(make(frame(at=10, origin={"x": 60, "y": 80}, speed=1), aim="at_marker"))
    for _ in range(11):
        a.step(ar.DOWN)
    h = a.hazards[0]
    dx, dy = a.x - 60 * PX, a.y - 80 * PX                                       # centre to centre; both are 8 px
    assert abs(h.vx * dy - h.vy * dx) <= abs(dx) + abs(dy)                      # parallel to within rounding
    assert math.hypot(h.vx, h.vy) == pytest.approx(fx.VEL_PX, abs=1)            # and at full speed
    v = (h.vx, h.vy)
    for _ in range(20):
        a.step(ar.UP)
    assert (h.vx, h.vy) == v


@pytest.mark.parametrize("size", [8, 16, 32])
def test_an_aimed_shot_hits_a_still_player_from_every_direction(size):
    """The fault this replaces: aimed from the corner, about half of these passed by."""
    for deg in range(0, 360, 5):
        x = 128 + 45 * math.cos(math.radians(deg)) - size / 2
        y = 120 + 45 * math.sin(math.radians(deg)) - size / 2
        a = after_warning(make(frame(origin={"x": round(x), "y": round(y)}, speed=2, size=size), aim="at_marker"))
        assert any(a.step(0) for _ in range(60)), deg


def test_an_aimed_fan_opens_around_the_line_to_the_player():
    a = after_warning(make(frame(count=3, spread=60, speed=2), aim="at_marker"))
    a.step(0)
    h = a.hazards
    line = math.atan2(a.y - 80 * PX, a.x - 60 * PX)
    turns = [math.degrees(math.atan2(b.vy, b.vx) - line) for b in h]
    assert turns == pytest.approx([-30, 0, 30], abs=0.01)                       # clockwise on screen, as a fixed fan
    assert [math.hypot(b.vx, b.vy) for b in h] == pytest.approx([2 * fx.VEL_PX] * 3, abs=2)


def test_life_and_leaving_the_box_remove_hazards():
    a = after_warning(make(frame(speed=0, life=4), length=50))
    counts = [(a.step(0), len(a.hazards))[1] for _ in range(5)]
    assert counts == [1, 1, 1, 0, 0]
    a = after_warning(make(frame(origin={"x": 207, "y": 80}, speed=4), length=50))
    counts = [(a.step(0), len(a.hazards))[1] for _ in range(14)]
    assert counts == [1] * 12 + [0, 0]


def test_clean_end_hit_end_and_cap():
    a = make(frame(speed=0, life=4), length=20)
    while not a.ended:
        a.step(0)
    assert a.cleared and not a.capped and a.tick == 12 + 20
    before = a.state_values()
    assert a.step(ar.LEFT) is False and a.state_values() == before      # nothing moves after the end

    a = make(frame(at=899, speed=0, life=900), length=900)
    while not a.ended:
        a.step(0)
    assert a.capped and not a.cleared and a.tick == ar.CAP_STEPS


def test_random_origins_follow_the_seed():
    def xs(seed):
        a = after_warning(make(frame(count=6, origin="top", angle=90), seed=seed))
        a.step(0)
        return [h.x for h in a.hazards]
    assert xs(1) == xs(1) != xs(2)
    assert all(ar.X1 <= x < ar.X2 for x in xs(1))


def test_hash_sees_every_field():
    a = after_warning(make(frame(), frame(origin="top")))
    a.step(ar.RIGHT | ar.DOWN)
    base = a.state_hash()
    assert base == a.state_hash() and len(base) == 16
    for obj, names in ((a, ("rng", "tick", "warn_steps", "x", "y", "rx", "ry", "inv", "hits", "elapsed", "cursor",
                            "emitter_done", "ended", "cleared", "capped")), (a.hazards[1], ar.Hazard.__slots__)):
        for name in names:
            old = getattr(obj, name)
            setattr(obj, name, old + 1)
            assert a.state_hash() != base, name
            setattr(obj, name, old)
    a.hazards.pop()
    assert a.state_hash() != base
