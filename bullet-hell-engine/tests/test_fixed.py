import math

from bhe import fixed as fx


def test_round_div_is_symmetric_and_nearest():
    for d in (1, 2, 3, 7, 256):
        for n in range(-1000, 1001):
            q = fx.round_div(n, d)
            assert q == -fx.round_div(-n, d)
            assert abs(2 * (n - q * d)) <= d


def test_ceil_away_div_never_falls_short():
    for d in (1, 3, 256):
        for n in range(-1000, 1001):
            q = fx.ceil_away_div(n, d)
            assert abs(q) * d >= abs(n) and (abs(q) - 1) * d < abs(n) or n == q == 0


def test_cos_sin_cardinals_are_exact():
    one = fx.TRIG_ONE
    got = [fx.cos_sin(d * fx.DEG) for d in (0, 90, 180, 270, 360, -90)]
    assert got == [(one, 0), (0, one), (-one, 0), (0, -one), (one, 0), (0, -one)]


def test_cos_sin_matches_libm_everywhere():
    worst = 0
    for i in range(0, 360 * 40):
        c, s = fx.cos_sin(i * fx.DEG // 40)
        a = math.radians((i * fx.DEG // 40) / fx.DEG)
        worst = max(worst, abs(c - math.cos(a) * fx.TRIG_ONE), abs(s - math.sin(a) * fx.TRIG_ONE))
    assert worst < 4        # under 3e-7: below one velocity unit at the 4 px per tick speed limit


def test_pi_constant():
    assert fx.PI_TRIG == round(math.pi * fx.TRIG_ONE)


def test_rng_known_values():
    """First states for seed 1, worked out by hand from the recurrence in pp_rng.gml."""
    assert fx.rng_next(1) == 1664525 + 1013904223
    assert fx.rng_next(0) == 1013904223
    assert fx.rng_seed(-1) == fx.RNG_MOD - 1


def test_rng_bounds_and_repeatability():
    def draw(seed):
        s, out = fx.rng_seed(seed), []
        for _ in range(5000):
            s = fx.rng_next(s)
            out.append((fx.rng_range(s, 100, 200), fx.rng_int(s, 0, 3)))
        return out
    a = draw(7)
    assert a == draw(7) and a != draw(8)
    assert all(100 <= r < 200 for r, _ in a)
    assert {i for _, i in a} == {0, 1, 2, 3}
