"""A float transcription of the shipped GML (pp_dodge_arena, pp_dodge_recipe, pp_rng, pp_input), for tests only.

It keeps the GML's own degrees, lengthdir and point_direction, and GameMaker's 0.00001 comparison epsilon, so it is an
independent check on the whole-number engine and not a copy of it.
"""

import math

EPS = 0.00001


def lx(length, d):
    return length * math.cos(math.radians(d))


def ly(length, d):
    return -length * math.sin(math.radians(d))


def pdir(x1, y1, x2, y2):
    return math.degrees(math.atan2(-(y2 - y1), x2 - x1)) % 360


class Reference:
    def __init__(self, recipe, seed, aim_fixed=True):
        """aim_fixed False plays the GML as it was before gamemaker/fix_aim.py."""
        self.aim_fixed = aim_fixed
        self.rng = seed % 4294967296
        self.recipe, self.length, self.aim = recipe, recipe["length"], recipe["aim"]
        self.pending = []
        for fr in recipe["frames"]:
            for m in range(fr["count"]):
                angle = float(fr["angle"])
                if fr["count"] > 1:
                    angle += (m / (fr["count"] - 1) - 0.5) * float(fr["spread"])
                self.pending.append((fr["at"] + m * fr["delay"], m, angle, fr))
        self.pending.sort(key=lambda e: (e[0], e[1]))
        self.mx, self.my = 124.0, 116.0
        self.tick = self.elapsed = self.cursor = self.inv = self.hits = 0
        self.warn, self.done, self.ended, self.cleared = 12, False, False, False
        self.hz = []        # [x, y, dir, speed, life, age, size, outside]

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

    def step(self, left, right, up, down):
        if self.ended:
            return False
        self.tick += 1
        if self.warn > 0:
            self.warn -= 1
            return False
        vx, vy = right - left, down - up
        n = math.hypot(vx, vy)
        if n > 1:
            vx, vy = vx / n, vy / n
        self.mx = min(max(self.mx + vx * 2, 48), 200)
        self.my = min(max(self.my + vy * 2, 70), 162)
        cx, cy = self.mx + 4, self.my + 4

        if not self.done:
            while self.cursor < len(self.pending) and self.pending[self.cursor][0] <= self.elapsed:
                _, member, angle, fr = self.pending[self.cursor]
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
                self.hz.append([x, y, d, float(fr["speed"]), fr["life"], 0, size, 0])
            self.elapsed += 1
            self.done = self.elapsed >= self.length and self.cursor >= len(self.pending)

        keep = []
        for h in self.hz:
            h[0] += lx(h[3], h[2])
            h[1] += ly(h[3], h[2])
            h[5] += 1
            out = (h[0] + h[6] < 48 - EPS or h[0] > 208 + EPS or h[1] + h[6] < 70 - EPS or h[1] > 170 + EPS)
            h[7] = h[7] + 1 if out else 0
            if h[5] < h[4] and h[7] <= 12:
                keep.append(h)
        self.hz = keep

        hit = False
        if self.inv <= 0:
            for h in self.hz:
                reach = (h[6] / 2 - 2) + 2
                if abs(h[0] + h[6] / 2 - cx) < reach - EPS and abs(h[1] + h[6] / 2 - cy) < reach - EPS:
                    hit = True
                    break
        if hit:
            self.hits += 1
            self.inv = 30
        if self.inv > 0:
            self.inv -= 1
        cap = self.tick >= 900
        if cap or (self.done and not self.hz):
            self.ended = True
            self.cleared = self.hits == 0 and not cap
        return hit
