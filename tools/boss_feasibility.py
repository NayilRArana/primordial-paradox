"""Feasibility check for proposed boss bullet patterns, in the style of tools/check_data.py.

    from boss_feasibility import table_to_pattern, check
    check(pattern_dict) -> {"sim": simulate() result at mercy band 0, 1 and 2, "dodge": reachability report}

Pattern rows (one per line, numbers only) become the data format of data/patterns/all.json:
    at count spread origin_x origin_y speed angle accel life size delay
Arena (check_data.py): x 48..208, y 70..170, spawn exclusion 24 px, speed ceiling 4.0, life 30..900, 900 step cap.
Dodge test: the soul is a 4x4 point-box that starts at the arena centre and moves at most SOUL_SPEED px per
frame (ASSUMPTION: 2.0, the value the earlier Ember drafts used; the engine constant was not found in
check_data.py, so the test is also run at 1.5). A hazard hitbox is its sprite size minus 2 px per side
(data/mechanics/action_recipes.json). The soul survives when some reachable cell is free on every frame;
`min_free_cells` is the tightest frame, `min_free_pct` that as a percent of the arena, `tight_frames` the
frames under 2 percent free. Reachability is exact for the 1 px grid and an octagon move set.
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_data as cd  # noqa: E402

X1, Y1, X2, Y2 = cd.ARENA_X1, cd.ARENA_Y1, cd.ARENA_X2, cd.ARENA_Y2
W, H = X2 - X1, Y2 - Y1


def table_to_pattern(pid, name, rows, length=None):
    frames = []
    for r in rows:
        at, count, spread, ox, oy, speed, angle, accel, life, size, delay = r
        frames.append({"at": int(at), "count": int(max(1, count)), "spread": float(spread),
                       "origin": {"x": float(ox), "y": float(oy)}, "speed": float(min(4.0, max(0.1, speed))),
                       "angle": float(angle), "accel": float(accel), "curve": 0,
                       "life": int(min(900, max(30, life))), "size": int(size), "delay": int(max(0, delay)),
                       "jitter_angle": 0, "wobble": {"amp": 0, "period": 60}})
    end = max((f["at"] + f["count"] * f["delay"] + f["life"]) for f in frames)
    return {"id": pid, "name": name, "shape": "wall", "length": int(length or min(900, end)), "aim": "fixed",
            "max_concurrent": 64, "frames": frames}


def _events(pattern):
    ev = []
    for frame in pattern["frames"]:
        for member in range(frame["count"]):
            ev.append((frame["at"] + member * frame["delay"], member, frame["size"]))
    ev.sort(key=lambda e: (e[0], e[1]))
    return ev


def dodge(pattern, soul_speed=2.0, seed=1):
    sim = cd.simulate(pattern, seed=seed, trace=True)
    ev = _events(pattern)
    paths = sim["paths"]
    steps = int(sim["steps"])
    blocked = np.zeros((steps + 1, H + 1, W + 1), dtype=bool)
    for (at, _m, size), path in zip(ev, paths):
        half = max(1, (size - 4) / 2.0)           # hitbox half extent after the 2 px inset
        for k, (px, py) in enumerate(path):
            f = at + k
            if f > steps:
                break
            cx, cy = px + size / 2.0, py + size / 2.0
            xa, xb = int(np.floor(cx - half - 2 - X1)), int(np.ceil(cx + half + 2 - X1))
            ya, yb = int(np.floor(cy - half - 2 - Y1)), int(np.ceil(cy + half + 2 - Y1))
            xa, xb, ya, yb = max(0, xa), min(W, xb), max(0, ya), min(H, yb)
            if xa <= xb and ya <= yb:
                blocked[f, ya:yb + 1, xa:xb + 1] = True
    reach = np.zeros((H + 1, W + 1), dtype=bool)
    reach[cd.ARENA_CY - Y1, cd.ARENA_CX - X1] = True
    s = int(np.floor(soul_speed))
    shifts = [(dx, dy) for dx in range(-s, s + 1) for dy in range(-s, s + 1) if dx * dx + dy * dy <= soul_speed ** 2 + 0.01]
    min_free, tight, dead_at = None, 0, None
    for f in range(steps + 1):
        padded = np.pad(reach, s)
        nxt = np.zeros_like(reach)
        for dx, dy in shifts:
            nxt |= padded[s + dy:s + dy + H + 1, s + dx:s + dx + W + 1]
        reach = nxt & ~blocked[f]
        n = int(reach.sum())
        free_area = int((~blocked[f]).sum())
        if f >= 70:   # the reachable set needs about 70 frames to spread over the arena from the centre
            if min_free is None or n < min_free:
                min_free = n
            if free_area < 0.30 * (W + 1) * (H + 1) or n < 40:
                tight += 1
        if n == 0:
            dead_at = f
            break
    total = (W + 1) * (H + 1)
    min_free = min_free if min_free is not None else 0
    return {"survivable": dead_at is None, "dead_at_frame": dead_at, "min_free_cells": min_free,
            "min_free_pct": round(100.0 * min_free / total, 2), "tight_frames": tight, "frames": steps,
            "soul_speed": soul_speed}


def check(pattern):
    out = {}
    for band, mult in ((0, 1.0), (1, 1.15), (2, cd.MERCY_SPEED_MAX)):
        r = cd.simulate(cd.apply_band(pattern, band, mult))
        out["band%d" % band] = {k: r[k] for k in ("spawns", "peak", "exclusion_violations", "finished", "steps")}
    out["dodge_2.0"] = dodge(pattern, 2.0)
    out["dodge_1.5"] = dodge(pattern, 1.5)
    out["ok"] = (all(out["band%d" % b]["finished"] and out["band%d" % b]["exclusion_violations"] == 0 for b in (0, 1, 2))
                 and out["dodge_2.0"]["survivable"] and out["dodge_1.5"]["survivable"]
                 and out["dodge_2.0"]["tight_frames"] < 0.2 * max(1, out["dodge_2.0"]["frames"]))
    return out


if __name__ == "__main__":
    import json
    data = json.load(open(os.path.join(ROOT, "data", "patterns", "all.json"), encoding="utf-8"))["patterns"]
    for p in data:
        if len(sys.argv) > 1 and p["id"] not in sys.argv[1:]:
            continue
        r = check(p)
        print(p["id"], r["ok"], r["dodge_2.0"]["min_free_pct"], r["dodge_2.0"]["tight_frames"], r["band0"]["peak"])
