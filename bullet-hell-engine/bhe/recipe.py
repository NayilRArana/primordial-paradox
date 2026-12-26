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
PATTERN_EXTRA = {"fx", "actor", "mode", "lines", "shifts"}
FRAME_EXTRA = {"sprite", "min_band", "warn", "moves", "fade", "unseen", "echo"}
MOVE_FIELDS = {"aim", "turn", "speed", "accel", "curve", "burst"}
BURST_FIELDS = {"aim", "angle", "accel", "curve", "keep", "sprite"}
MODES = ("free", "guard", "lines")
WEAPONS = ("trident", "boathook", "bident")
PLAYER_COORD = 2 ** 30
HERE_COORD = 2 ** 29
DEFAULT_LINES = (95, 120, 145)
ACT_FIELDS = {"after"}
ACT_EXTRA = {"pose", "face", "to", "over", "arc", "aim", "angle", "turn", "reach", "strike", "live", "body",
             "unseen", "fire", "shake"}


class RecipeError(ValueError):
    """The recipe is invalid."""


class Event:
    """One spawn. Mirrors the struct pp_recipe_event returns, with numbers already in engine units.

    angle is the whole direction of a fixed shot; fan is only this member's share of the spread, for an aimed one.
    """
    __slots__ = ("at", "index", "origin", "ox", "oy", "aim", "angle", "fan", "jitter", "speed", "accel", "curve",
                 "wobble", "wobble_turn", "size", "life", "warn", "program", "program_id", "fade", "unseen", "echo")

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
        if getattr(self, "fade", ()):
            out += list(self.fade)
        if getattr(self, "echo", ()):
            out += list(self.echo)
        return out


class Pattern:
    __slots__ = ("id", "band", "speed_mult", "length", "events", "notes", "fingerprint", "programs", "mode", "lines",
                 "shifts", "actor", "actor_at", "actor_face", "actor_pose", "actor_hands", "actor_length",
                 "actor_acts", "actor_weapon", "actor_sprite", "actor_foot", "actor_vanish", "echo_specs")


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


def _fade(where, frame):
    if "fade" not in frame:
        return ()
    fade = frame["fade"]
    fw = f"{where}.fade"
    _fields(fw, fade, {"solid", "faint"}, {"from"})
    solid = _whole(f"{fw}.solid", fade["solid"], 12, 240)
    faint = _whole(f"{fw}.faint", fade["faint"], 12, 240)
    start = _whole(f"{fw}.from", fade.get("from", 0), 0, solid + faint - 1)
    return (solid, faint, start)


def _unseen(where, frame):
    if "unseen" not in frame:
        return ()
    unseen = frame["unseen"]
    uw = f"{where}.unseen"
    _fields(uw, unseen, {"seen", "hidden"})
    seen = _whole(f"{uw}.seen", unseen["seen"], 8, LENGTH_MAX)
    hidden = _whole(f"{uw}.hidden", unseen["hidden"], 1, 45)
    return (seen, hidden)


def _echo(where, frame):
    if "echo" not in frame:
        return ()
    echo = frame["echo"]
    ew = f"{where}.echo"
    _fields(ew, echo, {"delay", "every", "size", "warn", "life"})
    return (_whole(f"{ew}.delay", echo["delay"], 30, 600),
            _whole(f"{ew}.every", echo["every"], 6, 120),
            _one_of(f"{ew}.size", echo["size"], SIZES),
            _whole(f"{ew}.warn", echo["warn"], 0, 90),
            _whole(f"{ew}.life", echo["life"], 12, 120))


def _lines(where, value):
    if not isinstance(value, list) or len(value) != 3:
        raise RecipeError(f"{where}: expected a list of three heights")
    heights = tuple(_whole(f"{where}[{i}]", h, 74, 166) for i, h in enumerate(value))
    if not heights[0] < heights[1] < heights[2]:
        raise RecipeError(f"{where}: heights must run top first, each one lower than the last")
    return heights


def _mode_int(where, value):
    return MODES.index(_one_of(where, value, MODES))


def _burst(where, burst, speed_mult, allow_from=False):
    allowed = BURST_FIELDS | ({"from"} if allow_from else frozenset())
    _fields(where, burst, {"count", "spread", "speed", "life", "size"}, allowed)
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
    out = (_whole(f"{where}.count", burst["count"], 1, 12),
           to_fixed(_number(f"{where}.spread", burst["spread"], 0, 360), fx.DEG),
           _scaled_speed(f"{where}.speed", burst["speed"], speed_mult),
           _whole(f"{where}.life", burst["life"], 4, LENGTH_MAX),
           _one_of(f"{where}.size", burst["size"], SIZES),
           aim, angle, accel, curve, 1 if keep else 0)
    if allow_from:
        from_code = _one_of(f"{where}.from", burst.get("from", "hand"), ("hand", "tip"))
        out += (1 if from_code == "tip" else 0,)
    return out


def _moves(where, frame, speed_mult, unseen=()):
    if "moves" not in frame:
        return ()
    moves = frame["moves"]
    if not isinstance(moves, list) or not 1 <= len(moves) <= 12:
        raise RecipeError(f"{where}.moves: expected a list of 1 to 12 steps")
    out = []
    due_age = 0
    for i, step in enumerate(moves):
        sw = f"{where}.moves[{i}]"
        _fields(sw, step, {"after"}, MOVE_FIELDS)
        after = -1 if step["after"] == "edge" else _whole(f"{sw}.after", step["after"], 0, LENGTH_MAX)
        if unseen:
            if after < 0:
                raise RecipeError(f"{where}.unseen: an edge step cannot come on an unseen frame")
            due_age += after
            if due_age % (unseen[0] + unseen[1]) >= unseen[0]:
                raise RecipeError(f"{where}.unseen: a moves step comes while the hazard is hidden")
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
    fade = _fade(where, frame)
    unseen = _unseen(where, frame)
    echo = _echo(where, frame)
    program = _moves(where, frame, speed_mult, unseen)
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
        ev.fade, ev.unseen, ev.echo = fade, unseen, echo
        events.append(ev)
    return events


def _point(where, value, xlo, xhi, ylo, yhi):
    _fields(where, value, {"x", "y"})
    return (to_fixed(_number(f"{where}.x", value["x"], xlo, xhi), fx.PX),
            to_fixed(_number(f"{where}.y", value["y"], ylo, yhi), fx.PX))


def _actor_coord(where, value, lo, hi):
    if value == "player":
        return PLAYER_COORD
    if value == "here":
        return HERE_COORD
    return to_fixed(_number(where, value, lo, hi), fx.PX)


def _bool_or_none(where, value):
    if not isinstance(value, bool):
        raise RecipeError(f"{where}: expected true or false")
    return 1 if value else 0


def _actor(where, actor, speed_mult):
    """Compile one actor. Returns the sim pieces plus the fingerprint piece.

    Compiled act layout: after, pose, face, to, over, arc, aim, angle, turn, reach, strike, live, body,
    unseen, fire, shake. Missing optional fields are None, except aim (0), arc (0 px) and shake (0). A fire
    burst is the usual burst tuple with a last code: 0 from the hand, 1 from the tip. The fingerprint piece
    drops body when an act does not say it, and drops unseen and shake, which only decide drawing.
    """
    aw = f"{where}.actor"
    _fields(aw, actor, {"at", "face", "pose", "poses", "length", "acts"}, {"sprite", "foot", "weapon", "vanish"})
    at = _point(f"{aw}.at", actor["at"], -100, 356, -100, 340)
    face = 1 if _one_of(f"{aw}.face", actor["face"], ("left", "right")) == "right" else 0
    raw_poses = actor["poses"]
    if not isinstance(raw_poses, dict) or not raw_poses:
        raise RecipeError(f"{aw}.poses: expected a non-empty object of poses")
    names = sorted(raw_poses)
    hands = []
    for name in names:
        pose = raw_poses[name]
        pw = f"{aw}.poses.{name}"
        _fields(pw, pose, {"hand"}, {"frames"})
        hands.append(_point(f"{pw}.hand", pose["hand"], -200, 200, -200, 200))
        if "frames" in pose:
            frames = pose["frames"]
            if isinstance(frames, list):
                if not frames or not all(isinstance(f, (str, int)) and not isinstance(f, bool) for f in frames):
                    raise RecipeError(f"{pw}.frames: expected a count or a non-empty list of frames")
            else:
                _whole(f"{pw}.frames", frames, 1, 900)
    pose_index = names.index(_one_of(f"{aw}.pose", actor["pose"], tuple(names)))
    length = _whole(f"{aw}.length", actor["length"], 1, 640) * fx.PX
    weapon = _one_of(f"{aw}.weapon", actor.get("weapon", "trident"), WEAPONS)
    sprite = actor.get("sprite")
    if sprite is not None and not isinstance(sprite, str):
        raise RecipeError(f"{aw}.sprite: expected a name")
    vanish = actor.get("vanish")
    if vanish is not None and not isinstance(vanish, str):
        raise RecipeError(f"{aw}.vanish: expected a name")
    foot = _point(f"{aw}.foot", actor["foot"], -200, 200, -200, 200) if "foot" in actor else None
    acts = actor["acts"]
    if not isinstance(acts, list) or not 1 <= len(acts) <= 120:
        raise RecipeError(f"{aw}.acts: expected a list of 1 to 120 acts")
    mult = Fraction(speed_mult)
    compiled = []
    fingerprint_acts = []
    for i, act in enumerate(acts):
        sw = f"{aw}.acts[{i}]"
        _fields(sw, act, ACT_FIELDS, ACT_EXTRA)
        after = _whole(f"{sw}.after", act["after"], 0, LENGTH_MAX)
        pose_i = names.index(_one_of(f"{sw}.pose", act["pose"], tuple(names))) if "pose" in act else None
        face_i = (1 if act["face"] == "right" else 0) if "face" in act else None
        if "face" in act:
            _one_of(f"{sw}.face", act["face"], ("left", "right"))
        to = None
        if "to" in act:
            raw_to = act["to"]
            if raw_to == "player":
                to = (PLAYER_COORD, PLAYER_COORD)
            elif raw_to == "here":
                to = (HERE_COORD, HERE_COORD)
            elif isinstance(raw_to, dict):
                _fields(f"{sw}.to", raw_to, {"x", "y"})
                to = (_actor_coord(f"{sw}.to.x", raw_to["x"], -100, 356),
                      _actor_coord(f"{sw}.to.y", raw_to["y"], -100, 340))
            else:
                raise RecipeError(f"{sw}.to: expected a point, player or here")
        if "to" in act and "over" not in act:
            raise RecipeError(f"{sw}.over: missing")
        if "over" in act and "to" not in act:
            raise RecipeError(f"{sw}.over: over only comes with to")
        if "arc" in act and "to" not in act:
            raise RecipeError(f"{sw}.arc: arc only comes with to")
        over = _whole(f"{sw}.over", act["over"], 1, 180) if "over" in act else None
        arc = _whole(f"{sw}.arc", act["arc"], 0, 160) * fx.PX if "arc" in act else 0
        if "aim" in act and "angle" in act:
            raise RecipeError(f"{sw}.aim: aim and angle cannot both be given")
        aim = _aim_flag(f"{sw}.aim", act["aim"]) if "aim" in act else 0
        angle = to_fixed(_number(f"{sw}.angle", act["angle"], 0, 359), fx.DEG) if "angle" in act else None
        turn = to_fixed(_number(f"{sw}.turn", act["turn"], -360, 360), fx.DEG) if "turn" in act else None
        reach = to_fixed(_number(f"{sw}.reach", act["reach"], 0, 320), fx.PX) if "reach" in act else None
        strike = None
        if "strike" in act:
            raw_strike = _whole(f"{sw}.strike", act["strike"], 1, 180)
            strike = max(1, fx.round_div(raw_strike * mult.denominator, mult.numerator))
        live = _bool_or_none(f"{sw}.live", act["live"]) if "live" in act else None
        body = _bool_or_none(f"{sw}.body", act["body"]) if "body" in act else None
        unseen = _bool_or_none(f"{sw}.unseen", act["unseen"]) if "unseen" in act else None
        shake = 0
        if "shake" in act:
            if isinstance(act["shake"], bool):
                shake = 1 if act["shake"] else 0
            else:
                shake = _whole(f"{sw}.shake", act["shake"], 0, 120)
        fire = _burst(f"{sw}.fire", act["fire"], mult, allow_from=True) if "fire" in act else None
        entry = (after, pose_i, face_i, to, over, arc, aim, angle, turn, reach, strike, live, body, unseen,
                 fire, shake)
        compiled.append(entry)
        fp = list(entry[:12])
        if body is not None:
            fp.append(body)
        fp.append(fire)
        fingerprint_acts.append(fp)
    hands_t = tuple(hands)
    sim = (at, face, pose_index, length, hands_t, tuple(compiled))
    drawing = {"weapon": weapon, "sprite": sprite, "foot": foot, "vanish": vanish}
    fp = [[at[0], at[1], face, pose_index, length], [list(h) for h in hands_t], fingerprint_acts]
    return sim, drawing, fp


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
    out.mode = _mode_int(f"{where}.mode", data.get("mode", "free"))
    if "lines" in data:
        if out.mode != 2:
            raise RecipeError(f"{where}.lines: lines only comes with mode lines")
        out.lines = _lines(f"{where}.lines", data["lines"])
    elif out.mode == 2:
        out.lines = DEFAULT_LINES
    else:
        out.lines = None
    out.shifts = ()
    if "shifts" in data:
        raw_shifts = data["shifts"]
        if not isinstance(raw_shifts, list) or not 1 <= len(raw_shifts) <= 6:
            raise RecipeError(f"{where}.shifts: expected a list of 1 to 6 shifts")
        compiled_shifts = []
        current_mode = out.mode
        previous_at = None
        for i, shift in enumerate(raw_shifts):
            sw = f"{where}.shifts[{i}]"
            _fields(sw, shift, {"at", "mode"}, {"lines"})
            at = _whole(f"{sw}.at", shift["at"], 0, LENGTH_MAX)
            if i == 0 and at < 60:
                raise RecipeError(f"{sw}.at: the first shift comes at 60 or later")
            if previous_at is not None and at < previous_at + 90:
                raise RecipeError(f"{sw}.at: each shift comes at least 90 ticks after the one before")
            shift_mode = _mode_int(f"{sw}.mode", shift["mode"])
            if shift_mode == current_mode:
                raise RecipeError(f"{sw}.mode: each shift has to change the mode")
            if shift_mode == 2:
                shift_lines = _lines(f"{sw}.lines", shift["lines"]) if "lines" in shift else DEFAULT_LINES
            elif "lines" in shift:
                raise RecipeError(f"{sw}.lines: lines only comes with a shift to lines")
            else:
                shift_lines = None
            compiled_shifts.append((at, shift_mode, shift_lines))
            current_mode = shift_mode
            previous_at = at
        out.shifts = tuple(compiled_shifts)
    out.actor = None
    out.actor_at = out.actor_face = out.actor_pose = out.actor_hands = None
    out.actor_length = 0
    out.actor_acts = ()
    out.actor_weapon = "trident"
    out.actor_sprite = None
    out.actor_foot = None
    out.actor_vanish = None
    actor_fp = None
    if "actor" in data:
        sim, drawing, actor_fp = _actor(where, data["actor"], out.speed_mult)
        out.actor = sim
        out.actor_at, out.actor_face, out.actor_pose, out.actor_length, out.actor_hands, out.actor_acts = sim
        out.actor_weapon = drawing["weapon"]
        out.actor_sprite = drawing["sprite"]
        out.actor_foot = drawing["foot"]
        out.actor_vanish = drawing["vanish"]
    events = []
    out.programs = [()]          # programs[0] is no program; a frame with moves takes the next number, in file order
    for i, frame in enumerate(data["frames"]):
        events += _frame_events(f"{where}.frames[{i}]", frame, data["aim"], out.band, out.speed_mult, out.programs)
    # pp_recipe_compile: by time, then member index; the stable sort keeps file order for the rest.
    events.sort(key=lambda ev: (ev.at, ev.index))
    out.events = events
    specs = []
    for ev in events:
        if getattr(ev, "echo", ()) and ev.echo not in specs:
            specs.append(ev.echo)
    out.echo_specs = tuple(specs)

    out.notes = []
    if data["aim"] == "at_marker" and any(f["angle"] != 0 for f in data["frames"]):
        out.notes.append("angle has no effect: aim is at_marker")
    if data.get("fx"):
        out.notes.append("fx is drawing only and is not simulated")
    blob_data = [out.length, [ev.values() for ev in events]]
    if out.shifts:
        blob_data.append([[at, mode, list(lines) if lines is not None else None] for at, mode, lines in out.shifts])
    if out.mode != 0:
        blob_data.append([out.mode, list(out.lines) if out.lines is not None else None])
    if actor_fp is not None:
        blob_data.append(actor_fp)
    blob = json.dumps(blob_data, separators=(",", ":"))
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
