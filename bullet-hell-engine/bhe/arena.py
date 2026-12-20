"""The dodge arena on a fixed tick, in whole numbers. Rules and order of work are those of pp_dodge_arena.gml and
pp_dodge_recipe.gml, with aimed shots fixed as gamemaker/fix_aim.py fixes them in the game.

Positions are top-left corners in 1/256 px, in the 256 by 240 frame. One call to step() is one tick, 1/60 s in the game.
"""

import hashlib
import struct

from . import fixed as fx

# The same numbers as the PP_ macros in pp_config.gml; tests/test_gml_parity.py compares them.
ARENA_W, ARENA_H, ARENA_CX, ARENA_CY = 160, 100, 128, 120
MARKER_SIZE, MARKER_SPEED = 8, 2
HITBOX_INSET, SPAWN_EXCLUSION = 2, 24
INVULN_STEPS, WARN_STEPS, CAP_STEPS = 30, 12, 900
OUTSIDE_STEPS = 12      # a literal in pp_arena_move_hazards

X1 = (ARENA_CX - ARENA_W // 2) * fx.PX
Y1 = (ARENA_CY - ARENA_H // 2) * fx.PX
X2 = X1 + ARENA_W * fx.PX
Y2 = Y1 + ARENA_H * fx.PX
# Movers start with half a unit in hand, so a position is always the nearest unit and never the one below.
HALF_UNIT = fx.SUB // 2
CX, CY = ARENA_CX * fx.PX, ARENA_CY * fx.PX
MARKER_HALF = MARKER_SIZE * fx.PX // 2
MARKER_HIT = MARKER_HALF - HITBOX_INSET * fx.PX
MARKER_MAX_X, MARKER_MAX_Y = X2 - MARKER_SIZE * fx.PX, Y2 - MARKER_SIZE * fx.PX
EXCLUSION = SPAWN_EXCLUSION * fx.PX

# One tick of input is a bit mask. Opposite directions cancel.
LEFT, RIGHT, UP, DOWN = 1, 2, 4, 8
STRAIGHT = MARKER_SPEED * fx.VEL_PX
DIAGONAL = 92682        # STRAIGHT / sqrt(2): a diagonal is no faster than a straight line (spec 02)
FULL_RATE = 65536       # the player's speed when no status effect changes it
VEL_DIV = fx.SPEED_PX * fx.TRIG_ONE // fx.VEL_PX
SWING_DIV = 256 * fx.TRIG_ONE


class Hazard:
    """ux, uy is the direction it left in; turn is how far it has curved since; dx, dy is where it heads now."""
    __slots__ = ("x", "y", "rx", "ry", "vx", "vy", "ux", "uy", "dx", "dy", "turn", "curve", "speed", "accel", "wobble",
                 "wobble_turn", "size", "life", "age", "outside_steps", "warn", "program", "next_step", "mark", "inside")

    def set_velocity(self):
        self.vx = fx.round_div(self.speed * self.dx, VEL_DIV)
        self.vy = fx.round_div(self.speed * self.dy, VEL_DIV)

    def place(self):
        """pp_arena_hazard_pos: where it is drawn and where it hits, which is off its path when it wobbles.

        Wobble sways sideways to the heading by amp * sin(age * 360 / period degrees), at the stated period.
        """
        if self.wobble == 0:
            return self.x, self.y
        _, s = fx.cos_sin(self.age * self.wobble_turn)
        swing = fx.round_div(self.wobble * s, 65536)                    # 1/65536 px
        return self.x + fx.round_div(swing * self.dy, SWING_DIV), self.y - fx.round_div(swing * self.dx, SWING_DIV)


class Arena:
    """pp_arena_new plus pp_recipe_begin: one phase of one pattern."""
    __slots__ = ("pattern", "rng", "tick", "warn_steps", "x", "y", "rx", "ry", "inv", "hits", "elapsed", "cursor",
                 "emitter_done", "ended", "cleared", "capped", "hazards", "legacy")

    def __init__(self, pattern, seed):
        self.pattern = pattern
        self.rng = fx.rng_seed(seed)
        self.tick = 0
        self.warn_steps = WARN_STEPS
        self.x, self.y = CX - MARKER_HALF, CY - MARKER_HALF
        self.rx = self.ry = HALF_UNIT
        self.inv = 0
        self.hits = 0
        self.elapsed = 0
        self.cursor = 0
        self.emitter_done = self.ended = self.cleared = self.capped = False
        self.hazards = []
        self.legacy = 0          # 1 while a format 2 recording is played back: old wobble turn and old hash layout

    def step(self, mask, rate=FULL_RATE):
        """pp_arena_step. Returns True on the tick a hit lands. Does nothing once the phase has ended.

        rate is the player's speed in 1/65536 of normal: a status effect such as Tipsy (50 percent) changes it.
        """
        if self.ended:
            return False
        self.tick += 1
        if self.warn_steps > 0:
            self.warn_steps -= 1
            return False

        self._move_marker(mask, rate)
        self._emit()
        self._move_hazards()
        hit = self.inv == 0 and self._overlaps()
        if hit:
            self.hits += 1
            self.inv = INVULN_STEPS
        if self.inv > 0:
            self.inv -= 1

        self.capped = self.tick >= CAP_STEPS
        if self.capped or (self.emitter_done and not self.hazards):
            self.ended = True
            self.cleared = self.hits == 0 and not self.capped
        return hit

    def _move_marker(self, mask, rate):
        sx = (1 if mask & RIGHT else 0) - (1 if mask & LEFT else 0)
        sy = (1 if mask & DOWN else 0) - (1 if mask & UP else 0)
        speed = fx.round_div((DIAGONAL if sx != 0 and sy != 0 else STRAIGHT) * rate, FULL_RATE)
        self.x, self.rx = _clamp(*_advance(self.x, self.rx, sx * speed), X1, MARKER_MAX_X)
        self.y, self.ry = _clamp(*_advance(self.y, self.ry, sy * speed), Y1, MARKER_MAX_Y)

    def _emit(self):
        """pp_recipe_step."""
        if self.emitter_done:
            return
        events = self.pattern.events
        while self.cursor < len(events) and events[self.cursor].at <= self.elapsed:
            self._spawn(events[self.cursor])
            self.cursor += 1
        self.elapsed += 1
        if self.elapsed >= self.pattern.length and self.cursor >= len(events):
            self.emitter_done = True

    def _origin(self, ev):
        """pp_recipe_origin_point. Draws from the random stream exactly when the GML does."""
        size = ev.size * fx.PX
        if ev.origin == "point":
            return ev.ox, ev.oy
        if ev.origin == "centre":
            return CX, CY
        self.rng = fx.rng_next(self.rng)
        if ev.origin == "top":
            return fx.rng_range(self.rng, X1, X2), Y1 - size
        if ev.origin == "bottom":
            return fx.rng_range(self.rng, X1, X2), Y2 + size
        if ev.origin == "left":
            return X1 - size, fx.rng_range(self.rng, Y1, Y2)
        if ev.origin == "right":
            return X2 + size, fx.rng_range(self.rng, Y1, Y2)
        corner = fx.rng_int(self.rng, 0, 3)
        return (X1 - size if corner in (0, 2) else X2 + size), (Y1 - size if corner < 2 else Y2 + size)

    def _spawn(self, ev):
        """pp_recipe_spawn: origin, exclusion push, aim, then jitter."""
        x, y = self._origin(ev)
        mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
        x, y = _fit_spawn(x, y, ev.size * fx.PX // 2, mx, my)
        hz = Hazard()
        hz.x, hz.y, hz.rx, hz.ry = x, y, HALF_UNIT, HALF_UNIT
        off = 0
        if ev.jitter > 0:
            self.rng = fx.rng_next(self.rng)
            off = -fx.rng_range(self.rng, -ev.jitter, ev.jitter)            # GameMaker directions turn the other way
        if ev.aim:
            # Centre to centre, then turned by this member's place in the fan. The push keeps the two 24 px apart.
            half = ev.size * fx.PX // 2
            hz.ux, hz.uy = fx.rotate(*_aim_dir(x + half, y + half, mx, my), ev.fan + off)
        else:
            hz.ux, hz.uy = fx.cos_sin(ev.angle + off)
        hz.dx, hz.dy, hz.turn, hz.curve = hz.ux, hz.uy, 0, ev.curve
        hz.speed, hz.accel = ev.speed, ev.accel
        hz.set_velocity()
        if self.legacy and ev.wobble_turn:
            period = fx.round_div(360 * fx.DEG, ev.wobble_turn)
            hz.wobble, hz.wobble_turn = ev.wobble, (2 * fx.WOBBLE_TURN + period) // (2 * period) if period else ev.wobble_turn
        else:
            hz.wobble, hz.wobble_turn = ev.wobble, ev.wobble_turn
        hz.size, hz.life, hz.age, hz.outside_steps = ev.size, ev.life, 0, 0
        hz.warn, hz.program = getattr(ev, "warn", 0), getattr(ev, "program_id", 0)
        hz.next_step, hz.mark = 0, 0
        hz.inside = 1 if _centre_inside(x + ev.size * fx.PX // 2, y + ev.size * fx.PX // 2) else 0
        self.hazards.append(hz)

    def _program(self, hz):
        pid = getattr(hz, "program", 0)
        programs = getattr(self.pattern, "programs", None)
        return programs[pid] if programs and 0 <= pid < len(programs) else ()

    def _burst_pieces(self, parent, burst):
        count, spread, speed, life, size, aim, angle, accel, curve, _keep = burst
        half = parent.size * fx.PX // 2
        cx, cy = parent.x + half, parent.y + half
        if aim:
            mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
            base = _aim_dir(cx, cy, mx, my) or (parent.dx, parent.dy)
        elif angle >= 0:
            base = fx.cos_sin(angle)
        else:
            base = (parent.dx, parent.dy)
        out = []
        for m in range(count):
            fan = fx.round_div((2 * m - (count - 1)) * spread, 2 * (count - 1)) if count > 1 else 0
            hz = Hazard()
            phalf = size * fx.PX // 2
            hz.x, hz.y, hz.rx, hz.ry = cx - phalf, cy - phalf, HALF_UNIT, HALF_UNIT
            hz.ux, hz.uy = fx.rotate(base[0], base[1], fan)
            hz.dx, hz.dy, hz.turn, hz.curve = hz.ux, hz.uy, 0, curve
            hz.speed, hz.accel, hz.wobble, hz.wobble_turn = speed, accel, 0, 0
            hz.set_velocity()
            hz.size, hz.life, hz.age, hz.outside_steps = size, life, 0, 0
            hz.warn, hz.program, hz.next_step, hz.mark = 0, 0, 0, 0
            hz.inside = 1 if _centre_inside(cx, cy) else 0
            out.append(hz)
        return out

    def _move_hazards(self):
        """pp_arena_move_hazards. Each hazard first takes the steps of its to-do list that are due, in order.

        A timed step is due when age - mark reaches its after. An edge step is due when the centre is outside the box
        after having been inside; the centre is put back on the edge. Burst pieces are added after every hazard has
        moved, so they first move next tick. Without keep in a burst, the hazard that burst ends there.
        """
        keep, born = [], []
        for hz in self.hazards:
            program, took, dead = self._program(hz), False, False
            while getattr(hz, "next_step", 0) < len(program):
                after, aim, turn, speed, accel, curve, burst = program[hz.next_step]
                if after < 0:
                    half = hz.size * fx.PX // 2
                    cx, cy = hz.x + half, hz.y + half
                    if _centre_inside(cx, cy):
                        hz.inside = 1
                    if not hz.inside or _centre_inside(cx, cy):
                        break
                    hz.x += min(max(cx, X1), X2 - 1) - cx
                    hz.y += min(max(cy, Y1), Y2 - 1) - cy
                    hz.inside = 1
                elif hz.age - hz.mark < after:
                    break
                hz.next_step += 1
                hz.mark = hz.age
                took = True
                if aim or turn is not None:
                    if aim:
                        half = hz.size * fx.PX // 2
                        aimed = _aim_dir(hz.x + half, hz.y + half, self.x + MARKER_HALF, self.y + MARKER_HALF)
                        if aimed is not None:
                            hz.ux, hz.uy = aimed
                    if turn is not None:
                        hz.ux, hz.uy = fx.rotate(hz.ux, hz.uy, turn)
                    hz.turn = 0
                    hz.dx, hz.dy = hz.ux, hz.uy
                if speed is not None:
                    hz.speed = speed
                if accel is not None:
                    hz.accel = accel
                if curve is not None:
                    hz.curve = curve
                if burst is not None:
                    born += self._burst_pieces(hz, burst)
                    if not burst[9]:
                        dead = True
                        break
            if dead:
                continue
            if hz.accel != 0 or hz.curve != 0:
                hz.speed = max(0, hz.speed + hz.accel)
                hz.turn += hz.curve
                hz.dx, hz.dy = fx.rotate(hz.ux, hz.uy, hz.turn)
                hz.set_velocity()
            elif took:
                hz.set_velocity()
            hz.x, hz.rx = _advance(hz.x, hz.rx, hz.vx)
            hz.y, hz.ry = _advance(hz.y, hz.ry, hz.vy)
            hz.age += 1
            size = hz.size * fx.PX
            if hz.x + size < X1 or hz.x > X2 or hz.y + size < Y1 or hz.y > Y2:
                hz.outside_steps += 1
            else:
                hz.outside_steps = 0
            if _centre_inside(hz.x + size // 2, hz.y + size // 2):
                hz.inside = 1
            if hz.age < hz.life and hz.outside_steps <= OUTSIDE_STEPS:
                keep.append(hz)
        self.hazards = keep + born

    def _overlaps(self):
        """pp_arena_check_hit: centre distance strictly below the sum of the inset half sizes, on both axes."""
        mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
        for hz in self.hazards:
            warn = getattr(hz, "warn", 0)
            if warn and getattr(hz, "age", 0) <= warn:
                continue
            half = hz.size * fx.PX // 2
            reach = half - HITBOX_INSET * fx.PX + MARKER_HIT
            x, y = hz.place()
            if abs(x + half - mx) < reach and abs(y + half - my) < reach:
                return True
        return False

    def telegraphs(self):
        """What a window or wire drawing can warn about, without deciding anything.

        Each live hazard gets warn_left (ticks it still cannot hit, 0 once it can), burst_in (ticks until its next
        burst step is due, -1 for none and -2 for a burst waiting on the edge), and standing (speed is 0). Each event
        still to spawn from a known point or the centre gets spawn_in, its place and its warn, so a closing box can
        be drawn before it appears. Edge and corner spawns are not listed: their place is drawn from the random
        stream only when they spawn.
        """
        out = []
        for ev in self.pattern.events[self.cursor:]:
            spawn_in = ev.at - self.elapsed
            if spawn_in > 40:
                break
            if ev.origin == "point":
                x, y = ev.ox, ev.oy
            elif ev.origin == "centre":
                x, y = CX, CY
            else:
                continue
            out.append({"kind": "spawn", "x": x, "y": y, "size": ev.size * fx.PX, "warn_left": getattr(ev, "warn", 0),
                        "spawn_in": spawn_in, "burst_in": -1, "standing": False})
        for hz in self.hazards:
            burst_in = -1
            program = self._program(hz)
            if getattr(hz, "next_step", 0) < len(program):
                step = program[hz.next_step]
                burst_in = -2 if step[0] < 0 else hz.mark + step[0] - hz.age
                if step[6] is None:
                    burst_in = -1
            out.append({"kind": "hazard", "x": hz.x, "y": hz.y, "size": hz.size * fx.PX,
                        "warn_left": max(0, getattr(hz, "warn", 0) - hz.age), "spawn_in": -1,
                        "burst_in": burst_in, "standing": hz.speed == 0})
        return out

    def state_values(self, legacy=False):
        """Everything that decides what happens next, as whole numbers, in the order the hash reads them.

        legacy=True gives the format 2 layout: each hazard without warn, program, next step, mark and inside, for
        playing back a recording made before warn and moves were in the hash.
        """
        out = [self.rng, self.tick, self.warn_steps, self.x, self.y, self.rx, self.ry, self.inv, self.hits,
               self.elapsed, self.cursor, int(self.emitter_done), int(self.ended), int(self.cleared),
               int(self.capped), len(self.hazards)]
        names = Hazard.__slots__[:20] if legacy else Hazard.__slots__
        for h in self.hazards:
            out += [getattr(h, name) for name in names]
        return out

    def state_hash(self, legacy=False):
        """First 16 hex digits of SHA-1 over one u32 and then s32 values, little endian.

        GML: buffer_write with buffer_u32 then buffer_s32, buffer_sha1, string_copy(hash, 1, 16).
        """
        values = self.state_values(legacy)
        return hashlib.sha1(struct.pack(f"<I{len(values) - 1}i", *values)).hexdigest()[:16]


def _advance(pos, rem, vel):
    """Move one axis by a velocity, carrying what is smaller than a position unit."""
    total = rem + vel
    whole = total // fx.SUB
    return pos + whole, total - whole * fx.SUB


def _clamp(pos, rem, lo, hi):
    if pos < lo:
        return lo, HALF_UNIT
    if pos >= hi:
        return hi, HALF_UNIT
    return pos, rem


def _aim_dir(cx, cy, mx, my):
    """A direction in TRIG_ONE units from one centre to another, or None when the centres coincide."""
    dx, dy = mx - cx, my - cy
    d = fx.length(dx, dy)
    if d == 0:
        return None
    return fx.round_div(dx * 256 * fx.TRIG_ONE, d), fx.round_div(dy * 256 * fx.TRIG_ONE, d)


def _centre_inside(cx, cy):
    return X1 <= cx < X2 and Y1 <= cy < Y2


def _fit_spawn(x, y, half, mx, my):
    """pp_arena_fit_spawn: push a spawn inside the exclusion radius out to it, directly away from the marker."""
    dx, dy = x + half - mx, y + half - my
    if dx * dx + dy * dy >= EXCLUSION * EXCLUSION:
        return x, y
    if dx == 0 and dy == 0:
        return x, y - EXCLUSION
    d = fx.length(dx, dy)
    return (mx + fx.ceil_away_div(EXCLUSION * dx * 256, d) - half,
            my + fx.ceil_away_div(EXCLUSION * dy * 256, d) - half)
