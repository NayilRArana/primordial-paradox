"""What has to stay true for the engine to be rewritten in GML line by line and still give the same hashes."""

import ast
import struct

from bhe import arena as ar
from bhe import bots
from bhe import fixed as fx
from bhe import recipe
from helpers import ENGINE, M1, frame, pattern

SIMULATION = ("fixed.py", "recipe.py", "arena.py", "replay.py", "bots.py")


def test_no_floats_in_the_simulation():
    for name in SIMULATION:
        for node in ast.walk(ast.parse((ENGINE / "bhe" / name).read_text(encoding="utf-8"))):
            where = f"{name}:{getattr(node, 'lineno', 0)}"
            assert not (isinstance(node, ast.Constant) and isinstance(node.value, float)), where
            assert not isinstance(node, ast.Div), f"{name} divides with /"
            assert not (isinstance(node, ast.Name) and node.id in ("float", "random", "time")), where


class Checked(int):
    """A whole number that fails the moment a result would not be exact in a GML double."""
    biggest = 0


def _checked(name):
    plain = getattr(int, name)

    def op(self, *other):
        out = plain(self, *other)
        if out is NotImplemented:
            return out
        assert abs(out) < 2 ** 53, (name, int(self), other)
        Checked.biggest = max(Checked.biggest, abs(out))
        return Checked(out)
    return op


for _name in ("add", "radd", "sub", "rsub", "mul", "rmul", "floordiv", "rfloordiv", "mod", "rmod"):
    setattr(Checked, f"__{_name}__", _checked(f"__{_name}__"))
for _name in ("__neg__", "__abs__"):
    setattr(Checked, _name, _checked(_name))


def test_every_intermediate_fits_a_gml_double():
    corners = [{"x": x, "y": y} for x in (0, 256) for y in (0, 240)]
    origins = corners + ["top", "bottom", "left", "right", "corner", "centre", {"x": 124, "y": 110}]
    patterns = [recipe.load_pattern(M1, pid) for pid in recipe.read_file(M1)]
    for aim in recipe.AIMS:
        patterns.append(recipe.compile_pattern(pattern(
            *(frame(at=i * 30, count=4, delay=12, spread=360, angle=359, speed=4, size=size, origin=origin)
              for i, origin in enumerate(origins) for size in (8, 32)), aim=aim, length=400)))
    for pat in patterns:
        for ev in pat.events:
            for name in ("ox", "oy", "speed", "vx", "vy", "size", "life"):
                setattr(ev, name, Checked(getattr(ev, name)))
        for seed in (0, 1, fx.RNG_MOD - 1):
            a, source = ar.Arena(pat, Checked(seed)), bots.wander(seed)
            for name in ("x", "y", "rx", "ry"):
                setattr(a, name, Checked(getattr(a, name)))
            while not a.ended:
                a.step(source(a))
    for deg in range(0, 720 * 8):       # pattern compile: any angle plus any spread
        c, s = fx.cos_sin(Checked(deg * fx.DEG // 8 - 180 * fx.DEG))
        fx.round_div(4 * fx.VEL_PX * c, fx.TRIG_ONE)
    fx.round_div(Checked(23) * 360 * fx.DEG, 46)
    assert fx.RNG_MOD < Checked.biggest < 2 ** 53


def test_length_by_double_square_root_is_the_same():
    """GML has no whole-number square root, so its port is floor(sqrt(n)) on a double."""
    import math
    s = 1
    for _ in range(200000):
        s = fx.rng_next(s)
        dx, dy = s % 65536, s // 65536
        assert math.floor(math.sqrt((dx * dx + dy * dy) * 65536)) == fx.length(dx, dy)


def test_diagonal_constant():
    assert (2 * ar.DIAGONAL - 1) ** 2 < 2 * ar.STRAIGHT ** 2 < (2 * ar.DIAGONAL + 1) ** 2


def test_hash_bytes_are_plain_little_endian_integers():
    """The layout PORTING.md gives for buffer_write, built here by hand."""
    import hashlib
    a, source = ar.Arena(recipe.load_pattern(M1, "m1_aimed"), 5), bots.wander(5)
    for _ in range(40):
        a.step(source(a))
    assert a.hazards
    first, *rest = a.state_values()
    raw = struct.pack("<I", first) + b"".join(v.to_bytes(4, "little", signed=True) for v in rest)
    assert a.state_hash() == hashlib.sha1(raw).hexdigest()[:16]
