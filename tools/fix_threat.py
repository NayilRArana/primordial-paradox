"""Phase M item 1: give every pattern that never threatens the player (tools/pattern_threat.py) one aimed 'sting': a single slow round
dropped down the centre column, which a standing marker would take and a moving one sidesteps. Idempotent; only touches failing patterns."""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_data as cd  # noqa: E402
import pattern_threat as pt  # noqa: E402

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "patterns", "all.json")


def sting(at, sprite, size=8):
    f = {"at": at, "count": 1, "spread": 0, "origin": {"x": 128, "y": 62}, "speed": 1.5, "angle": 90, "accel": 0.0, "curve": 0, "life": 70,
         "size": size, "delay": 0, "jitter_angle": 0, "wobble": {"amp": 0, "period": 60}}
    if sprite:
        f["sprite"] = sprite
    return f


def ok(p):
    return pt.threat_gap(p) <= pt.THREAT_PX and pt.enters_arena(p)[0] > 0


def main():
    raw = open(P, "rb").read().decode("utf8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    data = json.loads(raw)
    fixed = []
    for p in data["patterns"]:
        if ok(p):
            continue
        sf = next((f for f in p["frames"] if "sprite" in f), None)
        sprite, ssize = (sf["sprite"], sf["size"]) if sf else (None, 8)
        last = max(f["at"] + f["count"] * f["delay"] for f in p["frames"])
        done = False
        for base in sorted({last + 30, last + 60, 40, 100, 200, 300}):
            for curve_fix in (False, True):
                q = copy.deepcopy(p)
                if curve_fix:
                    for f in q["frames"]:
                        f["curve"] = max(-0.1, min(0.1, f["curve"]))
                q["frames"].append(sting(base, sprite, ssize))
                q["length"] = min(899, max(q["length"], base + 90))
                if any(cd.simulate(cd.apply_band(q, band, 1.0))["peak"] > q["max_concurrent"] or cd.simulate(cd.apply_band(q, band, 1.0))["exclusion_violations"]
                       for band in (0, 1, 2)):
                    continue
                if ok(q):
                    p.clear()
                    p.update(q)
                    done = True
                    break
            if done:
                break
        fixed.append((p["id"], done))
    out = json.dumps(data, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")
    open(P, "wb").write((out.replace("\n", "\r\n") if nl == "\r\n" else out).encode("utf8"))
    print(fixed)


if __name__ == "__main__":
    main()
