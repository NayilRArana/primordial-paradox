"""Phase O 2026-12-13: warning vs bullet audit. A warning tell (fx kind column, lane or ring) must announce a place a
hazard actually goes: some hazard spawned from the tell's start to LOOKAHEAD steps after it ends must have its box overlap
the tell rectangle (column x..x+w, lane y..y+h) or come within the ring radius, while it is inside the arena. The paths come
from check_data.simulate (the engine's own movement maths), so a warning drawn from one set of numbers and bullets driven by
another cannot agree by accident. Run: python tools/audit_warnings.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_data as cd  # noqa: E402

LOOKAHEAD = 40
TELLS = ("column", "lane", "ring")


def timeline(pattern, band=0):
    """(spawn step, size, path) per hazard in the simulator's order."""
    played = cd.apply_band(pattern, band, 1.0)
    sim = cd.simulate(played, trace=True)
    events = []
    for frame in played["frames"]:
        for member in range(frame["count"]):
            events.append((frame["at"] + member * frame["delay"], member, frame["size"]))
    events.sort(key=lambda e: (e[0], e[1]))
    return [(ev[0], ev[2], path) for ev, path in zip(events, sim["paths"])]


def tell_hit(tell, size, path):
    """Does this hazard's path cross the tell, inside the arena?"""
    for hx, hy in path:
        cx, cy = hx + size / 2, hy + size / 2
        if not (cd.ARENA_X1 <= cx <= cd.ARENA_X2 and cd.ARENA_Y1 <= cy <= cd.ARENA_Y2):
            continue
        if tell["kind"] == "column" and hx < tell["x"] + tell["w"] and hx + size > tell["x"]:
            return True
        if tell["kind"] == "lane" and hy < tell["y"] + tell["h"] and hy + size > tell["y"]:
            return True
        if tell["kind"] == "ring" and ((cx - tell["x"]) ** 2 + (cy - tell["y"]) ** 2) ** 0.5 <= max(tell["w"], tell["h"]):
            return True
    return False


def warning_faults(pattern):
    """Tells that announce nothing: [(fx index, kind, at)]."""
    faults = []
    for band in (0, 1, 2):
        haz = timeline(pattern, band)
        for i, fx in enumerate(pattern.get("fx", [])):
            if fx["kind"] not in TELLS or fx.get("min_band", 0) > band:
                continue
            lo, hi = fx["at"], fx["at"] + fx["dur"] + LOOKAHEAD
            if not any(lo <= at <= hi and tell_hit(fx, size, path) for at, size, path in haz):
                if (i, fx["kind"], fx["at"]) not in faults:
                    faults.append((i, fx["kind"], fx["at"]))
        if pattern["aim"] == "at_marker" and any(f["kind"] in ("column", "lane") for f in pattern.get("fx", [])):
            if ("aimed", "straight tell on aimed bullets", 0) not in faults:
                faults.append(("aimed", "straight tell on aimed bullets", 0))
    return faults


def main():
    pats = json.loads((ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))["patterns"]
    bad = 0
    for p in pats:
        f = warning_faults(p)
        if f:
            bad += 1
            print(p["id"], "aim", p["aim"], "faults", len(f), f[:4])
    print("patterns with warning faults:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
