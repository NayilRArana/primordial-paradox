"""Load a pattern recipe in the game's own format (data/patterns/all.json) and compile it to whole-number spawn events.

Every field that can move a hazard is simulated. Anything unknown or out of range is refused with the field named.
Decimals are read as exact fractions, so no float enters the engine.
"""

import hashlib
import json
from fractions import Fraction

from . import fixed as fx

LENGTH_MAX = 900
SPEED_MAX = 4
BAND_MAX = 2
SPEED_MULT_MAX = Fraction(13, 10)      # pp_battle_mercy_intensity clamps to this
SIZES = (8, 16, 32)
ORIGINS = ("top", "bottom", "left", "right", "centre", "corner")
SHAPES = ("rain", "wall", "ring", "fan", "spiral", "sweep", "pincer", "lob")
AIMS = ("fixed", "at_marker")

PATTERN_FIELDS = {"id", "name", "shape", "length", "aim", "max_concurrent", "frames"}
FRAME_FIELDS = {"at", "count", "spread", "origin", "speed", "angle", "accel", "curve", "life", "size", "delay",
                "jitter_angle", "wobble"}
# Fields the GML reads only to draw, or never reads. They cannot move a hazard.
PATTERN_EXTRA = {"fx"}
FRAME_EXTRA = {"sprite", "min_band", "warn", "moves"}
MOVE_FIELDS = {"aim", "turn", "speed", "accel", "curve", "burst"}
BURST_FIELDS = {"aim", "angle", "accel", "curve", "keep", "sprite"}


class RecipeError(ValueError):
    """The recipe is invalid."""


class Event:
    """One spawn. Mirrors the struct pp_recipe_event returns, with numbers already in engine units.

    angle is the whole direction of a fixed shot; fan is only this member's share of the spread, for an aimed one.
    """
    __slots__ = ("at", "index", "origin", "ox", "oy", "aim", "angle", "fan", "jitter", "speed", "accel", "curve",
                 "wobble", "wobble_turn", "size", "life", "warn", "program", "program_id")

    def values(self):
        # warn and program are gained at the end only when a frame uses them, so older patterns keep their fingerprints.
        # program_id only numbers the program for the arena hash; the program itself carries the behaviour.
        out = [getattr(self, name) for name in self.__slots__[:16]]
        if self.wobble == 0 and self.wobble_turn:
            # With no wobble the turn does nothing. Write the value older recordings were fingerprinted with, derived
            # back from the stated period, so those fingerprints still stand. A wobbling pattern uses the sway turn.
            period = fx.round_div(360 * fx.DEG, self.wobble_turn)
            if period:
                out[13] = (2 * fx.WOBBLE_TURN + period) // (2 * period)
        if self.warn or self.program:
            out += [self.warn, self.program]
        return out


class Pattern:
    __slots__ = ("id", "band", "speed_mult", "length", "events", "notes", "fingerprint", "programs")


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


def to_fixed(value, one):
    """A recipe number in engine units, nearest. GML: floor(value * one + 0.5)."""
    value = Fraction(value)
    return (2 * value.numerator * one + value.denominator) // (2 * value.denominator)


def _aim_flag(where, value):
    if value is True or value == "at_marker":
        return 1
    raise RecipeError(f"{where}: expected true or at_marker")


def _scaled_speed(where, value, speed_mult):
    return to_fixed(min(Fraction(SPEED_MAX), _number(where, value, 0, SPEED_MAX) * speed_mult), fx.SPEED_PX)


def _burst(where, burst, speed_mult):
    _fields(where, burst, {"count", "spread", "speed", "life", "size"}, BURST_FIELDS)
    if "aim" in burst and "angle" in burst:
        raise RecipeError(f"{where}.aim: aim and angle cannot both be given")
    aim = _aim_flag(f"{where}.aim", burst["aim"]) if "aim" in burst else 0
    angle = to_fixed(_number(f"{where}.angle", burst["angle"], 0, 359), fx.DEG) if "angle" in burst else -1
    accel = to_fixed(_number(f"{where}.accel", burst.get("accel", 0), Fraction(-1, 20), Fraction(1, 20)), fx.SPEED_PX)
    curve = to_fixed(_number(f"{where}.curve", burst.get("curve", 0), -6, 6), fx.DEG)
    keep = burst.get("keep", False)
    if not isinstance(keep, bool):
        raise RecipeError(f"{where}.keep: expected true or false")
    if "sprite" in burst and not isinstance(burst["sprite"], str):
        raise RecipeError(f"{where}.sprite: expected a name")
    return (_whole(f"{where}.count", burst["count"], 1, 12),
            to_fixed(_number(f"{where}.spread", burst["spread"], 0, 360), fx.DEG),
            _scaled_speed(f"{where}.speed", burst["speed"], speed_mult),
            _whole(f"{where}.life", burst["life"], 4, LENGTH_MAX),
            _one_of(f"{where}.size", burst["size"], SIZES),
            aim, angle, accel, curve, 1 if keep else 0)


def _moves(where, frame, speed_mult):
    if "moves" not in frame:
        return ()
    moves = frame["moves"]
    if not isinstance(moves, list) or not 1 <= len(moves) <= 12:
        raise RecipeError(f"{where}.moves: expected a list of 1 to 12 steps")
    out = []
    for i, step in enumerate(moves):
        sw = f"{where}.moves[{i}]"
        _fields(sw, step, {"after"}, MOVE_FIELDS)
        after = -1 if step["after"] == "edge" else _whole(f"{sw}.after", step["after"], 0, LENGTH_MAX)
        aim = _aim_flag(f"{sw}.aim", step["aim"]) if "aim" in step else 0
        turn = to_fixed(_number(f"{sw}.turn", step["turn"], -360, 360), fx.DEG) if "turn" in step else None
        speed = _scaled_speed(f"{sw}.speed", step["speed"], speed_mult) if "speed" in step else None
        accel = (to_fixed(_number(f"{sw}.accel", step["accel"], Fraction(-1, 20), Fraction(1, 20)), fx.SPEED_PX)
                 if "accel" in step else None)
        curve = to_fixed(_number(f"{sw}.curve", step["curve"], -6, 6), fx.DEG) if "curve" in step else None
        burst = _burst(f"{sw}.burst", step["burst"], speed_mult) if "burst" in step else None
        out.append((after, aim, turn, speed, accel, curve, burst))
    return tuple(out)


def _frame_events(where, frame, aim, band, speed_mult, programs):
    _fields(where, frame, FRAME_FIELDS, FRAME_EXTRA)
    at = _whole(f"{where}.at", frame["at"], 0, LENGTH_MAX - 1)
    count = _whole(f"{where}.count", frame["count"], 1, 24)
    delay = _whole(f"{where}.delay", frame["delay"], 0, 12)
    life = _whole(f"{where}.life", frame["life"], 4, LENGTH_MAX)
    size = _one_of(f"{where}.size", frame["size"], SIZES)
    speed = _number(f"{where}.speed", frame["speed"], 0, SPEED_MAX)
    angle = to_fixed(_number(f"{where}.angle", frame["angle"], 0, 359), fx.DEG)
    spread = to_fixed(_number(f"{where}.spread", frame["spread"], 0, 360), fx.DEG)
    accel = to_fixed(_number(f"{where}.accel", frame["accel"], Fraction(-1, 20), Fraction(1, 20)), fx.SPEED_PX)
    curve = to_fixed(_number(f"{where}.curve", frame["curve"], -6, 6), fx.DEG)
    jitter = to_fixed(_number(f"{where}.jitter_angle", frame["jitter_angle"], 0, 180), fx.DEG)
    _fields(f"{where}.wobble", frame["wobble"], {"amp", "period"})
    wobble = to_fixed(_number(f"{where}.wobble.amp", frame["wobble"]["amp"], 0, 8), fx.PX)
    period = Fraction(_number(f"{where}.wobble.period", frame["wobble"]["period"], 10, 120))
    warn = _whole(f"{where}.warn", frame.get("warn", 0), 0, 90)
    program = _moves(where, frame, speed_mult)
    program_id = 0
    if program:
        program_id = len(programs)
        programs.append(program)

    origin = frame["origin"]
    ox = oy = 0
    if isinstance(origin, dict):
        _fields(f"{where}.origin", origin, {"x", "y"})
        ox = to_fixed(_number(f"{where}.origin.x", origin["x"], 0, 256), fx.PX)
        oy = to_fixed(_number(f"{where}.origin.y", origin["y"], 0, 240), fx.PX)
        origin = "point"
    else:
        _one_of(f"{where}.origin", origin, ORIGINS)
    if _whole(f"{where}.min_band", frame.get("min_band", 0), 0, BAND_MAX) > band:
        return []

    events = []
    for member in range(count):
        ev = Event()
        ev.at, ev.index = at + member * delay, member
        ev.origin, ev.ox, ev.oy = origin, ox, oy
        ev.aim = aim == "at_marker"
        ev.fan = fx.round_div((2 * member - (count - 1)) * spread, 2 * (count - 1)) if count > 1 else 0
        ev.angle, ev.jitter = angle + ev.fan, jitter
        ev.speed = to_fixed(min(Fraction(SPEED_MAX), speed * speed_mult), fx.SPEED_PX)
        ev.accel, ev.curve = accel, curve
        # Sway at the stated period: 360 / period degrees a tick. At amp 0 the turn has no effect and values() writes
        # the older compiled value instead, so fingerprints of unwobbling patterns still stand.
        ev.wobble, ev.wobble_turn = wobble, to_fixed(Fraction(360 * period.denominator, period.numerator), fx.DEG)
        ev.size, ev.life = size, life
        ev.warn, ev.program, ev.program_id = warn, program, program_id
        events.append(ev)
    return events


def compile_pattern(data, band=0, speed_mult=1):
    """Validate one recipe object and return its Pattern, as the arena plays it at one mercy band.

    band drops every group whose min_band is above it, and speed_mult scales every speed up to the 4 px limit.
    """
    where = f"pattern {data['id']}" if isinstance(data, dict) and "id" in data else "pattern"
    _fields(where, data, PATTERN_FIELDS, PATTERN_EXTRA)
    _one_of(f"{where}.shape", data["shape"], SHAPES)
    _one_of(f"{where}.aim", data["aim"], AIMS)
    _whole(f"{where}.max_concurrent", data["max_concurrent"], 1, 24)
    if not isinstance(data["frames"], list) or not data["frames"]:
        raise RecipeError(f"{where}.frames: expected a non-empty list")

    out = Pattern()
    out.id = data["id"]
    out.band = _whole("band", band, 0, BAND_MAX)
    out.speed_mult = _number("speed_mult", speed_mult, 1, SPEED_MULT_MAX)
    out.length = _whole(f"{where}.length", data["length"], 1, LENGTH_MAX)
    events = []
    out.programs = [()]          # programs[0] is no program; a frame with moves takes the next number, in file order
    for i, frame in enumerate(data["frames"]):
        events += _frame_events(f"{where}.frames[{i}]", frame, data["aim"], out.band, out.speed_mult, out.programs)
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


def load_pattern(path, pattern_id, band=0, speed_mult=1):
    found = read_file(path)
    if pattern_id not in found:
        raise RecipeError(f"{path}: no pattern {pattern_id!r}")
    return compile_pattern(found[pattern_id], band, speed_mult)
