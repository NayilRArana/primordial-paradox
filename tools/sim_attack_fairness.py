"""Fairness simulation for dodge patterns (lane PATTERNS, 2026-11-28).
Runs a recipe with the engine's own maths (tools/check_data.py mirrors pp_dodge_recipe and pp_dodge_arena), then asks:
is there ANY marker path with zero hits (time expanded reachability on the 2 px lattice, speed 2, 8 directions plus
stay, hit boxes with the 2 px inset)? It also reports the smallest share of the box that is safe at any step (the gap)
and, per seed, whether a start at the centre survives. Aimed patterns are simulated with the marker parked at the centre,
exactly as check_data does, so they are a rough guide only.
Usage: python tools/sim_attack_fairness.py [pattern_id ...] [--seeds N]"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_data as cd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
X1, Y1 = cd.ARENA_X1, cd.ARENA_Y1
W, H = 160, 100
MARK, INSET, SPEED = 8, 2, 2
NX, NY = (W - MARK) // SPEED + 1, (H - MARK) // SPEED + 1       # lattice of marker top left positions
CX0, CY0 = (cd.ARENA_CX - MARK / 2 - X1) // SPEED, (cd.ARENA_CY - MARK / 2 - Y1) // SPEED


def hazard_events(pattern):
    ev = []
    for fr in pattern["frames"]:
        for m in range(fr["count"]):
            a = fr["angle"]
            if fr["count"] > 1:
                a += (m / (fr["count"] - 1) - 0.5) * fr["spread"]
            ev.append({"at": fr["at"] + m * fr["delay"], "angle": a, "fr": fr, "index": m})
    ev.sort(key=lambda e: (e["at"], e["index"]))
    return ev


def run(pattern, seed):
    rng = cd.rng_new(seed)
    events = hazard_events(pattern)
    mx, my = float(cd.ARENA_CX), float(cd.ARENA_CY)
    cursor, hazards, per_step = 0, [], []
    for elapsed in range(cd.ARENA_CAP):
        while cursor < len(events) and events[cursor]["at"] <= elapsed:
            e, fr = events[cursor], events[cursor]["fr"]
            cursor += 1
            px, py = cd.origin_point(fr["origin"], rng, fr["size"])
            d = cd.angle_to_gm(e["angle"])
            if pattern["aim"] == "at_marker":
                d = cd.point_direction(px, py, mx, my)
            if fr["jitter_angle"] > 0:
                d += cd.rng_range(rng, -fr["jitter_angle"], fr["jitter_angle"])
            px, py = cd.fit_spawn(px, py, fr["size"], mx, my)
            hazards.append({"x": px, "y": py, "dir": d, "speed": fr["speed"], "accel": fr["accel"], "curve": -fr["curve"],
                            "life": fr["life"], "age": 0, "size": fr["size"], "amp": fr["wobble"]["amp"],
                            "per": fr["wobble"]["period"], "out": 0})
        keep = []
        for h in hazards:
            h["speed"] = max(0, h["speed"] + h["accel"])
            h["dir"] += h["curve"]
            h["x"] += cd.lengthdir_x(h["speed"], h["dir"])
            h["y"] += cd.lengthdir_y(h["speed"], h["dir"])
            h["age"] += 1
            outside = (h["x"] + h["size"] < X1 or h["x"] > X1 + W or h["y"] + h["size"] < Y1 or h["y"] > Y1 + H)
            h["out"] = h["out"] + 1 if outside else 0
            if h["age"] >= h["life"] or h["out"] > 12:
                continue
            keep.append(h)
        hazards = keep
        boxes = []
        for h in hazards:
            wx = wy = 0.0
            if h["amp"] > 0 and h["per"] > 0:
                wob = math.sin(h["age"] * 2 * math.pi / h["per"]) * h["amp"]
                wx, wy = cd.lengthdir_x(wob, h["dir"] + 90), cd.lengthdir_y(wob, h["dir"] + 90)
            boxes.append((h["x"] + wx + h["size"] / 2, h["y"] + wy + h["size"] / 2, h["size"] / 2 - INSET))
        per_step.append(boxes)
        if elapsed + 1 >= pattern["length"] and cursor >= len(events) and not hazards:
            break
    return per_step


def analyse(pattern, seed):
    steps = run(pattern, seed)
    gx = (np.arange(NX) * SPEED + X1 + MARK / 2)[None, :]
    gy = (np.arange(NY) * SPEED + Y1 + MARK / 2)[:, None]
    mh = MARK / 2 - INSET
    reach = np.zeros((NY, NX), bool)
    reach[int(CY0), int(CX0)] = True
    min_safe, hits_on_stay = 1.0, 0
    ever = np.zeros((NY, NX), bool)
    stay = (int(CY0), int(CX0))
    for boxes in steps:
        hit = np.zeros((NY, NX), bool)
        for cx, cy, hh in boxes:
            hit |= (np.abs(cx - gx) < hh + mh) & (np.abs(cy - gy) < hh + mh)
        ever |= hit
        if boxes:
            min_safe = min(min_safe, 1 - hit.mean())
        if hit[stay]:
            hits_on_stay += 1
        new = np.zeros_like(reach)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                sh = np.zeros_like(reach)
                ys = slice(max(dy, 0), NY + min(dy, 0)); yd = slice(max(-dy, 0), NY + min(-dy, 0))
                xs = slice(max(dx, 0), NX + min(dx, 0)); xd = slice(max(-dx, 0), NX + min(-dx, 0))
                sh[ys, xs] = reach[yd, xd]
                # clamped walls: pushing into a wall keeps the marker where it is
                if dy < 0: sh[0, :] |= reach[0, :]
                if dy > 0: sh[-1, :] |= reach[-1, :]
                if dx < 0: sh[:, 0] |= reach[:, 0]
                if dx > 0: sh[:, -1] |= reach[:, -1]
                new |= sh
        reach = new & ~hit
        if not reach.any():
            return {"survives": False, "min_safe": min_safe, "steps": len(steps), "stay_hit_steps": hits_on_stay, "coverage": float(ever.mean())}
    return {"survives": True, "min_safe": min_safe, "steps": len(steps), "stay_hit_steps": hits_on_stay, "coverage": float(ever.mean()),
            "end_reach": float(reach.mean())}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seeds = 8
    if "--seeds" in sys.argv:
        seeds = int(sys.argv[sys.argv.index("--seeds") + 1])
        args = [a for a in args if a != str(seeds)]
    data = json.loads((ROOT / "data" / "patterns" / "all.json").read_text(encoding="utf-8"))
    bad = 0
    for p in data["patterns"]:
        if args and p["id"] not in args:
            continue
        rs = [analyse(p, s) for s in range(1, seeds + 1)]
        ok = all(r["survives"] for r in rs)
        bad += (not ok)
        print("%-20s %s  min safe share %.2f  box coverage %.2f  steps %d  stay-put hit steps %s" % (
            p["id"], "FAIR " if ok else "UNFAIR", min(r["min_safe"] for r in rs), sum(r.get("coverage", 0) for r in rs) / len(rs), max(r["steps"] for r in rs),
            [r["stay_hit_steps"] for r in rs][:4]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
