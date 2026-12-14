"""Phase M item 1 (2026-12-13): does a pattern ever threaten the player? Uses the check_data simulator. Default player path: the
marker standing still where the arena puts it (the centre). threat_gap(pattern) is the smallest gap in pixels between any hazard box and
that marker box over the whole pattern (0 means an overlap, i.e. a hit); a pattern threatens when the gap is at most THREAT_PX.
Also reports the share of hazards that ever enter the arena."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_data as cd  # noqa: E402

THREAT_PX = 12
PX0 = cd.ARENA_CX - cd.MARKER_SIZE // 2
PY0 = cd.ARENA_CY - cd.MARKER_SIZE // 2


def timeline(pattern):
    sim = cd.simulate(cd.apply_band(pattern, 0, 1.0), trace=True)
    events = []
    for frame in pattern["frames"]:
        for member in range(frame["count"]):
            events.append((frame["at"] + member * frame["delay"], member, frame["size"]))
    events.sort(key=lambda e: (e[0], e[1]))
    return [(ev[2], path) for ev, path in zip(events, sim["paths"])]


def gap(px, py, hx, hy, s):
    dx = max(hx - (px + cd.MARKER_SIZE), px - (hx + s), 0)
    dy = max(hy - (py + cd.MARKER_SIZE), py - (hy + s), 0)
    return max(dx, dy)          # Chebyshev: the engine's boxes are axis aligned


def threat_gap(pattern, px=PX0, py=PY0):
    best = 10 ** 6
    for size, path in timeline(pattern):
        for (x, y) in path:
            best = min(best, gap(px, py, x, y, size))
    return best


def enters_arena(pattern):
    n = in_ = 0
    for size, path in timeline(pattern):
        n += 1
        if any(cd.ARENA_X1 - size < x < cd.ARENA_X2 and cd.ARENA_Y1 - size < y < cd.ARENA_Y2 for x, y in path):
            in_ += 1
    return in_, n


def _bounce(lo, hi, start, step):
    pos, d = start, 1
    while True:
        yield pos
        pos += step * d
        if pos >= hi or pos <= lo:
            d = -d
            pos = max(lo, min(hi, pos))


def moving_paths(steps):
    """Three scripted MOVING players at 2 px a step: a horizontal patrol through the centre row, a vertical patrol through the centre column, and a
    diamond loop. Each is a list of marker top left positions, one per step."""
    x0, y0 = cd.ARENA_X1, cd.ARENA_Y1
    x1, y1 = cd.ARENA_X2 - cd.MARKER_SIZE, cd.ARENA_Y2 - cd.MARKER_SIZE
    h = _bounce(x0, x1, PX0, 2)
    v = _bounce(y0, y1, PY0, 2)
    horizontal = [(next(h), PY0) for _ in range(steps)]
    vertical = [(PX0, next(v)) for _ in range(steps)]
    loop, x, y, leg = [], PX0, PY0, 0
    moves = [(2, 2), (2, -2), (-2, -2), (-2, 2)]
    for t in range(steps):
        dx, dy = moves[(t // 40) % 4]
        nx, ny = x + dx, y + dy
        if not (x0 <= nx <= x1 and y0 <= ny <= y1):
            nx, ny = x, y
        x, y = nx, ny
        loop.append((x, y))
    return [horizontal, vertical, loop]


def moving_hits(pattern):
    """How many of the three scripted moving players are overlapped by a hazard at least once (0 to 3)."""
    steps = cd.simulate(cd.apply_band(pattern, 0, 1.0))["steps"] + 2
    return sum(1 for path_xy in moving_paths(steps) if _overlaps(pattern, path_xy))


def _overlaps(pattern, marker_path):
    sim = cd.simulate(cd.apply_band(pattern, 0, 1.0), trace=True)
    events = []
    for frame in pattern["frames"]:
        for member in range(frame["count"]):
            events.append((frame["at"] + member * frame["delay"], member, frame["size"]))
    events.sort(key=lambda e: (e[0], e[1]))
    for ev, hz in zip(events, sim["paths"]):
        for k, (x, y) in enumerate(hz):
            t = ev[0] + k
            if t < len(marker_path) and gap(marker_path[t][0], marker_path[t][1], x, y, ev[2]) == 0:
                return True
    return False


def report(patterns):
    rows = []
    for p in patterns:
        g = threat_gap(p)
        ia, n = enters_arena(p)
        rows.append((p["id"], g, ia, n))
    return rows


if __name__ == "__main__":
    import json
    pats = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "patterns", "all.json"), encoding="utf-8"))["patterns"]
    bad = [r for r in report(pats) if r[1] > THREAT_PX or r[2] == 0]
    print(len(pats), "patterns;", len(bad), "do not threaten")
    for r in sorted(bad, key=lambda r: -r[1]):
        print("%-34s gap %4d  arena %d/%d" % r)
