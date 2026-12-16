"""Load a pattern recipe in the game's own format (data/patterns/all.json) and compile it to whole-number spawn events.

Milestone 1 simulates fixed and aimed groups with spread, delay, every origin and every size. A recipe that uses
anything else is refused with the field named. Decimals are read as exact fractions, so no float enters the engine.
"""

import hashlib
import json
from fractions import Fraction

from . import fixed as fx

LENGTH_MAX = 900
SPEED_MAX = 4
SIZES = (8, 16, 32)
ORIGINS = ("top", "bottom", "left", "right", "centre", "corner")
SHAPES = ("rain", "wall", "ring", "fan", "spiral", "sweep", "pincer", "lob")
AIMS = ("fixed", "at_marker")

PATTERN_FIELDS = {"id", "name", "shape", "length", "aim", "max_concurrent", "frames"}
FRAME_FIELDS = {"at", "count", "spread", "origin", "speed", "angle", "accel", "curve", "life", "size", "delay",
                "jitter_angle", "wobble"}
# Fields the GML reads only to draw, or never reads. They cannot move a hazard.
PATTERN_EXTRA = {"fx"}
FRAME_EXTRA = {"sprite", "min_band"}


class RecipeError(ValueError):
    """The recipe is invalid, or uses something this milestone does not simulate."""


class Event:
    """One spawn. Mirrors the struct pp_recipe_event returns, with numbers already in engine units."""
    __slots__ = ("at", "index", "origin", "ox", "oy", "aim", "speed", "vx", "vy", "fan_c", "fan_s", "size",
                 "life")

    def values(self):
        return [getattr(self, name) for name in self.__slots__]


class Pattern:
    __slots__ = ("id", "length", "events", "notes", "fingerprint")


def _number(where, value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise RecipeError(f"{where}: expected a number, got {value!r}")
    if not lo <= value <= hi:
        raise RecipeError(f"{where}: {_show(value)} is outside {_show(lo)} to {_show(hi)}")
    return value


def _whole(where, value, lo, hi):
    value = _number(where, value, lo, hi)
    if value != int(value):
        raise RecipeError(f"{where}: {_show(value)} is not a whole number")
    return int(value)


def _show(value):
    return str(value) if isinstance(value, int) or value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _one_of(where, value, allowed):
    if isinstance(value, bool) or value not in allowed:
        raise RecipeError(f"{where}: {value!r} is not one of {', '.join(map(str, allowed))}")
    return value


def _fields(where, obj, required, extra=frozenset()):
    if not isinstance(obj, dict):
        raise RecipeError(f"{where}: expected an object")
    for name in sorted(required - obj.keys()):
        raise RecipeError(f"{where}.{name}: missing")
    for name in sorted(obj.keys() - required - extra):
        raise RecipeError(f"{where}.{name}: unknown field")


def _unsupported(where, value):
    if _number(where, value, -360, 360) != 0:
        raise RecipeError(f"{where}: {_show(value)} is not supported in Milestone 1 (only 0 is)")


def to_fixed(value, one):
    """A recipe number in engine units, nearest. GML: floor(value * one + 0.5)."""
    value = Fraction(value)
    return (2 * value.numerator * one + value.denominator) // (2 * value.denominator)


def _frame_events(where, frame, aim):
    _fields(where, frame, FRAME_FIELDS, FRAME_EXTRA)
    for name in ("accel", "curve", "jitter_angle"):
        _unsupported(f"{where}.{name}", frame[name])
    _fields(f"{where}.wobble", frame["wobble"], {"amp", "period"})
    _unsupported(f"{where}.wobble.amp", frame["wobble"]["amp"])
    _number(f"{where}.wobble.period", frame["wobble"]["period"], 10, 120)
    _unsupported(f"{where}.min_band", frame.get("min_band", 0))

    at = _whole(f"{where}.at", frame["at"], 0, LENGTH_MAX - 1)
    count = _whole(f"{where}.count", frame["count"], 1, 24)
    delay = _whole(f"{where}.delay", frame["delay"], 0, 12)
    life = _whole(f"{where}.life", frame["life"], 4, LENGTH_MAX)
    size = _one_of(f"{where}.size", frame["size"], SIZES)
    speed = to_fixed(_number(f"{where}.speed", frame["speed"], 0, SPEED_MAX), fx.VEL_PX)
    angle = to_fixed(_number(f"{where}.angle", frame["angle"], 0, 359), fx.DEG)
    spread = to_fixed(_number(f"{where}.spread", frame["spread"], 0, 360), fx.DEG)

    origin = frame["origin"]
    ox = oy = 0
    if isinstance(origin, dict):
        _fields(f"{where}.origin", origin, {"x", "y"})
        ox = to_fixed(_number(f"{where}.origin.x", origin["x"], 0, 256), fx.PX)
        oy = to_fixed(_number(f"{where}.origin.y", origin["y"], 0, 240), fx.PX)
        origin = "point"
    else:
        _one_of(f"{where}.origin", origin, ORIGINS)

    events = []
    for member in range(count):
        fan = fx.round_div((2 * member - (count - 1)) * spread, 2 * (count - 1)) if count > 1 else 0
        c, s = fx.cos_sin(angle + fan)
        ev = Event()
        ev.at, ev.index = at + member * delay, member
        ev.origin, ev.ox, ev.oy = origin, ox, oy
        ev.aim, ev.speed = aim == "at_marker", speed
        ev.vx, ev.vy = fx.round_div(speed * c, fx.TRIG_ONE), fx.round_div(speed * s, fx.TRIG_ONE)
        ev.fan_c, ev.fan_s = fx.cos_sin(fan)        # an aimed member turns this far from the line to the player
        ev.size, ev.life = size, life
        events.append(ev)
    return events


def compile_pattern(data):
    """Validate one recipe object and return its Pattern."""
    where = f"pattern {data['id']}" if isinstance(data, dict) and "id" in data else "pattern"
    _fields(where, data, PATTERN_FIELDS, PATTERN_EXTRA)
    _one_of(f"{where}.shape", data["shape"], SHAPES)
    _one_of(f"{where}.aim", data["aim"], AIMS)
    _whole(f"{where}.max_concurrent", data["max_concurrent"], 1, 4)
    if not isinstance(data["frames"], list) or not data["frames"]:
        raise RecipeError(f"{where}.frames: expected a non-empty list")

    out = Pattern()
    out.id = data["id"]
    out.length = _whole(f"{where}.length", data["length"], 1, LENGTH_MAX)
    events = []
    for i, frame in enumerate(data["frames"]):
        events += _frame_events(f"{where}.frames[{i}]", frame, data["aim"])
    # pp_recipe_compile: by time, then member index; the stable sort keeps file order for the rest.
    events.sort(key=lambda ev: (ev.at, ev.index))
    out.events = events

    out.notes = []
    if data["aim"] == "at_marker" and any(f["angle"] != 0 for f in data["frames"]):
        out.notes.append("angle has no effect: aim is at_marker")
    if data.get("fx"):
        out.notes.append("fx is drawing only and is not simulated")
    blob = json.dumps([out.length, [ev.values() for ev in events]], separators=(",", ":"))
    out.fingerprint = hashlib.sha1(blob.encode()).hexdigest()
    return out


def _refuse_constant(name):
    raise RecipeError(f"{name} is not a number a recipe may use")


def read_file(path):
    """Every recipe object in a patterns file, by id, not yet validated."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f, parse_float=Fraction, parse_constant=_refuse_constant)
    if not isinstance(data, dict) or data.get("format") != 1 or data.get("kind") != "patterns":
        raise RecipeError(f"{path}: expected format 1, kind patterns")
    out = {}
    for p in data["patterns"]:
        if p["id"] in out:
            raise RecipeError(f"{path}: duplicate pattern id {p['id']}")
        out[p["id"]] = p
    return out


def load_pattern(path, pattern_id):
    found = read_file(path)
    if pattern_id not in found:
        raise RecipeError(f"{path}: no pattern {pattern_id!r}")
    return compile_pattern(found[pattern_id])
