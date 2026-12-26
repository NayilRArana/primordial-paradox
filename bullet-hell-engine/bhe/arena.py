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
KEY = 16
POWER_KINDS = {"flash": 1, "tide": 2, "helm": 3, "slow": 4}
POWER_RATES = {1: 8, 2: 6, 3: 4, 4: 4}
MODE_FREE, MODE_GUARD, MODE_LINES = 0, 1, 2
DEFAULT_LINES = (95, 120, 145)
GLIDE_STEPS = 16
HOP_STEPS = 5
FLASH_TRAVEL_STEPS = 4
FLASH_STEPS = 16
FLASH_GUARD_STEPS = 14
TIDE_STEPS = 40
TIDE_GUARD_STEPS = 180
HELM_STEPS = 75
SLOW_STEPS = 120
TIDE_VEL_START = 229376
TIDE_VEL_TARGET = 180224
FLASH_VEL_STRAIGHT = 655360
FLASH_VEL_DIAGONAL = 463410
STRAIGHT = MARKER_SPEED * fx.VEL_PX
DIAGONAL = 92682        # STRAIGHT / sqrt(2): a diagonal is no faster than a straight line (spec 02)
FULL_RATE = 65536       # the player's speed when no status effect changes it
VEL_DIV = fx.SPEED_PX * fx.TRIG_ONE // fx.VEL_PX
SWING_DIV = 256 * fx.TRIG_ONE


class Hazard:
    """ux, uy is the direction it left in; turn is how far it has curved since; dx, dy is where it heads now."""
    __slots__ = ("x", "y", "rx", "ry", "vx", "vy", "ux", "uy", "dx", "dy", "turn", "curve", "speed", "accel", "wobble",
                 "wobble_turn", "size", "life", "age", "outside_steps", "warn", "program", "next_step", "mark", "inside",
                 "fade_solid", "fade_faint", "fade_from", "unseen_seen", "unseen_hidden")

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


ENEMY_HASH_NAMES = ("x", "y", "pose", "face", "next_act", "mark", "clock", "x0", "y0", "x1", "y1", "arc", "over",
                    "went", "ux", "uy", "turn", "turn0", "turn1", "reach", "reach0", "reach1", "strike", "struck",
                    "live", "body")
HAZARD_BASE_NAMES = Hazard.__slots__[:25]


class Enemy:
    """The actor beside the box. x, y is its feet. live and body are 0 or 1. unseen and shake only decide drawing."""
    __slots__ = ENEMY_HASH_NAMES + ("unseen", "shake")


class Arena:
    """pp_arena_new plus pp_recipe_begin: one phase of one pattern."""
    __slots__ = ("pattern", "rng", "tick", "warn_steps", "x", "y", "rx", "ry", "inv", "hits", "elapsed", "cursor",
                 "emitter_done", "ended", "cleared", "capped", "hazards", "legacy", "mode", "lines", "facing", "line",
                 "hop_left", "hop_from_y", "hop_to_y", "prev_dir", "stopped", "face_stamp", "last_stop_tick",
                 "last_stop_gap", "shift", "glide", "from_x", "from_y", "glide_tx", "glide_ty", "enemy", "trail",
                 "power_kind", "power_charge", "power_left", "power_prev_key", "power_aiming", "power_last_dir",
                 "power_vx", "power_vy", "power_line", "power_fresh", "power_wave_x", "power_wave_y",
                 "power_wave_age", "flash_from_x", "flash_from_y", "flash_tx", "flash_ty")

    def __init__(self, pattern, seed, power=None):
        if power is not None and (not isinstance(power, str) or power not in POWER_KINDS):
            raise ValueError(f"power: expected flash, tide, helm, slow or none, got {power!r}")
        self.pattern = pattern
        self.rng = fx.rng_seed(seed)
        self.tick = 0
        self.warn_steps = WARN_STEPS
        self.mode = getattr(pattern, "mode", 0)
        self.lines = getattr(pattern, "lines", None) or DEFAULT_LINES
        start_cy = self.lines[1] * fx.PX if self.mode == MODE_LINES else CY
        self.x, self.y = CX - MARKER_HALF, start_cy - MARKER_HALF
        self.rx = self.ry = HALF_UNIT
        self.inv = 0
        self.hits = 0
        self.elapsed = 0
        self.cursor = 0
        self.emitter_done = self.ended = self.cleared = self.capped = False
        self.hazards = []
        self.legacy = 0          # 1 while a format 2 recording is played back: old wobble turn and old hash layout
        self.facing = 0
        self.line = 1
        self.hop_left = 0
        self.hop_from_y = self.y
        self.hop_to_y = self.y
        self.prev_dir = 0
        self.stopped = 0
        self.face_stamp = -1000000
        self.last_stop_tick = -1000000
        self.last_stop_gap = 1000000
        self.shift = 0
        self.glide = 0
        self.from_x = self.x
        self.from_y = self.y
        self.glide_tx = self.x
        self.glide_ty = self.y
        self.enemy = self._new_enemy()
        self.trail = []
        self.power_kind = POWER_KINDS[power] if power is not None else 0
        self.power_charge = 180 if self.power_kind else 0
        self.power_left = 0
        self.power_prev_key = True
        self.power_aiming = False
        self.power_last_dir = RIGHT
        self.power_vx = 0
        self.power_vy = 0
        self.power_line = self.line
        self.power_fresh = False
        self.power_wave_x = 0
        self.power_wave_y = 0
        self.power_wave_age = 0
        self.flash_from_x = self.x
        self.flash_from_y = self.y
        self.flash_tx = self.x
        self.flash_ty = self.y

    def _new_enemy(self):
        sim = getattr(self.pattern, "actor", None)
        if sim is None:
            return None
        at, face, pose, length, _hands, _acts = sim
        e = Enemy()
        e.x, e.y = at
        e.pose, e.face = pose, face
        e.next_act, e.mark, e.clock = 0, 0, 0
        e.x0, e.y0, e.x1, e.y1 = at[0], at[1], at[0], at[1]
        e.arc, e.over, e.went = 0, 0, 0
        e.ux, e.uy = 0, -fx.TRIG_ONE
        e.turn, e.turn0, e.turn1 = 0, 0, 0
        e.reach = e.reach0 = e.reach1 = length // 2
        e.strike, e.struck, e.live, e.body = 0, 0, 0, 0
        e.unseen, e.shake = False, 0
        return e

    def step(self, mask, rate=FULL_RATE):
        """pp_arena_step. Returns True on the tick a hit lands. Does nothing once the phase has ended.

        rate is the player's speed in 1/65536 of normal: a status effect such as Tipsy (50 percent) changes it.
        """
        if self.ended:
            return False
        tick_before = self.tick
        self.tick += 1
        if self.warn_steps > 0:
            self.warn_steps -= 1
            self.prev_dir = mask & 15
            return False

        dirs = mask & 15
        key_down = bool(mask & KEY)
        key_edge_down = key_down and not self.power_prev_key
        key_edge_up = not key_down and self.power_prev_key
        went_down = dirs & ~self.prev_dir
        self._apply_shift_if_due()
        self._power_start(dirs, went_down, key_edge_down, key_edge_up)
        self._move_player(mask, rate, dirs, went_down)
        self.prev_dir = dirs
        self.power_prev_key = key_down
        if went_down:
            self.power_last_dir = went_down
        self.trail.append((self.x + MARKER_HALF, self.y + MARKER_HALF))

        slowed_skip = self.power_kind == 4 and self.power_left > 0 and tick_before % 2 == 1
        if not slowed_skip:
            self._emit()
            self._move_hazards()
            if self.enemy is not None:
                self.hazards += self._enemy_step()
            self._tide_phase()
            self._shield_phase()

        hit = False
        if self.inv == 0 and not self._invulnerable() and self._touching():
            hit = True
            self.hits += 1
            self.inv = INVULN_STEPS
            if self.mode == MODE_GUARD:
                self.hazards = [hz for hz in self.hazards if self._harmless(hz) or not self._hazard_overlaps_hz(hz)]
        if self.inv > 0:
            self.inv -= 1

        if self.power_kind:
            if self.power_left > 0:
                self.power_left -= 1
            elif self.power_charge < 180:
                self.power_charge = min(180, self.power_charge + POWER_RATES[self.power_kind])

        self.capped = self.tick >= CAP_STEPS
        if self.capped or (self.emitter_done and not self.hazards and self._enemy_done()):
            self.ended = True
            self.cleared = self.hits == 0 and not self.capped
        return hit

    def _move_marker(self, mask, rate):
        sx = (1 if mask & RIGHT else 0) - (1 if mask & LEFT else 0)
        sy = (1 if mask & DOWN else 0) - (1 if mask & UP else 0)
        speed = fx.round_div((DIAGONAL if sx != 0 and sy != 0 else STRAIGHT) * rate, FULL_RATE)
        self.x, self.rx = _clamp(*_advance(self.x, self.rx, sx * speed), X1, MARKER_MAX_X)
        self.y, self.ry = _clamp(*_advance(self.y, self.ry, sy * speed), Y1, MARKER_MAX_Y)

    def _move_player(self, mask, rate, dirs, went_down):
        if self.glide > 0:
            self.glide -= 1
            went = GLIDE_STEPS - self.glide
            self.x = self.from_x + fx.round_div((self.glide_tx - self.from_x) * went, GLIDE_STEPS)
            self.y = self.from_y + fx.round_div((self.glide_ty - self.from_y) * went, GLIDE_STEPS)
            if self.glide == 0:
                self.x, self.y = self.glide_tx, self.glide_ty
                self.rx = self.ry = HALF_UNIT
            return
        if self.power_kind == 1 and self.power_left > 0 and self.mode == MODE_FREE:
            if self.power_left > FLASH_STEPS - FLASH_TRAVEL_STEPS:
                self.x, self.rx = _clamp(*_advance(self.x, self.rx, self.power_vx), X1, MARKER_MAX_X)
                self.y, self.ry = _clamp(*_advance(self.y, self.ry, self.power_vy), Y1, MARKER_MAX_Y)
                return
        elif self.power_kind == 1 and self.power_left > 0 and self.mode == MODE_LINES:
            if self.power_left > FLASH_STEPS - HOP_STEPS:
                went = FLASH_STEPS - self.power_left + 1
                self.y = self.flash_from_y + fx.round_div((self.flash_ty - self.flash_from_y) * went, HOP_STEPS)
                if went <= FLASH_TRAVEL_STEPS:
                    self.x, self.rx = _clamp(*_advance(self.x, self.rx, self.power_vx), X1, MARKER_MAX_X)
                if self.power_left == FLASH_STEPS - HOP_STEPS + 1:
                    self.y = self.flash_ty
                return
        elif self.power_kind == 2 and self.power_left > 0 and self.mode == MODE_FREE:
            sx = (1 if dirs & RIGHT else 0) - (1 if dirs & LEFT else 0)
            sy = (1 if dirs & DOWN else 0) - (1 if dirs & UP else 0)
            if (sx or sy) and not self.power_fresh:
                tx, ty = _scaled_velocity(TIDE_VEL_TARGET, sx, sy)
                self.power_vx += fx.round_div(tx - self.power_vx, 10)
                self.power_vy += fx.round_div(ty - self.power_vy, 10)
            self.power_fresh = False
            self.x, self.rx = _clamp(*_advance(self.x, self.rx, self.power_vx), X1, MARKER_MAX_X)
            self.y, self.ry = _clamp(*_advance(self.y, self.ry, self.power_vy), Y1, MARKER_MAX_Y)
            return
        if self.mode == MODE_GUARD:
            self._guard_move(dirs, went_down)
            return
        if self.mode == MODE_LINES:
            self._lines_move(rate, dirs, went_down)
            return
        self._move_marker(mask, rate)

    def _guard_move(self, dirs, went_down):
        bit_to_facing = ((UP, 0), (RIGHT, 1), (DOWN, 2), (LEFT, 3))
        chosen = None
        if went_down:
            bits = [bit for bit, _f in bit_to_facing if went_down & bit]
            if len(bits) == 1:
                chosen = dict(bit_to_facing)[bits[0]]
        elif dirs:
            bits = [bit for bit, _f in bit_to_facing if dirs & bit]
            if len(bits) == 1:
                chosen = dict(bit_to_facing)[bits[0]]
        if chosen is not None and chosen != self.facing:
            self.facing = chosen
            self.face_stamp = self.tick

    def _lines_move(self, rate, dirs, went_down):
        sx = (1 if dirs & RIGHT else 0) - (1 if dirs & LEFT else 0)
        speed = fx.round_div(STRAIGHT * rate, FULL_RATE)
        if self.power_kind == 1 and self.power_aiming and self.power_left == 0:
            if went_down == UP or went_down == DOWN:
                if went_down == UP:
                    self.power_line = max(0, self.power_line - 1)
                else:
                    self.power_line = min(2, self.power_line + 1)
            self.x, self.rx = _clamp(*_advance(self.x, self.rx, sx * speed), X1, MARKER_MAX_X)
            return
        if self.hop_left == 0:
            sy = (1 if dirs & DOWN else 0) - (1 if dirs & UP else 0)
            target = None
            if went_down & UP and not went_down & DOWN and sy < 0:
                target = self.line - 1
            elif went_down & DOWN and not went_down & UP and sy > 0:
                target = self.line + 1
            if target is not None and 0 <= target <= 2:
                self.hop_from_y = self.y
                self.hop_to_y = self.lines[target] * fx.PX - MARKER_HALF
                self.line = target
                self.hop_left = HOP_STEPS
        self.x, self.rx = _clamp(*_advance(self.x, self.rx, sx * speed), X1, MARKER_MAX_X)
        if self.hop_left > 0:
            self.hop_left -= 1
            went = HOP_STEPS - self.hop_left
            self.y = self.hop_from_y + fx.round_div((self.hop_to_y - self.hop_from_y) * went, HOP_STEPS)
            if self.hop_left == 0:
                self.y = self.hop_to_y

    def _apply_shift_if_due(self):
        shifts = getattr(self.pattern, "shifts", ())
        if self.shift >= len(shifts):
            return
        at, shift_mode, shift_lines = shifts[self.shift]
        if self.elapsed != at:
            return
        self.shift += 1
        self.mode = shift_mode
        if shift_lines is not None:
            self.lines = shift_lines
        if self.facing != 0:
            self.facing = 0
            self.face_stamp = self.tick
        self.hop_left = 0
        if self.power_kind:
            self.power_left = 0
            self.power_charge = 180
            self.power_aiming = False
            self.power_vx = self.power_vy = 0
            self.power_fresh = False
            self.power_wave_age = 0
        if shift_mode == MODE_GUARD:
            self.glide_tx, self.glide_ty = CX - MARKER_HALF, CY - MARKER_HALF
            self._begin_glide()
        elif shift_mode == MODE_LINES:
            centre_y = self.y + MARKER_HALF
            best_i, best_d = self.line, None
            for i, height in enumerate(self.lines):
                d = abs(height * fx.PX - centre_y)
                if best_d is None or d < best_d:
                    best_i, best_d = i, d
            self.line = best_i
            self.glide_tx = self.x
            self.glide_ty = self.lines[best_i] * fx.PX - MARKER_HALF
            self._begin_glide()
        else:
            self.glide = 0

    def _begin_glide(self):
        self.from_x, self.from_y = self.x, self.y
        self.glide = GLIDE_STEPS
        self.power_line = self.line

    def _power_start(self, dirs, went_down, edge_down, edge_up):
        if not self.power_kind or self.glide > 0 or self.power_left > 0:
            if self.glide > 0:
                self.power_aiming = False
            return
        if self.power_kind == 1:
            if self.mode == MODE_GUARD:
                if edge_down and self.power_charge >= 180:
                    self.power_charge = 0
                    self.power_left = FLASH_GUARD_STEPS
                    self.power_vx = self.power_vy = 0
                return
            if self.power_aiming:
                if edge_up:
                    self.power_aiming = False
                    if self.power_charge >= 180:
                        self._activate_flash(dirs)
                return
            if edge_down:
                self.power_aiming = True
                self.power_line = self.line
            return
        if edge_down and self.power_charge >= 180:
            self._activate_other(dirs)

    def _activate_other(self, dirs):
        self.power_charge = 0
        self.power_fresh = True
        if self.power_kind == 2:
            self.power_left = TIDE_GUARD_STEPS if self.mode == MODE_GUARD else TIDE_STEPS
            if self.mode == MODE_FREE:
                sx = (1 if dirs & RIGHT else 0) - (1 if dirs & LEFT else 0)
                sy = (1 if dirs & DOWN else 0) - (1 if dirs & UP else 0)
                self.power_vx, self.power_vy = _scaled_velocity(TIDE_VEL_START, sx, sy) if (sx or sy) else (0, 0)
            if self.mode == MODE_LINES:
                self.power_wave_x = self.x + MARKER_HALF
                self.power_wave_y = self.y + MARKER_HALF
                self.power_wave_age = 0
        elif self.power_kind == 3:
            self.power_left = HELM_STEPS
        elif self.power_kind == 4:
            self.power_left = SLOW_STEPS

    def _activate_flash(self, dirs):
        self.power_charge = 0
        self.power_left = FLASH_STEPS
        self.power_aiming = False
        self.flash_from_x, self.flash_from_y = self.x, self.y
        if self.mode == MODE_LINES:
            target = self.power_line
            sx = (1 if dirs & RIGHT else 0) - (1 if dirs & LEFT else 0)
            if sx == 0 and target == self.line:
                last = self.power_last_dir
                sx = (1 if last & RIGHT else 0) - (1 if last & LEFT else 0)
                if sx == 0:
                    sx = 1
            self.power_vx = sx * (FLASH_VEL_STRAIGHT if sx else 0)
            self.power_vy = 0
            along = sx * 40 * fx.PX
            self.flash_tx = min(max(self.x + along, X1), MARKER_MAX_X)
            self.flash_ty = self.lines[target] * fx.PX - MARKER_HALF
            if target != self.line:
                self.line = target
            return
        use = dirs if dirs else self.power_last_dir
        sx = (1 if use & RIGHT else 0) - (1 if use & LEFT else 0)
        sy = (1 if use & DOWN else 0) - (1 if use & UP else 0)
        per_axis = FLASH_VEL_DIAGONAL if sx and sy else FLASH_VEL_STRAIGHT
        self.power_vx, self.power_vy = sx * per_axis, sy * per_axis

    def flash_target(self):
        """Where a flash would land with the keys of the last tick, as a top left corner. None in guard, while active, or without flash."""
        if self.power_kind != 1 or self.mode == MODE_GUARD or self.power_left > 0:
            return None
        if self.mode == MODE_LINES:
            target = self.power_line if self.power_aiming else self.line
            sx = (1 if self.prev_dir & RIGHT else 0) - (1 if self.prev_dir & LEFT else 0)
            if sx == 0 and target == self.line:
                last = self.power_last_dir
                sx = (1 if last & RIGHT else 0) - (1 if last & LEFT else 0)
                if sx == 0:
                    sx = 1
            tx = min(max(self.x + sx * 40 * fx.PX, X1), MARKER_MAX_X) if sx else self.x
            return tx, self.lines[target] * fx.PX - MARKER_HALF
        use = self.prev_dir if self.prev_dir else self.power_last_dir
        sx = (1 if use & RIGHT else 0) - (1 if use & LEFT else 0)
        sy = (1 if use & DOWN else 0) - (1 if use & UP else 0)
        per_axis = FLASH_VEL_DIAGONAL if sx and sy else FLASH_VEL_STRAIGHT
        x, rx, y, ry = self.x, self.rx, self.y, self.ry
        for _ in range(FLASH_TRAVEL_STEPS):
            x, rx = _clamp(*_advance(x, rx, sx * per_axis), X1, MARKER_MAX_X)
            y, ry = _clamp(*_advance(y, ry, sy * per_axis), Y1, MARKER_MAX_Y)
        return x, y

    def _invulnerable(self):
        if self.glide > 0:
            return True
        if self.power_left <= 0:
            return False
        if self.power_kind == 1 or self.power_kind == 3:
            return True
        return self.power_kind == 2 and self.mode == MODE_FREE

    def _emit(self):
        """pp_recipe_step, plus echo hazards after the ordinary spawns of the tick."""
        if self.emitter_done:
            return
        events = self.pattern.events
        t = self.elapsed
        while self.cursor < len(events) and events[self.cursor].at <= self.elapsed:
            self._spawn(events[self.cursor])
            self.cursor += 1
        for spec in getattr(self.pattern, "echo_specs", ()):
            delay, every, size, warn, life = spec
            if t >= delay and (t - delay) % every == 0:
                idx = t - delay
                if 0 <= idx < len(self.trail):
                    self._spawn_echo(size, warn, life, self.trail[idx][0], self.trail[idx][1])
        self.elapsed += 1
        if self.elapsed >= self.pattern.length and self.cursor >= len(events):
            self.emitter_done = True

    def _spawn_echo(self, size, warn, life, cx, cy):
        half = size * fx.PX // 2
        hz = Hazard()
        hz.x, hz.y, hz.rx, hz.ry = cx - half, cy - half, HALF_UNIT, HALF_UNIT
        hz.ux, hz.uy = fx.TRIG_ONE, 0
        hz.dx, hz.dy, hz.turn, hz.curve = hz.ux, hz.uy, 0, 0
        hz.speed, hz.accel, hz.wobble, hz.wobble_turn = 0, 0, 0, 0
        hz.set_velocity()
        hz.size, hz.life, hz.age, hz.outside_steps = size, life, 0, 0
        hz.warn, hz.program, hz.next_step, hz.mark = warn, 0, 0, 0
        hz.fade_solid, hz.fade_faint, hz.fade_from = 0, 0, 0
        hz.unseen_seen, hz.unseen_hidden = 0, 0
        hz.inside = 1 if _centre_inside(cx, cy) else 0
        self.hazards.append(hz)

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
        fade = getattr(ev, "fade", ())
        hz.fade_solid, hz.fade_faint, hz.fade_from = (fade + (0, 0, 0))[:3] if fade else (0, 0, 0)
        unseen = getattr(ev, "unseen", ())
        hz.unseen_seen, hz.unseen_hidden = (unseen + (0, 0))[:2] if unseen else (0, 0)
        hz.next_step, hz.mark = 0, 0
        hz.inside = 1 if _centre_inside(x + ev.size * fx.PX // 2, y + ev.size * fx.PX // 2) else 0
        self.hazards.append(hz)

    def _program(self, hz):
        pid = getattr(hz, "program", 0)
        programs = getattr(self.pattern, "programs", None)
        return programs[pid] if programs and 0 <= pid < len(programs) else ()

    def _burst_pieces(self, parent, burst):
        half = parent.size * fx.PX // 2
        return self._burst_at(parent.x + half, parent.y + half, (parent.dx, parent.dy), burst)

    def _burst_at(self, cx, cy, heading, burst):
        count, spread, speed, life, size, aim, angle, accel, curve = burst[:9]
        if aim:
            base = _aim_dir(cx, cy, self.x + MARKER_HALF, self.y + MARKER_HALF) or heading
        elif angle >= 0:
            base = fx.cos_sin(angle)
        else:
            base = heading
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
            hz.fade_solid, hz.fade_faint, hz.fade_from = 0, 0, 0
            hz.unseen_seen, hz.unseen_hidden = 0, 0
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

    def _faint_phase(self, hz):
        solid = getattr(hz, "fade_solid", 0)
        if not solid:
            return False
        faint = getattr(hz, "fade_faint", 0)
        start = getattr(hz, "fade_from", 0)
        return (getattr(hz, "age", 0) + start) % (solid + faint) >= solid

    def _harmless(self, hz):
        """A hazard that cannot hit, be stopped, or be washed away: still in warn, or in its faint phase."""
        warn = getattr(hz, "warn", 0)
        if warn and getattr(hz, "age", 0) <= warn:
            return True
        return self._faint_phase(hz)

    def hazard_seen(self, hz):
        """Whether a hazard is drawn this tick. Unseen decides drawing only; it still moves and hits."""
        seen = getattr(hz, "unseen_seen", 0)
        if not seen:
            return True
        hidden = getattr(hz, "unseen_hidden", 0)
        return getattr(hz, "age", 0) % (seen + hidden) < seen

    def _hazard_overlaps_hz(self, hz):
        mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
        half = hz.size * fx.PX // 2
        reach = half - HITBOX_INSET * fx.PX + MARKER_HIT
        x, y = hz.place()
        return abs(x + half - mx) < reach and abs(y + half - my) < reach

    def _overlaps(self):
        """pp_arena_check_hit: centre distance strictly below the sum of the inset half sizes, on both axes."""
        return any(not self._harmless(hz) and self._hazard_overlaps_hz(hz) for hz in self.hazards)

    def _side_of(self, dx, dy):
        if abs(dx) > abs(dy):
            return 1 if dx > 0 else 3
        return 2 if dy > 0 else 0

    def _shield_sides(self):
        if self.mode != MODE_GUARD:
            return ()
        if self.power_kind == 1 and self.power_left > 0:
            return (0, 1, 2, 3)
        sides = [self.facing]
        if self.power_kind == 2 and self.power_left > 0:
            sides.append((self.facing + 2) % 4)
        return tuple(sides)

    def _shield_phase(self):
        if self.mode != MODE_GUARD:
            return
        if self.power_kind == 3 and self.power_left > 0:
            return
        sides = self._shield_sides()
        mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
        keep = []
        for hz in self.hazards:
            if self._harmless(hz):
                keep.append(hz)
                continue
            half = hz.size * fx.PX // 2
            x, y = hz.place()
            dx, dy = (x + half) - mx, (y + half) - my
            reach = 15 * fx.PX + half - HITBOX_INSET * fx.PX
            if max(abs(dx), abs(dy)) < reach and self._side_of(dx, dy) in sides:
                self.stopped += 1
                self.last_stop_tick = self.tick
                self.last_stop_gap = self.tick - self.face_stamp
                if self.power_kind == 1 and self.power_left > 0:
                    self.power_charge = 180
                if self.power_kind == 4 and self.power_left > 0:
                    self.power_left = min(SLOW_STEPS, self.power_left + 16)
                continue
            keep.append(hz)
        self.hazards = keep

    def _tide_phase(self):
        if self.power_left <= 0:
            return
        mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
        if self.power_kind == 2 and self.mode == MODE_FREE:
            keep = []
            for hz in self.hazards:
                if self._harmless(hz):
                    keep.append(hz)
                    continue
                half = hz.size * fx.PX // 2
                reach = half - HITBOX_INSET * fx.PX + 14 * fx.PX
                x, y = hz.place()
                if not (abs(x + half - mx) < reach and abs(y + half - my) < reach):
                    keep.append(hz)
            self.hazards = keep
        elif self.power_kind == 2 and self.mode == MODE_LINES:
            self.power_wave_age += 1
            radius = (14 + 4 * (self.power_wave_age - 1)) * fx.PX
            keep = []
            for hz in self.hazards:
                if self._harmless(hz):
                    keep.append(hz)
                    continue
                half = hz.size * fx.PX // 2
                x, y = hz.place()
                if abs((y + half) - self.power_wave_y) <= 8 * fx.PX and abs((x + half) - self.power_wave_x) <= radius:
                    continue
                keep.append(hz)
            self.hazards = keep
        if self.power_kind == 3 and self.mode in (MODE_GUARD, MODE_LINES):
            keep = []
            for hz in self.hazards:
                if not self._harmless(hz) and self._hazard_overlaps_hz(hz):
                    self.power_charge = min(180, self.power_charge + 40)
                    continue
                keep.append(hz)
            self.hazards = keep

    def _fist(self, e):
        hands = getattr(self.pattern, "actor_hands", ()) or ()
        hx, hy = hands[e.pose] if 0 <= e.pose < len(hands) else (0, 0)
        if not e.face:
            hx = -hx
        return e.x + hx, e.y + hy

    def _weapon_touch(self):
        e = self.enemy
        if e is None or not e.live:
            return False
        fx0, fy0 = self._fist(e)
        hx, hy = fx.rotate(e.ux, e.uy, e.turn)
        head_x = fx0 + fx.round_div(e.reach * hx, fx.TRIG_ONE)
        head_y = fy0 + fx.round_div(e.reach * hy, fx.TRIG_ONE)
        mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
        length = getattr(self.pattern, "actor_length", 0)
        s = 0
        while s <= length:
            thresh = 7 * fx.PX if s <= 14 * fx.PX else 3 * fx.PX
            sx = head_x - fx.round_div(s * hx, fx.TRIG_ONE)
            sy = head_y - fx.round_div(s * hy, fx.TRIG_ONE)
            if abs(sx - mx) < thresh and abs(sy - my) < thresh:
                return True
            s += 4 * fx.PX
        return False

    def _body_touch(self):
        e = self.enemy
        if e is None or not e.body:
            return False
        mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
        return abs(mx - e.x) < 11 * fx.PX and e.y - 46 * fx.PX < my < e.y + 2 * fx.PX

    def _touching(self):
        if self._overlaps():
            return True
        e = self.enemy
        if e is None:
            return False
        if self._body_touch():
            return True
        if not e.live:
            return False
        if self.mode == MODE_GUARD:
            fx0, fy0 = self._fist(e)
            side = self._side_of(fx0 - (self.x + MARKER_HALF), fy0 - (self.y + MARKER_HALF))
            if side in self._shield_sides():
                return False
        return self._weapon_touch()

    def _enemy_done(self):
        e = self.enemy
        if e is None:
            return True
        acts = getattr(self.pattern, "actor_acts", ()) or ()
        if e.next_act < len(acts):
            return False
        if e.over > 0 and e.went < e.over:
            return False
        if e.strike > 0 and e.struck < e.strike:
            return False
        return True

    def _enemy_step(self):
        e = self.enemy
        acts = getattr(self.pattern, "actor_acts", ()) or ()
        born = []
        while e.next_act < len(acts) and e.clock - e.mark >= acts[e.next_act][0]:
            born += self._take_act(acts[e.next_act])
            e.next_act += 1
            e.mark = e.clock
        e.clock += 1
        if e.over > 0 and e.went < e.over:
            e.went += 1
            e.x = e.x0 + fx.round_div((e.x1 - e.x0) * e.went, e.over)
            base_y = e.y0 + fx.round_div((e.y1 - e.y0) * e.went, e.over)
            loss = fx.round_div(4 * e.arc * e.went * (e.over - e.went), e.over * e.over) if e.arc else 0
            e.y = base_y - loss
        if e.strike > 0 and e.struck < e.strike:
            e.struck += 1
            e.turn = e.turn0 + fx.round_div((e.turn1 - e.turn0) * e.struck, e.strike)
            e.reach = e.reach0 + fx.round_div((e.reach1 - e.reach0) * e.struck, e.strike)
        return born

    def _take_act(self, act):
        e = self.enemy
        _after, pose_i, face_i, to, over, arc, aim, angle, turn_v, reach_v, strike_v, live, body, unseen, fire, shake = act
        born = []
        if pose_i is not None:
            e.pose = pose_i
        if face_i is not None:
            e.face = face_i
        if to is not None:
            fist_x, fist_y = self._fist(e)
            mx, my = self.x + MARKER_HALF, self.y + MARKER_HALF
            hx, hy = fist_x - e.x, fist_y - e.y
            tx = mx - hx if to[0] >= 2 ** 30 else (e.x if to[0] == 2 ** 29 else to[0])
            ty = my - hy if to[1] >= 2 ** 30 else (e.y if to[1] == 2 ** 29 else to[1])
            e.x0, e.y0, e.x1, e.y1 = e.x, e.y, tx, ty
            e.arc, e.over, e.went = arc, over, 0
        if aim or angle is not None:
            if aim:
                fist_x, fist_y = self._fist(e)
                aimed = _aim_dir(fist_x, fist_y, self.x + MARKER_HALF, self.y + MARKER_HALF)
                if aimed is not None:
                    e.ux, e.uy = aimed
            else:
                e.ux, e.uy = fx.cos_sin(angle)
            e.turn = e.turn0 = e.turn1 = 0
            e.strike = e.struck = 0
        if turn_v is not None or reach_v is not None:
            e.turn0 = e.turn
            e.turn1 = turn_v if turn_v is not None else e.turn
            e.reach0 = e.reach
            e.reach1 = reach_v if reach_v is not None else e.reach
            e.strike = strike_v if strike_v is not None else 1
            e.struck = 0
        if live is not None:
            e.live = live
        if body is not None:
            e.body = body
        if unseen is not None:
            e.unseen = bool(unseen)
        if shake:
            e.shake = shake
        if fire is not None:
            fist_x, fist_y = self._fist(e)
            heading = fx.rotate(e.ux, e.uy, e.turn)
            if fire[10]:
                ox = fist_x + fx.round_div(e.reach * heading[0], fx.TRIG_ONE)
                oy = fist_y + fx.round_div(e.reach * heading[1], fx.TRIG_ONE)
            else:
                ox, oy = fist_x, fist_y
            born = self._burst_at(ox, oy, heading, fire[:10])
        return born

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
                        "burst_in": burst_in, "standing": hz.speed == 0, "faint": self._faint_phase(hz),
                        "seen": self.hazard_seen(hz)})
        return out

    def state_values(self, legacy=False):
        """Everything that decides what happens next, as whole numbers, in the order the hash reads them.

        legacy=True gives the format 2 layout: each hazard without warn, program, next step, mark and inside, for
        playing back a recording made before warn and moves were in the hash, and no later sections at all.
        Sections gained later are appended only when the pattern and state call for them, so older patterns keep
        their hashes: fade and unseen numbers after a hazard that has either; the enemy after all hazards; the
        mode section in guard or on lines, and across a whole pattern with shifts; the power section with a
        power; and the recorded trail, centre by centre, only for a pattern with echo.
        """
        out = [self.rng, self.tick, self.warn_steps, self.x, self.y, self.rx, self.ry, self.inv, self.hits,
               self.elapsed, self.cursor, int(self.emitter_done), int(self.ended), int(self.cleared),
               int(self.capped), len(self.hazards)]
        if legacy:
            for h in self.hazards:
                out += [getattr(h, name) for name in HAZARD_BASE_NAMES[:20]]
            return out
        for h in self.hazards:
            out += [getattr(h, name, 0) for name in HAZARD_BASE_NAMES]
            fade_vals = [getattr(h, "fade_solid", 0), getattr(h, "fade_faint", 0), getattr(h, "fade_from", 0)]
            if any(fade_vals):
                out += fade_vals
            unseen_vals = [getattr(h, "unseen_seen", 0), getattr(h, "unseen_hidden", 0)]
            if any(unseen_vals):
                out += unseen_vals
        if self.enemy is not None:
            out += [getattr(self.enemy, name) for name in ENEMY_HASH_NAMES]
        shifts = getattr(self.pattern, "shifts", ())
        if self.mode in (MODE_GUARD, MODE_LINES) or shifts:
            out += [self.mode, self.facing, self.line, self.hop_left, self.hop_from_y, self.prev_dir, self.stopped]
            if shifts:
                out += [self.shift, self.glide, self.from_x, self.from_y]
        if self.power_kind:
            out += [self.power_kind, self.power_charge, self.power_left, int(self.power_prev_key), self.power_vx,
                    self.power_vy, int(self.power_aiming), self.power_last_dir, self.power_line]
            out += [int(self.power_fresh), self.power_wave_x, self.power_wave_y, self.power_wave_age,
                    self.flash_from_x, self.flash_from_y, self.flash_tx, self.flash_ty, self.hop_to_y,
                    self.glide_tx, self.glide_ty]
        if getattr(self.pattern, "echo_specs", ()):
            for cx, cy in self.trail:
                out += [cx, cy]
        return out

    def state_hash(self, legacy=False):
        """First 16 hex digits of SHA-1 over one u32 and then s32 values, little endian.

        GML: buffer_write with buffer_u32 then buffer_s32, buffer_sha1, string_copy(hash, 1, 16).
        """
        values = self.state_values(legacy)
        return hashlib.sha1(struct.pack(f"<I{len(values) - 1}i", *values)).hexdigest()[:16]


def _scaled_velocity(magnitude, sx, sy):
    """A velocity of the given magnitude in velocity units, scaled on a diagonal so speed is the same."""
    if sx and sy:
        per_axis = fx.round_div(magnitude * DIAGONAL, STRAIGHT)
        return sx * per_axis, sy * per_axis
    return sx * magnitude, sy * magnitude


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
