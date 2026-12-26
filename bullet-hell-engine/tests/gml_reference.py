"""A float transcription of the shipped GML (pp_dodge_arena, pp_dodge_recipe, pp_rng, pp_input), for tests only.

It keeps the GML's own degrees, lengthdir and point_direction, and GameMaker's 0.00001 comparison epsilon, so it is an
independent check on the whole-number engine and not a copy of it. The engine's newer fields are transcribed the
same way, in floats: fade and unseen on a frame, warn and moves, an actor and its acts, guard and lines modes,
shifts with their glide, the four powers on mask bit 16, and an echo trail. With none of those present and no
power, the walk is the old one step for step.

Reference(recipe, seed, aim_fixed=True, band=0, speed_mult=1, power=0) takes a power as a kind 1 to 4 or a name
("flash", "tide", "helm", "slow"). step takes either the old four direction arguments (each 0 or 1, then rate),
an optional power_key, or one whole mask as its only argument, bit 16 the power key, as Arena.step takes it.
"""

import math

EPS = 0.00001

LEFT, RIGHT, UP, DOWN, POWER_KEY = 1, 2, 4, 8, 16
MODE_FREE, MODE_GUARD, MODE_LINES = 0, 1, 2
POWER_KINDS = {"flash": 1, "tide": 2, "helm": 3, "slow": 4}
POWER_RATES = {1: 8, 2: 6, 3: 4, 4: 4}
POWER_MAX = 180
PLAYER_COORD = 2 ** 30
HERE_COORD = 2 ** 29


def lx(length, d):
    return length * math.cos(math.radians(d))


def ly(length, d):
    return -length * math.sin(math.radians(d))


def pdir(x1, y1, x2, y2):
    return math.degrees(math.atan2(-(y2 - y1), x2 - x1)) % 360


def power_kind_of(power):
    if power is None or power is False:
        return 0
    if isinstance(power, str):
        return POWER_KINDS.get(power, 0)
    kind = int(math.floor(float(power) + 0.5))
    return min(4, max(0, kind))


def mode_of(mode):
    if isinstance(mode, str):
        return {"guard": MODE_GUARD, "lines": MODE_LINES}.get(mode, MODE_FREE)
    if mode is None:
        return MODE_FREE
    return min(2, max(0, int(math.floor(float(mode) + 0.5))))


def face_of(face, default=-1):
    if face is True or face == "right" or face == 1:
        return 1
    if face is False or face == "left" or face == 0:
        return 0
    return default


def facing_of_bit(bit):
    return {UP: 0, RIGHT: 1, DOWN: 2, LEFT: 3}[bit]


def side_of(dx, dy):
    if abs(dx) > abs(dy):
        return 1 if dx > 0 else 3
    return 2 if dy > 0 else 0


def _lines_of(raw):
    raw = raw or [95, 120, 145]
    return [float(raw[i]) if i < len(raw) else float([95, 120, 145][i]) for i in range(3)]


def _round_ticks(value, mult):
    return max(1, int(math.floor(float(value) / float(mult) + 0.5)))


def _burst_of(burst, mult):
    return {"count": int(burst["count"]), "spread": float(burst["spread"]),
            "speed": min(4.0, float(burst["speed"]) * mult), "life": int(burst["life"]),
            "size": float(burst["size"]), "aim": burst.get("aim") in (True, "at_marker"),
            "angle": float(burst["angle"]) if "angle" in burst else None,
            "accel": float(burst.get("accel", 0)), "curve": float(burst.get("curve", 0)),
            "keep": bool(burst.get("keep", False)), "from": burst.get("from", "hand")}


def _synth_frame():
    return {"wobble": {"amp": 0, "period": 60}, "accel": 0, "curve": 0, "sprite": "", "speed": 0}


class Reference:
    def __init__(self, recipe, seed, aim_fixed=True, band=0, speed_mult=1, power=0):
        """aim_fixed False plays the GML as it was before gamemaker/fix_game.py (fix_aim)."""
        self.aim_fixed = aim_fixed
        self.rng = seed % 4294967296
        self.recipe, self.length, self.aim = recipe, recipe["length"], recipe["aim"]
        self.pending = []
        self.mult = float(speed_mult)
        for fr in recipe["frames"]:
            if fr.get("min_band", 0) > band:
                continue
            for m in range(fr["count"]):
                angle = float(fr["angle"])
                if fr["count"] > 1:
                    angle += (m / (fr["count"] - 1) - 0.5) * float(fr["spread"])
                self.pending.append((fr["at"] + m * fr["delay"], m, angle, fr))
        self.pending.sort(key=lambda e: (e[0], e[1]))
        self.mx, self.my = 124.0, 116.0
        self.tick = self.elapsed = self.cursor = self.inv = self.hits = 0
        self.warn, self.done, self.ended, self.cleared = 12, False, False, False
        self.hz = []        # [x, y, dir, speed, life, age, size, outside, recipe frame, extra] (extra holds the newer fields)

        self.mode = mode_of(recipe.get("mode"))
        self.lines = _lines_of(recipe.get("lines"))
        self.line = 1
        self.facing = 0
        self.hop_left = self.hop_went = 0
        self.hop_from_y = self.hop_to_y = self.my
        self.prev_mask = 0
        self.press_dir = 0
        self.stopped = 0
        self.shifts = []
        for s in recipe.get("shifts") or []:
            shift_mode = mode_of(s.get("mode"))
            if s.get("lines") is not None:
                shift_lines = _lines_of(s.get("lines"))
            elif shift_mode == MODE_LINES:
                shift_lines = _lines_of(None)
            else:
                shift_lines = None
            self.shifts.append({"at": int(s["at"]), "mode": shift_mode, "lines": shift_lines})
        self.shift_idx = 0
        self.glide = 0
        self.glide_from = (self.mx, self.my)
        self.glide_to = (self.mx, self.my)
        # Echo specs are the distinct frame echoes in event order, as compile_pattern builds them.
        # A top level echo still counts when no frame carries one.
        self.echo_specs = []
        for _at, _member, _angle, _fr in self.pending:
            _echo = _fr.get("echo")
            if _echo is None:
                continue
            _spec = {"delay": int(_echo["delay"]), "every": int(_echo["every"]),
                     "size": float(_echo["size"]), "warn": int(_echo["warn"]), "life": int(_echo["life"])}
            if _spec not in self.echo_specs:
                self.echo_specs.append(_spec)
        echo = recipe.get("echo")
        if not self.echo_specs and echo is not None:
            self.echo_specs.append({"delay": int(echo["delay"]), "every": int(echo["every"]),
                                    "size": float(echo["size"]), "warn": int(echo["warn"]),
                                    "life": int(echo["life"])})
        self.echo = self.echo_specs[0] if self.echo_specs else None
        self.trail = []
        self.enemy = self._compile_actor(recipe.get("actor")) if recipe.get("actor") else None

        self.power_kind = power_kind_of(power)
        self.power_charge = POWER_MAX if self.power_kind else 0
        self.power_left = 0
        self.pow_dur = 0
        self.pow_vx = self.pow_vy = 0.0
        self.prev_key = 1
        self.key_held = 1
        self.aiming = False
        self.last_dir = RIGHT
        self.last_mask = 0
        self.chosen_line = 1
        self.pow_travel = 0
        self.pow_went = 0
        self.pow_from_y = self.pow_to_y = self.my
        self.wave_x, self.wave_y, self.wave_age = 128.0, 120.0, 0

    def _compile_actor(self, actor):
        poses_raw = actor.get("poses") or {}
        named = []
        if isinstance(poses_raw, list):
            for i, p in enumerate(poses_raw):
                named.append((str(p.get("name", i)), p))
        else:
            for name in sorted(poses_raw):
                named.append((str(name), poses_raw[name]))
        poses = [{"name": name, "hand_x": float(p["hand"]["x"]), "hand_y": float(p["hand"]["y"])}
                 for name, p in named]
        poses.sort(key=lambda p: p["name"])

        def pose_index(value):
            if isinstance(value, str):
                for i, p in enumerate(poses):
                    if p["name"] == value:
                        return i
                return -1
            return int(value)

        def coord(value):
            if value == "player":
                return "player"
            if value == "here":
                return "here"
            return float(value)

        acts = []
        for act in actor.get("acts") or []:
            to_x = to_y = None
            if "to" in act:
                if isinstance(act["to"], str):
                    to_x = to_y = coord(act["to"])
                else:
                    to_x = coord(act["to"].get("x", "here"))
                    to_y = coord(act["to"].get("y", "here"))
            acts.append({
                "after": int(act["after"]),
                "pose": pose_index(act["pose"]) if "pose" in act else -1,
                "face": face_of(act.get("face")) if "face" in act else -1,
                "to_x": to_x, "to_y": to_y,
                "over": float(act.get("over", 0)), "arc": float(act.get("arc", 0)),
                "aim": act.get("aim") in (True, "at_marker"),
                "angle": float(act["angle"]) if "angle" in act else None,
                "turn": float(act["turn"]) if "turn" in act else None,
                "reach": float(act["reach"]) if "reach" in act else None,
                "strike": _round_ticks(act["strike"], self.mult) if "strike" in act else 1,
                "live": bool(act["live"]) if "live" in act else None,
                "body": bool(act["body"]) if "body" in act else None,
                "unseen": bool(act["unseen"]) if "unseen" in act else None,
                "fire": _burst_of(act["fire"], self.mult) if "fire" in act else None,
            })
        at = actor.get("at") or {"x": 0, "y": 0}
        length = float(actor.get("length", 64))
        return {"x": float(at["x"]), "y": float(at["y"]),
                "pose": max(0, pose_index(actor.get("pose", 0))), "face": face_of(actor.get("face"), 1),
                "length": length, "poses": poses, "acts": acts,
                "next_act": 0, "mark": 0, "clock": 0,
                "x0": float(at["x"]), "y0": float(at["y"]), "x1": float(at["x"]), "y1": float(at["y"]),
                "arc": 0.0, "over": 0.0, "went": 0.0,
                "ux": 0.0, "uy": -1.0, "turn": 0.0, "turn0": 0.0, "turn1": 0.0,
                "reach": length / 2, "reach0": length / 2, "reach1": length / 2,
                "strike": 0, "struck": 0, "live": False, "body": False, "unseen": False,
                "weapon": actor.get("weapon", "trident"), "sprite": actor.get("sprite", "")}

    def rand(self, lo, hi):
        self.rng = (self.rng * 1664525 + 1013904223) % 4294967296
        return lo + (hi - lo) * (self.rng / 4294967296)

    def origin(self, o, size):
        if isinstance(o, dict):
            return float(o["x"]), float(o["y"])
        if o == "top":
            return self.rand(48, 208), 70 - size
        if o == "bottom":
            return self.rand(48, 208), 170 + size
        if o == "left":
            return 48 - size, self.rand(70, 170)
        if o == "right":
            return 208 + size, self.rand(70, 170)
        if o == "centre":
            return 128, 120
        return [(48 - size, 70 - size), (208 + size, 70 - size), (48 - size, 170 + size),
                (208 + size, 170 + size)][math.floor(self.rand(0, 4))]

    def place(self, h):
        """pp_arena_hazard_pos. GameMaker sin takes degrees, so convert to radians for math.sin."""
        amp, period = float(h[8]["wobble"]["amp"]), float(h[8]["wobble"]["period"])
        if amp <= 0:
            return h[0], h[1]
        wob = math.sin(math.radians(h[5] * 360 / period)) * amp
        return h[0] + lx(wob, h[2] + 90), h[1] + ly(wob, h[2] + 90)

    # The newer hazard fields, held in h[9] so the old slots keep their meaning.
    def _extra(self, h):
        if len(h) < 10:
            h.append({})
        return h[9]

    def _faint(self, h):
        fade = self._extra(h).get("fade")
        if not fade:
            return False
        solid, faint, frm = fade
        return (h[5] + frm) % (solid + faint) >= solid

    def _harmless(self, h):
        return h[5] <= self._extra(h).get("warn", 0) or self._faint(h)

    def _visible(self, h):
        unseen = self._extra(h).get("unseen")
        if not unseen:
            return True
        seen, hidden = unseen
        return h[5] % (seen + hidden) < seen

    def _centre(self):
        return self.mx + 4, self.my + 4

    def flash_target(self):
        """Where a held flash would land with the keys of the last tick, as a centre in px, or None."""
        if self.power_kind != 1 or self.power_left > 0 or not self.aiming:
            return None
        sx = (1 if self.last_mask & RIGHT else 0) - (1 if self.last_mask & LEFT else 0)
        sy = (1 if self.last_mask & DOWN else 0) - (1 if self.last_mask & UP else 0)
        if self.mode == MODE_LINES:
            cx, _cy = self._centre()
            if sx != 0 or self.chosen_line == self.line:
                cx += sx * 40
            return min(max(cx, 52), 204), self.lines[self.chosen_line]
        if self.mode != MODE_FREE:
            return None
        axis = 463410 / 65536 if sx and sy else 10.0
        tx, ty = self.mx, self.my
        for _ in range(4):
            tx = min(max(tx + sx * axis, 48), 200)
            ty = min(max(ty + sy * axis, 70), 162)
        return tx + 4, ty + 4

    def shift_in(self):
        if self.shift_idx >= len(self.shifts):
            return 0
        return max(0, self.shifts[self.shift_idx]["at"] - self.elapsed)

    def _record_trail(self):
        # One centre appended on every tick past the warning, slowed or not. The trail index is
        # append order, never the pattern clock, which stays frozen on a slowed tick.
        self.trail.append(self._centre())

    def _power_start(self, dirbits):
        held = 1 if self.key_held else 0
        # key_held is set by step before this call; prev_key still holds last tick.
        edge = held and not self.prev_key
        release = not held and self.prev_key
        self.press_dir = dirbits - (dirbits & self.prev_mask)
        if self.power_kind == 1 and self.press_dir:
            self.last_dir = dirbits
        kind = self.power_kind
        if kind == 0 or self.power_left > 0:
            if kind == 1 and self.power_left == 0 and not held:
                self.aiming = False
            return
        sx = (1 if dirbits & RIGHT else 0) - (1 if dirbits & LEFT else 0)
        sy = (1 if dirbits & DOWN else 0) - (1 if dirbits & UP else 0)
        if kind == 1:
            if self.mode == MODE_GUARD:
                if edge and self.power_charge >= POWER_MAX:
                    self.power_charge, self.power_left, self.pow_dur = 0, 14, 14
                    self.pow_vx = self.pow_vy = 0.0
                return
            if held:
                if not self.aiming:
                    self.aiming = True
                    self.chosen_line = self.line
                if self.mode == MODE_LINES:
                    if self.press_dir == UP:
                        self.chosen_line = max(0, self.chosen_line - 1)
                    if self.press_dir == DOWN:
                        self.chosen_line = min(2, self.chosen_line + 1)
            if release and self.aiming:
                self.aiming = False
                if self.power_charge >= POWER_MAX:
                    self.power_charge, self.power_left, self.pow_dur = 0, 16, 16
                    if self.mode == MODE_LINES:
                        self.pow_travel, self.pow_went = 5, 0
                        self.pow_from_y, self.pow_to_y = self.my, self.lines[self.chosen_line] - 4
                        self.pow_vx, self.pow_vy = sx * 10.0, 0.0
                    else:
                        dm = dirbits or self.last_dir
                        sx = (1 if dm & RIGHT else 0) - (1 if dm & LEFT else 0)
                        sy = (1 if dm & DOWN else 0) - (1 if dm & UP else 0)
                        axis = 463410 / 65536 if sx and sy else 10.0
                        self.pow_travel, self.pow_went = 4, 0
                        self.pow_vx, self.pow_vy = sx * axis, sy * axis
            return
        if not edge or self.power_charge < POWER_MAX:
            return
        self.power_charge = 0
        self.pow_vx = self.pow_vy = 0.0
        if kind == 2:
            if self.mode == MODE_GUARD:
                self.power_left = self.pow_dur = 180
            else:
                self.power_left = self.pow_dur = 40
                if self.mode == MODE_LINES:
                    self.wave_x, _cy = self._centre()
                    self.wave_y = self.lines[self.line]
                    self.wave_age = 0
                else:
                    axis = 162194 / 65536 if sx and sy else 229376 / 65536
                    self.pow_vx, self.pow_vy = sx * axis, sy * axis
        elif kind == 3:
            self.power_left = self.pow_dur = 75
        elif kind == 4:
            self.power_left = self.pow_dur = 120

    def _power_invulnerable(self):
        if self.power_left <= 0:
            return False
        if self.power_kind in (1, 3):
            return True
        return self.power_kind == 2 and self.mode == MODE_FREE

    def _power_count(self):
        if self.power_kind == 0:
            return
        if self.power_left > 0:
            self.power_left -= 1
            if self.power_left == 0:
                self.aiming = False
                self.pow_travel = 0
                self.pow_vx = self.pow_vy = 0.0
            return
        if self.power_charge < POWER_MAX:
            self.power_charge = min(POWER_MAX, self.power_charge + POWER_RATES[self.power_kind])

    def _move_player(self, sx, sy, dirbits, rate):
        if self.glide > 0:
            self.glide -= 1
            went = 16 - self.glide
            fx, fy = self.glide_from
            tx, ty = self.glide_to
            self.mx = fx + (tx - fx) * went / 16
            self.my = fy + (ty - fy) * went / 16
            if self.glide == 0:
                self.mx, self.my = tx, ty
        elif self.mode == MODE_GUARD:
            if bin(self.press_dir).count("1") == 1:
                self.facing = facing_of_bit(self.press_dir)
            elif self.press_dir == 0 and bin(dirbits).count("1") == 1:
                self.facing = facing_of_bit(dirbits)
        elif self.mode == MODE_LINES:
            self._move_lines(sx, sy, rate)
        elif self.power_kind == 2 and self.power_left > 0:
            if sx or sy:
                axis = 127438 / 65536 if sx and sy else 180224 / 65536
                self.pow_vx += (sx * axis - self.pow_vx) / 10
                self.pow_vy += (sy * axis - self.pow_vy) / 10
            self.mx = min(max(self.mx + self.pow_vx, 48), 200)
            self.my = min(max(self.my + self.pow_vy, 70), 162)
        elif self.power_kind == 1 and self.power_left > 0 and self.pow_travel > 0:
            self.mx = min(max(self.mx + self.pow_vx, 48), 200)
            self.my = min(max(self.my + self.pow_vy, 70), 162)
            self.pow_travel -= 1
            if self.pow_travel == 0:
                self.pow_vx = self.pow_vy = 0.0
        else:
            vx, vy = float(sx), float(sy)
            n = math.hypot(vx, vy)
            if n > 1:
                vx, vy = vx / n, vy / n
            self.mx = min(max(self.mx + vx * rate * 2, 48), 200)
            self.my = min(max(self.my + vy * rate * 2, 70), 162)
        self.prev_mask = dirbits
        self.prev_key = self.key_held
        self.last_mask = dirbits
        self.press_dir_at_end = dirbits

    def _move_lines(self, sx, sy, rate):
        if self.power_kind == 1 and self.power_left > 0 and self.pow_travel > 0:
            self.pow_travel -= 1
            self.pow_went += 1
            self.my = self.pow_from_y + (self.pow_to_y - self.pow_from_y) * self.pow_went / 5
            # Along the rail only on the travel ticks: the fifth tick settles with no step along it.
            if self.pow_went <= 4:
                self.mx = min(max(self.mx + self.pow_vx, 48), 200)
            if self.pow_went >= 5:
                self.my = self.pow_to_y
                self.pow_vx = 0.0
                self.line = self.chosen_line
            return
        self.mx = min(max(self.mx + sx * rate * 2, 48), 200)
        if self.aiming:
            return
        if self.hop_left > 0:
            self.hop_went += 1
            self.hop_left = 5 - self.hop_went
            self.my = self.hop_from_y + (self.hop_to_y - self.hop_from_y) * self.hop_went / 5
            if self.hop_went >= 5:
                self.my = self.hop_to_y
                self.hop_left = 0
            return
        # A hop needs the vertical key that went down and that direction still winning among the
        # held keys: up and down held together cancel, so a fresh up while down is held hops nowhere.
        up = bool(self.press_dir & UP) and not (self.press_dir & DOWN) and sy < 0
        down = bool(self.press_dir & DOWN) and not (self.press_dir & UP) and sy > 0
        if not up and not down:
            return
        target = self.line + (1 if down else -1)
        if not 0 <= target <= 2:
            return
        self.hop_from_y = self.my
        self.hop_to_y = self.lines[target] - 4
        self.line = target
        self.hop_went, self.hop_left = 1, 4
        self.my = self.hop_from_y + (self.hop_to_y - self.hop_from_y) / 5

    def _apply_shift_if_due(self):
        # At most one shift per step, when the clock shows its tick exactly. Called at the step
        # start, before the power starts and before movement, so a glide takes its first tick now.
        if self.shift_idx >= len(self.shifts):
            return
        shift = self.shifts[self.shift_idx]
        if self.elapsed != shift["at"]:
            return
        self._apply_shift(shift)
        self.shift_idx += 1

    def _apply_shift(self, shift):
        self.mode = shift["mode"]
        if shift["lines"] is not None:
            self.lines = list(shift["lines"])
        self.facing = 0
        self.hop_left = self.hop_went = 0
        if self.power_kind:
            self.power_left = self.pow_dur = 0
            self.aiming = False
            self.pow_travel = 0
            self.pow_vx = self.pow_vy = 0.0
            self.power_charge = POWER_MAX
            self.wave_age = 0
        self.glide = 0
        if self.mode == MODE_GUARD:
            self.glide_from = (self.mx, self.my)
            self.glide_to = (124.0, 116.0)
            self.glide = 16
        elif self.mode == MODE_LINES:
            _cx, cy = self._centre()
            best = min(range(3), key=lambda i: (abs(self.lines[i] - cy), i))
            self.line = best
            self.glide_from = (self.mx, self.my)
            self.glide_to = (self.mx, self.lines[best] - 4)
            self.glide = 16

    def _programme(self, frame):
        out = []
        for st in frame.get("moves") or []:
            out.append({"after": -1 if st["after"] == "edge" else int(st["after"]),
                        "aim": st.get("aim") in (True, "at_marker"),
                        "turn": float(st["turn"]) if "turn" in st else None,
                        "speed": min(4.0, float(st["speed"]) * self.mult) if "speed" in st else None,
                        "accel": float(st["accel"]) if "accel" in st else None,
                        "curve": float(st["curve"]) if "curve" in st else None,
                        "burst": _burst_of(st["burst"], self.mult) if "burst" in st else None})
        return out

    def _new_hazard(self, x, y, d, speed, life, size, frame, extra):
        h = [x, y, d, speed, life, 0, size, 0, frame, extra]
        extra.setdefault("base_dir", d)
        extra.setdefault("turn_acc", 0.0)
        extra.setdefault("accel", float(frame.get("accel", 0)))
        extra.setdefault("curve", float(frame.get("curve", 0)))
        extra.setdefault("warn", int(frame.get("warn", 0)))
        extra.setdefault("prog", [])
        extra.setdefault("next_step", 0)
        extra.setdefault("mark", 0)
        hx, hy = x + size / 2, y + size / 2
        extra.setdefault("inside", 1 if (48 <= hx < 208 and 70 <= hy < 170) else 0)
        return h

    def _burst_pieces(self, cx, cy, base_unit, burst, heading_dir):
        if burst["aim"]:
            mx, my = self._centre()
            base_unit = (mx - cx, my - cy)
            n = math.hypot(*base_unit)
            base_unit = (base_unit[0] / n, base_unit[1] / n) if n else heading_dir
        elif burst["angle"] is not None:
            base_unit = (math.cos(math.radians(burst["angle"])), math.sin(math.radians(burst["angle"])))
        base_gm = math.degrees(math.atan2(-base_unit[1], base_unit[0])) % 360
        out = []
        for m in range(burst["count"]):
            fan = (m / (burst["count"] - 1) - 0.5) * burst["spread"] if burst["count"] > 1 else 0.0
            half = burst["size"] / 2
            frame = _synth_frame()
            out.append(self._new_hazard(cx - half, cy - half, base_gm - fan, burst["speed"], burst["life"],
                                         burst["size"], frame,
                                         {"accel": burst["accel"], "curve": burst["curve"], "prog": []}))
        return out

    def _spawn_echo(self, centre, spec=None):
        echo = spec if spec is not None else self.echo
        half = echo["size"] / 2
        self.hz.append(self._new_hazard(centre[0] - half, centre[1] - half, 0.0, 0.0, echo["life"],
                                        echo["size"], _synth_frame(),
                                        {"warn": echo["warn"], "prog": []}))

    def _emit(self):
        if self.done:
            return
        t = self.elapsed
        cx, cy = self._centre()
        while self.cursor < len(self.pending) and self.pending[self.cursor][0] <= self.elapsed:
            _at, member, angle, fr = self.pending[self.cursor]
            self.cursor += 1
            size = fr["size"]
            x, y = self.origin(fr["origin"], size)
            hx, hy = x + size / 2, y + size / 2
            dist = math.hypot(hx - cx, hy - cy)
            if dist < 24 - EPS:
                if dist < 0.001:
                    y -= 24
                else:
                    d = pdir(cx, cy, hx, hy)
                    x, y = cx + lx(24, d) - size / 2, cy + ly(24, d) - size / 2
            d = (360 - angle % 360) % 360
            if self.aim == "at_marker":
                d = pdir(x, y, cx, cy)
                if self.aim_fixed:
                    fan = (member / (fr["count"] - 1) - 0.5) * float(fr["spread"]) if fr["count"] > 1 else 0
                    d = pdir(x + size / 2, y + size / 2, cx, cy) - fan
            j = float(fr["jitter_angle"])
            if j > 0:
                d += self.rand(-j, j)
            fade = fr.get("fade")
            fade = (int(fade["solid"]), int(fade["faint"]), int(fade.get("from", 0))) if fade else None
            unseen = fr.get("unseen")
            unseen = (int(unseen["seen"]), int(unseen["hidden"])) if unseen else None
            self.hz.append(self._new_hazard(x, y, d, min(4.0, float(fr["speed"]) * self.mult), int(fr["life"]),
                                            size, fr, {"fade": fade, "unseen": unseen,
                                                       "prog": self._programme(fr)}))
        # Echo hazards stand after the ordinary spawns of the tick, one per due spec.
        for echo in self.echo_specs:
            if t >= echo["delay"] and (t - echo["delay"]) % echo["every"] == 0:
                src = t - echo["delay"]
                if 0 <= src < len(self.trail):
                    self._spawn_echo(self.trail[src], echo)
        self.elapsed += 1
        self.done = self.elapsed >= self.length and self.cursor >= len(self.pending)

    def _move_hazards(self):
        keep, born = [], []
        cx, cy = self._centre()
        for h in self.hz:
            extra = self._extra(h)
            prog = extra.get("prog") or []
            took = dead = False
            while extra.get("next_step", 0) < len(prog):
                st = prog[extra["next_step"]]
                if st["after"] < 0:
                    hx, hy = h[0] + h[6] / 2, h[1] + h[6] / 2
                    inside_now = 48 <= hx < 208 and 70 <= hy < 170
                    if inside_now:
                        extra["inside"] = 1
                    if not extra.get("inside") or inside_now:
                        break
                    h[0] += min(max(hx, 48), 208 - 1 / 256) - hx
                    h[1] += min(max(hy, 70), 170 - 1 / 256) - hy
                    extra["inside"] = 1
                elif h[5] - extra.get("mark", 0) < st["after"]:
                    break
                extra["next_step"] += 1
                extra["mark"] = h[5]
                took = True
                if st["aim"] or st["turn"] is not None:
                    if st["aim"]:
                        hx, hy = h[0] + h[6] / 2, h[1] + h[6] / 2
                        if (hx, hy) != (cx, cy):
                            extra["base_dir"] = pdir(hx, hy, cx, cy)
                    if st["turn"] is not None:
                        extra["base_dir"] -= st["turn"]
                    extra["turn_acc"] = 0.0
                    h[2] = extra["base_dir"]
                if st["speed"] is not None:
                    h[3] = st["speed"]
                if st["accel"] is not None:
                    extra["accel"] = st["accel"]
                if st["curve"] is not None:
                    extra["curve"] = st["curve"]
                if st["burst"] is not None:
                    centre = (h[0] + h[6] / 2, h[1] + h[6] / 2)
                    heading = (math.cos(math.radians(-h[2])), math.sin(math.radians(-h[2])))
                    born += self._burst_pieces(centre[0], centre[1], heading, st["burst"], heading)
                    if not st["burst"]["keep"]:
                        dead = True
                        break
            if dead:
                continue
            accel, curve = extra.get("accel", 0.0), extra.get("curve", 0.0)
            if accel != 0 or curve != 0:
                h[3] = max(0.0, h[3] + accel)
                extra["turn_acc"] = extra.get("turn_acc", 0.0) + curve
                h[2] = extra.get("base_dir", h[2]) - extra["turn_acc"]
            elif took:
                extra["base_dir"] = h[2]
                extra["turn_acc"] = 0.0
            h[0] += lx(h[3], h[2])
            h[1] += ly(h[3], h[2])
            h[5] += 1
            out = (h[0] + h[6] < 48 - EPS or h[0] > 208 + EPS or h[1] + h[6] < 70 - EPS or h[1] > 170 + EPS)
            h[7] = h[7] + 1 if out else 0
            hx, hy = h[0] + h[6] / 2, h[1] + h[6] / 2
            if 48 <= hx < 208 and 70 <= hy < 170:
                extra["inside"] = 1
            if h[5] < h[4] and h[7] <= 12:
                keep.append(h)
        self.hz = keep + born

    # The enemy.
    def _fist(self):
        en = self.enemy
        hand_x = hand_y = 0.0
        if 0 <= en["pose"] < len(en["poses"]):
            pose = en["poses"][en["pose"]]
            hand_x = pose["hand_x"] if en["face"] else -pose["hand_x"]
            hand_y = pose["hand_y"]
        rad = math.radians(en["turn"])
        ux = en["ux"] * math.cos(rad) - en["uy"] * math.sin(rad)
        uy = en["ux"] * math.sin(rad) + en["uy"] * math.cos(rad)
        return en["x"] + hand_x, en["y"] + hand_y, ux, uy

    def _resolve(self, value, axis):
        en = self.enemy
        if value == "player":
            fx, fy, _ux, _uy = self._fist()
            cx, cy = self._centre()
            return (cx - (fx - en["x"])) if axis == 0 else (cy - (fy - en["y"]))
        if value == "here":
            return en["x"] if axis == 0 else en["y"]
        return value

    def _apply_act(self, act):
        en = self.enemy
        if act["pose"] >= 0:
            en["pose"] = act["pose"]
        if act["face"] >= 0:
            en["face"] = act["face"]
        if act["to_x"] is not None:
            en["x0"], en["y0"] = en["x"], en["y"]
            en["x1"] = self._resolve(act["to_x"], 0)
            en["y1"] = self._resolve(act["to_y"], 1)
            en["over"], en["arc"], en["went"] = act["over"], act["arc"], 0.0
            if en["over"] <= 0:
                en["x"], en["y"] = en["x1"], en["y1"]
        if act["aim"] or act["angle"] is not None:
            if act["aim"]:
                fx, fy, _ux, _uy = self._fist()
                cx, cy = self._centre()
                n = math.hypot(cx - fx, cy - fy)
                if n:
                    en["ux"], en["uy"] = (cx - fx) / n, (cy - fy) / n
            else:
                en["ux"] = math.cos(math.radians(act["angle"]))
                en["uy"] = math.sin(math.radians(act["angle"]))
            en["turn"] = en["turn0"] = en["turn1"] = 0.0
        if act["turn"] is not None or act["reach"] is not None:
            en["turn0"], en["reach0"] = en["turn"], en["reach"]
            en["turn1"] = en["turn"] if act["turn"] is None else act["turn"]
            en["reach1"] = en["reach"] if act["reach"] is None else act["reach"]
            en["strike"], en["struck"] = act["strike"], 0
        if act["live"] is not None:
            en["live"] = act["live"]
        if act["body"] is not None:
            en["body"] = act["body"]
        if act["unseen"] is not None:
            en["unseen"] = act["unseen"]
        if act["fire"] is not None:
            fx, fy, ux, uy = self._fist()
            ox, oy = fx, fy
            if act["fire"].get("from") == "tip":
                ox, oy = fx + ux * en["reach"], fy + uy * en["reach"]
            self.hz += self._burst_pieces(ox, oy, (ux, uy), act["fire"], (ux, uy))

    def _enemy_tick(self):
        en = self.enemy
        while en["next_act"] < len(en["acts"]):
            act = en["acts"][en["next_act"]]
            if en["clock"] - en["mark"] < act["after"]:
                break
            self._apply_act(act)
            en["next_act"] += 1
            en["mark"] = en["clock"]
        en["clock"] += 1
        if en["went"] < en["over"]:
            en["went"] += 1
            en["x"] = en["x0"] + (en["x1"] - en["x0"]) * en["went"] / en["over"]
            en["y"] = en["y0"] + (en["y1"] - en["y0"]) * en["went"] / en["over"] \
                - 4 * en["arc"] * en["went"] * (en["over"] - en["went"]) / (en["over"] * en["over"])
        if en["struck"] < en["strike"]:
            en["struck"] += 1
            en["turn"] = en["turn0"] + (en["turn1"] - en["turn0"]) * en["struck"] / en["strike"]
            en["reach"] = en["reach0"] + (en["reach1"] - en["reach0"]) * en["struck"] / en["strike"]

    def _enemy_done(self):
        en = self.enemy
        if en is None:
            return True
        return (en["next_act"] >= len(en["acts"]) and en["went"] >= en["over"]
                and en["struck"] >= en["strike"])

    def _weapon_hits(self):
        en = self.enemy
        if not en["live"]:
            return False
        cx, cy = self._centre()
        fx, fy, ux, uy = self._fist()
        if self.mode == MODE_GUARD and side_of(fx - cx, fy - cy) == self.facing:
            return False
        d = en["reach"]
        while d >= en["reach"] - en["length"]:
            tol = 7 if en["reach"] - d < 14 else 3
            if abs(fx + ux * d - cx) < tol - EPS and abs(fy + uy * d - cy) < tol - EPS:
                return True
            d -= 4
        return False

    def _body_hits(self):
        en = self.enemy
        if not en["body"]:
            return False
        cx, cy = self._centre()
        return abs(cx - en["x"]) < 11 - EPS and en["y"] - 46 - EPS < cy < en["y"] + 2 + EPS

    def _tide_wash(self):
        keep = []
        if self.mode == MODE_LINES:
            self.wave_age += 1
            reach = 10 + 4 * self.wave_age
            for h in self.hz:
                gone = False
                if not self._harmless(h):
                    px, py = self.place(h)
                    gone = (abs(py + h[6] / 2 - self.wave_y) <= 8 + EPS
                            and abs(px + h[6] / 2 - self.wave_x) <= reach + EPS)
                if not gone:
                    keep.append(h)
        elif self.mode == MODE_FREE:
            cx, cy = self._centre()
            for h in self.hz:
                gone = False
                if not self._harmless(h):
                    px, py = self.place(h)
                    reach = h[6] / 2 - 2 + 14
                    gone = (abs(px + h[6] / 2 - cx) < reach - EPS and abs(py + h[6] / 2 - cy) < reach - EPS)
                if not gone:
                    keep.append(h)
        else:
            return
        self.hz = keep

    def _shield_stop(self):
        if self.mode != MODE_GUARD:
            return
        if self.power_kind == 3 and self.power_left > 0:
            return
        cx, cy = self._centre()
        parry = self.power_kind == 1 and self.power_left > 0
        second = self.power_kind == 2 and self.power_left > 0
        keep = []
        for h in self.hz:
            stopped = False
            if not self._harmless(h):
                px, py = self.place(h)
                dx, dy = px + h[6] / 2 - cx, py + h[6] / 2 - cy
                if max(abs(dx), abs(dy)) < 15 + h[6] / 2 - 2 - EPS:
                    side = side_of(dx, dy)
                    stopped = parry or side == self.facing or (second and side == (self.facing + 2) % 4)
            if stopped:
                self.stopped += 1
                if parry:
                    self.power_charge = POWER_MAX
                if self.power_kind == 4 and self.power_left > 0:
                    self.power_left = min(120, self.power_left + 16)
            else:
                keep.append(h)
        self.hz = keep

    def _hazard_overlaps(self, h):
        if self._harmless(h):
            return False
        cx, cy = self._centre()
        reach = (h[6] / 2 - 2) + 2
        px, py = self.place(h)
        return abs(px + h[6] / 2 - cx) < reach - EPS and abs(py + h[6] / 2 - cy) < reach - EPS

    def _overlaps(self):
        for h in self.hz:
            if self._hazard_overlaps(h):
                return True
        return self.enemy is not None and (self._body_hits() or self._weapon_hits())

    def _hit_test(self):
        if self.glide > 0:
            return False
        if self.power_kind == 3 and self.power_left > 0 and self.mode != MODE_FREE:
            keep = []
            for h in self.hz:
                if self._hazard_overlaps(h):
                    self.power_charge = min(POWER_MAX, self.power_charge + 40)
                else:
                    keep.append(h)
            self.hz = keep
            return False
        if self.inv > 0 or self._power_invulnerable():
            return False
        if not self._overlaps():
            return False
        if self.mode == MODE_GUARD:
            self.hz = [h for h in self.hz if not self._hazard_overlaps(h)]
        return True

    def step(self, left, right=None, up=None, down=None, rate=1.0, power_key=0):
        if right is None:
            mask = int(left)
            left, right = (mask & 1) != 0, (mask & 2) != 0
            up, down = (mask & 4) != 0, (mask & 8) != 0
            power_key = 1 if mask & POWER_KEY else power_key
        else:
            mask = ((1 if left else 0) | (2 if right else 0) | (4 if up else 0) | (8 if down else 0)
                    | (POWER_KEY if power_key else 0))
        if self.ended:
            return False
        tick_before = self.tick
        self.tick += 1
        dirbits = mask & 15
        self.key_held = 1 if mask & POWER_KEY else 0
        if self.warn > 0:
            self.warn -= 1
            self.prev_key = self.key_held
            self.prev_mask = dirbits
            self.last_mask = dirbits
            return False

        sx = (1 if right else 0) - (1 if left else 0)
        sy = (1 if down else 0) - (1 if up else 0)
        self._apply_shift_if_due()
        self._power_start(dirbits)
        self._move_player(sx, sy, dirbits, rate)
        self._record_trail()

        slow_skip = self.power_kind == 4 and self.power_left > 0 and tick_before % 2 == 1
        if not slow_skip:
            self._emit()
            self._move_hazards()
            if self.enemy is not None:
                self._enemy_tick()
            if self.power_kind == 2 and self.power_left > 0:
                self._tide_wash()
            self._shield_stop()

        hit = self._hit_test()
        if hit:
            self.hits += 1
            self.inv = 30
        if self.inv > 0:
            self.inv -= 1
        self._power_count()
        cap = self.tick >= 900
        if cap or (self.done and not self.hz and self._enemy_done()):
            self.ended = True
            self.cleared = self.hits == 0 and not cap
        return hit
