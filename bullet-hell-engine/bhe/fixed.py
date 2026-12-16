"""Integer maths and the seeded random stream.

Units: positions are whole numbers of 1/256 px. Velocities are whole numbers of 1/65536 px per tick, and a mover keeps
the part of its motion smaller than 1/256 px as a remainder, so rounding never accumulates.

Everything here must give the same answer in GML, where every number is a double. Two rules make that true:
  1. no intermediate value reaches 2**53 (tests/test_portability.py runs the engine with checked integers);
  2. Python `a // b` is GML `floor(a / b)`. It is never GML `div`, which truncates toward zero.
"""

from math import isqrt

PX = 256                # position units in one pixel
SUB = 256               # velocity units in one position unit
VEL_PX = PX * SUB       # velocity units in one pixel per tick
SPEED_PX = 1 << 22      # speed units in one pixel per tick; finer than a velocity, because acceleration adds up
DEG = 65536             # angle units in one degree
TRIG_ONE = 1 << 24      # 1.0 as returned by cos_sin
PI_TRIG = 52707179      # pi * TRIG_ONE, rounded
RNG_MOD = 4294967296
WOBBLE_TURN = 1351777034      # 360 radians in angle units; see Hazard.place in arena.py


def round_div(n, d):
    """n / d to the nearest whole number, halves away from zero, so mirrored inputs give mirrored outputs. d > 0."""
    if n < 0:
        return -((-2 * n + d) // (2 * d))
    return (2 * n + d) // (2 * d)


def ceil_away_div(n, d):
    """n / d rounded away from zero. d > 0."""
    if n < 0:
        return -((-n + d - 1) // d)
    return (n + d - 1) // d


def length(dx, dy):
    """Length of (dx, dy) times 256, rounded down. Inputs are position units, at most about 500 px each."""
    return isqrt((dx * dx + dy * dy) * 65536)


def _taylor(a):
    """(cos, sin) for an angle of 0 to 45 degrees, by series."""
    x = round_div(a * PI_TRIG, 180 * DEG)
    xx = round_div(x * x, TRIG_ONE)
    c, s, tc, ts = TRIG_ONE, x, TRIG_ONE, x
    for k in (2, 4, 6, 8):
        tc = -round_div(tc * xx, TRIG_ONE * k * (k - 1))
        ts = -round_div(ts * xx, TRIG_ONE * k * (k + 1))
        c += tc
        s += ts
    return c, s


def cos_sin(a):
    """(cos, sin) times TRIG_ONE for an angle in 1/65536 degrees. Screen terms: 0 right, 90 down."""
    a = a % (360 * DEG)
    quarter = a // (90 * DEG)
    a -= quarter * 90 * DEG
    if a <= 45 * DEG:
        c, s = _taylor(a)
    else:
        s, c = _taylor(90 * DEG - a)
    if quarter == 0:
        return c, s
    if quarter == 1:
        return -s, c
    if quarter == 2:
        return -c, -s
    return s, -c


def rotate(x, y, a):
    """A direction, in TRIG_ONE units, turned clockwise on screen by an angle in 1/65536 degrees."""
    if a == 0:
        return x, y
    c, s = cos_sin(a)
    return round_div(x * c - y * s, TRIG_ONE), round_div(x * s + y * c, TRIG_ONE)


def rng_seed(seed):
    """pp_rng_new."""
    return seed % RNG_MOD


def rng_next(state):
    """pp_rng_next, as the raw state. The GML float is this value divided by RNG_MOD."""
    return (state * 1664525 + 1013904223) % RNG_MOD


def rng_range(state, lo, hi):
    """pp_rng_range on whole numbers: the value for an already advanced state, in [lo, hi)."""
    width, high, low = hi - lo, state // 65536, state % 65536       # in two halves, so a wide range stays below 2**53
    return lo + (width * high + width * low // 65536) // 65536


def rng_int(state, lo, hi):
    """pp_rng_int: inclusive of hi."""
    return lo + (hi - lo + 1) * state // RNG_MOD
