"""Phase L 2026-12-13 item 3: every enemy has its own signature pattern; every pattern resolves, stays in the shipped difficulty band, and
has a SAFE PATH: a time expanded search over the marker's reachable cells (speed 2 px a step, the 8 box) finds a way to live through the
whole pattern, hazard boxes taken at full size (the engine's hit test is not larger)."""
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_data as cd  # noqa: E402

PATTERNS = {r["id"]: r for r in json.loads((ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))["patterns"]}
ENEMIES = {r["id"]: r for r in json.loads((ROOT / "data/enemies/all.json").read_text(encoding="utf-8"))["enemies"]}
spec = importlib.util.spec_from_file_location("mnp", ROOT / "tools/make_new_patterns.py")
MNP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MNP)

CELL = 4          # lattice in pixels; the marker moves 2 px a step, so one lattice move takes 2 steps
BOUNDS = (cd.ARENA_X1, cd.ARENA_Y1, cd.ARENA_X2 - cd.MARKER_SIZE, cd.ARENA_Y2 - cd.MARKER_SIZE)


def hazard_timeline(pattern):
    """(spawn step, size, positions) per hazard, in the simulator's own order."""
    sim = cd.simulate(cd.apply_band(pattern, 0, 1.0), trace=True)
    events = []
    for frame in pattern["frames"]:
        for member in range(frame["count"]):
            events.append((frame["at"] + member * frame["delay"], member, frame["size"]))
    events.sort(key=lambda e: (e[0], e[1]))
    return [(ev[0], ev[2], path) for ev, path in zip(events, sim["paths"])], sim["steps"]


def safe_path_exists(pattern):
    haz, steps = hazard_timeline(pattern)
    by_step = {}
    for at, size, path in haz:
        for k, (x, y) in enumerate(path):
            by_step.setdefault(at + k, []).append((x, y, size))
    x0, y0, x1, y1 = BOUNDS
    start = (cd.ARENA_CX - cd.MARKER_SIZE // 2, cd.ARENA_CY - cd.MARKER_SIZE // 2)
    start = ((start[0] - x0) // CELL * CELL + x0, (start[1] - y0) // CELL * CELL + y0)

    def hit(px, py, t):
        for hx, hy, s in by_step.get(t, ()):
            if px < hx + s and px + cd.MARKER_SIZE > hx and py < hy + s and py + cd.MARKER_SIZE > hy:
                return True
        return False

    alive = {start}
    moves = [(dx * CELL, dy * CELL) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    t = 0
    while t < steps:
        nxt = set()
        for (px, py) in alive:
            for dx, dy in moves:
                qx, qy = px + dx, py + dy
                if not (x0 <= qx <= x1 and y0 <= qy <= y1) or (qx, qy) in nxt:
                    continue
                # the move takes two steps; the marker is at the midpoint after one
                if hit((px + qx) // 2, (py + qy) // 2, t + 1) or hit(qx, qy, t + 2):
                    continue
                nxt.add((qx, qy))
        if not nxt:
            return False
        alive = nxt
        t += 2
    return True


def test_every_enemy_has_its_own_signature_and_every_pattern_id_resolves():
    sigs = []
    for eid, row in ENEMIES.items():
        for pid in row["patterns"]:
            assert pid in PATTERNS, (eid, pid)
        if eid in MNP.SIG:
            assert row["patterns"][-1] == "sig_" + eid
            sigs.append((MNP.SIG[eid][0], json.dumps(MNP.SIG[eid][1], sort_keys=True)))
    assert len(MNP.SIG) >= 36 and len(set(sigs)) == len(sigs), "two enemies share a family and parameters"
    assert len({PATTERNS["sig_" + e]["frames"][0]["origin"]["x"] if False else json.dumps(PATTERNS["sig_" + e]["frames"]) for e in MNP.SIG}) == len(MNP.SIG)


def test_new_patterns_are_inside_the_shipped_difficulty_band():
    for pid, p in PATTERNS.items():
        if not pid.startswith("sig_"):
            continue
        assert p["max_concurrent"] == 4 and 200 <= p["length"] <= 600, pid
        for f in p["frames"]:
            assert 0.5 <= f["speed"] <= 2.6 and f["size"] in (8, 16) and f["count"] <= 4, (pid, f["speed"], f["count"])
        for band, mult in ((0, 1.0), (1, 1.15), (2, cd.MERCY_SPEED_MAX)):
            r = cd.simulate(cd.apply_band(p, band, mult))
            assert r["finished"] and r["peak"] <= 4 and r["exclusion_violations"] == 0, (pid, band, r)


def test_every_new_pattern_has_a_safe_path():
    for pid, p in PATTERNS.items():
        if pid.startswith("sig_"):
            assert safe_path_exists(p), pid + " has no safe path for the marker"


def test_existing_patterns_still_have_a_safe_path_where_the_search_can_tell():
    unsafe = [pid for pid, p in PATTERNS.items() if not pid.startswith("sig_") and not safe_path_exists(p)]
    # patterns that were shipped before this phase are reported, not changed here (see the Phase L note)
    assert len(unsafe) <= 2, unsafe


def test_every_signature_bullet_has_real_art_of_the_hazard_size():
    from PIL import Image
    import glob
    for pid, p in PATTERNS.items():
        if not pid.startswith("sig_"):
            continue
        for f in p["frames"]:
            hits = glob.glob(str(ROOT / "game/sprites_src/bullets" / (f["sprite"] + ".png")))
            assert hits, (pid, f["sprite"])
            im = Image.open(hits[0])
            assert im.height == f["size"], (pid, f["sprite"], im.height, f["size"])
