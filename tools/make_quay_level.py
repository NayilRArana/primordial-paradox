#!/usr/bin/env python3
"""make_quay_level.py: the level design pass for Town Quay (card LD-3, 2026-10-27).

The block is rooted in OpenStreetMap: the terrain layer of data/maps/osm/southampton_town_quay.json (53 by 56 at 8 m a
tile, (c) OpenStreetMap contributors, ODbL 1.0) gives the street topology, the quay edge, the block shapes and the door
tiles. This tool keeps that topology and then designs it as a level instead of tracing it:

  1. Walkable cells start as the room's existing collision (the real streets). Pockets the player can see but never
     stand on are filled in as building (rule 4a); diagonal only connections are removed (rule 4c); dead ends without a
     reason are filled (rule 4b); one tile corridors are widened to two by carving a lateral cell (rule 4b).
  2. The cells that carry the demo route (the spawn column, the gate, the yard walk, the office door, the pier) are
     frozen: their collision never changes, so the recorded tape and the scripted yard walk keep working.
  3. Art: water becomes three animated water tiles, the quay edge gets its edge tile, brick gets damp and window
     variety, the eight named doors get signboards on their own row and lit windows around them, the named real places
     (OSM way ids in data/maps/LEVEL-PROVENANCE.json) get a signboard and a lit window cluster so each screen has a
     landmark, and bollards, chains and lamps break up the quay edge.

Usage: python tools/make_quay_level.py            rewrite southampton_town_quay in data/maps/all.json
       python tools/make_quay_level.py --check    exit 1 when the committed map differs from a fresh build
Deterministic: no random numbers, only a position hash.
"""

from __future__ import annotations

import copy
import io
import json
import os
import sys
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS = os.path.join(ROOT, "data", "maps", "all.json")
BASE = os.path.join(ROOT, "data", "maps", "osm", "southampton_town_quay_base.json")
OSM = os.path.join(ROOT, "data", "maps", "osm", "southampton_town_quay.json")
PROV = os.path.join(ROOT, "data", "maps", "LEVEL-PROVENANCE.json")
ROOM_ID = "southampton_town_quay"

W_, H_ = 53, 56
GROUND, PARK, WATER, QUAY, RAIL, PATH, ROAD_MINOR, ROAD_MAJOR, BUILDING, DOOR = range(1, 11)

LEGEND = {".": "floor", ",": "floor", "~": "floor", "q": "floor", "w": "water", "W": "water", "R": "water",
          "B": "prop", "c": "prop", "b": "prop", "#": "wall", "=": "wall", "o": "wall", "O": "wall",
          "D": "door", "d": "door", "L": "prop", "S": "prop"}

# Real places the block carries (names are the verbatim OSM name tags; tile is the extract's centroid).
LANDMARKS = [
    {"name": "Canute's Palace", "way": 262730631, "tile": [19, 11]},
    {"name": "The Watergate Ruin", "way": 262730624, "tile": [21, 14]},
    {"name": "St. Julians Chapel", "way": 183691408, "tile": [29, 17]},
    {"name": "God's House Tower", "way": 519439070, "tile": [39, 20]},
    {"name": "Southampton Old Bowling Green", "way": 30476350, "tile": [43, 12]},
    {"name": "Red Jet Ticket Office", "way": 128360615, "tile": [8, 45]},
    {"name": "Red Funnel Terminal 2", "way": 37375883, "tile": [9, 45]},
    {"name": "Navico Group", "way": 128360618, "tile": [7, 50]},
]


def h(x, y, salt=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (salt * 83492791)) % 100


def load_json(path):
    with io.open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def n4(x, y):
    return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))


def build(data):
    rooms = {m["id"]: m for m in data["maps"]}
    cur = rooms[ROOM_ID]
    old = load_json(BASE)   # the pre pass room: real topology, original collision, so a rebuild is idempotent
    osm = load_json(OSM)
    flat = osm["layers"][0]["data"]
    g = [[flat[y * W_ + x] for x in range(W_)] for y in range(H_)]
    coll = [[int(str(old["collision"][y][x])) for x in range(W_)] for y in range(H_)]
    walk = {(x, y) for y in range(H_) for x in range(W_) if coll[y][x] == 0}
    story = {(x, y) for y in range(H_) for x in range(W_) if coll[y][x] == 2}

    trig = [(t["x"], t["y"]) for t in old["triggers"]]
    spawns = [(s["x"], s["y"]) for s in old["spawns"].values()]
    actors = [(a["x"], a["y"]) for a in old["actors"]]
    doors = [(t["x"], t["y"]) for t in old["triggers"] if t["kind"] in ("say", "map") and g[t["y"]][t["x"]] == DOOR]

    # the pier: spawn from_pier sits beside the gangway door (symmetric pair, rule 5)
    old_spawns = old["spawns"]
    new_spawns = copy.deepcopy(old_spawns)
    new_spawns["from_pier"] = {"x": 16, "y": 38}

    frozen = set()
    for y in range(0, 12):
        for x in range(10, 13):
            frozen.add((x, y))
    for y in range(9, 14):
        for x in range(7, 13):
            frozen.add((x, y))
    frozen |= set(trig) | set(spawns) | set(actors) | {(16, 38), (16, 39), (17, 39), (17, 40), (18, 38)}
    for d in doors:
        for n in n4(*d):
            if n in walk:
                frozen.add(n)
    # the route cells must stay walkable
    keep = set(frozen) & walk
    keep |= {(16, 38)}
    walk |= {(16, 38)}

    carve_ok = lambda c: (0 <= c[0] < W_ and 0 <= c[1] < H_ and g[c[1]][c[0]] in (BUILDING, GROUND, PARK, RAIL, QUAY, PATH, ROAD_MINOR, ROAD_MAJOR)
                          and c not in frozen and c not in story and c not in doors)

    def reach(start_cells, cells):
        seen = set(c for c in start_cells if c in cells)
        q = deque(seen)
        while q:
            c = q.popleft()
            for n in n4(*c):
                if n in cells and n not in seen:
                    seen.add(n)
                    q.append(n)
        return seen

    import heapq

    def connect(src, target):
        """Cheapest carve from src to the reachable set: walking costs 1, carving a legal cell costs 4."""
        best = {src: 0}
        prev = {}
        pq = [(0, src)]
        while pq:
            d, c = heapq.heappop(pq)
            if c in target:
                out = []
                while c in prev:
                    out.append(c)
                    c = prev[c]
                out.append(src)
                return out
            if d > best.get(c, 1e9):
                continue
            for n in n4(*c):
                if not (0 <= n[0] < W_ and 0 <= n[1] < H_):
                    continue
                cost = 1 if n in walk else (4 if carve_ok(n) else None)
                if cost is None:
                    continue
                nd = d + cost
                if nd < best.get(n, 1e9):
                    best[n] = nd
                    prev[n] = c
                    heapq.heappush(pq, (nd, n))
        return None

    poi = set(trig) | set(actors)
    SAVE_TARGETS = [(15, 42), (39, 21)]
    saves = []

    def cleanup():
        nonlocal walk
        for it in range(60):
            changed = False
            # 4a unreachable pockets -> building
            r = reach(spawns, walk)
            dead = walk - r
            if dead:
                walk -= dead
                changed = True
            # 4c diagonal only connections
            for (x, y) in sorted(walk):
                for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    dg = (x + dx, y + dy)
                    if dg in walk and (x + dx, y) not in walk and (x, y + dy) not in walk:
                        # open one axis cell if it is legal, otherwise drop the less protected diagonal end
                        opened = False
                        for ax in ((x + dx, y), (x, y + dy)):
                            if carve_ok(ax) and g[ax[1]][ax[0]] != WATER:
                                walk.add(ax)
                                opened = True
                                break
                        if not opened:
                            for c in ((x, y), dg):
                                if c not in keep:
                                    walk.discard(c)
                                    break
                        changed = True
            # 4b dead ends (the tile is not a point of interest and no neighbour is)
            for (x, y) in sorted(walk):
                nb = [n for n in n4(x, y) if n in walk]
                if len(nb) <= 1 and (x, y) not in keep and not ({(x, y)} | set(nb)) & poi:
                    walk.discard((x, y))
                    changed = True
            # 4b one wide corridors -> widen by carving one lateral cell
            for (x, y) in sorted(walk):
                nb = [n for n in n4(x, y) if n in walk]
                if len(nb) == 2 and nb[0][0] - x == x - nb[1][0] and nb[0][1] - y == y - nb[1][1]:
                    vert = nb[0][0] == x
                    lat = ((x + 1, y), (x - 1, y)) if vert else ((x, y + 1), (x, y - 1))
                    for c in lat:
                        if c in walk:
                            break
                        if carve_ok(c):
                            walk.add(c)
                            changed = True
                            break
            if not changed:
                break

    cleanup()
    # rest points (save triggers) at the far ends of the walk: the pier and God's House Tower; they are the reason to be there
    for tgt in SAVE_TARGETS:
        best = min(walk, key=lambda c: (abs(c[0] - tgt[0]) + abs(c[1] - tgt[1]), c))
        saves.append(best)
        poi.add(best)
        keep.add(best)
        frozen.add(best)
    # the route skeleton: shortest walks from the first spawn to every must keep cell; pruning never cuts them
    def skeleton():
        src = (spawns[0])
        prev = {src: None}
        q = deque([src])
        while q:
            c = q.popleft()
            for n in n4(*c):
                if n in walk and n not in prev:
                    prev[n] = c
                    q.append(n)
        out = set()
        for kc in keep:
            c = kc
            while c in prev and c is not None:
                out.add(c)
                c = prev[c]
        return out

    for rnd in range(6):
        skel = skeleton()
        dist = {c: 0 for c in poi if c in walk}
        q = deque(dist)
        while q:
            c = q.popleft()
            for n in n4(*c):
                if n in walk and n not in dist:
                    dist[n] = dist[c] + 1
                    q.append(n)
        far = {c for c in walk if dist.get(c, 99) > 8 and c not in keep and c not in skel}
        if not far:
            break
        walk -= far
        cleanup()
    # final repair: only ever removes cells, so it terminates; snags, dead ends and orphans go until stable
    for _ in range(200):
        ch = False
        for (x, y) in sorted(walk):
            if (x, y) not in walk:
                continue
            for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                dg = (x + dx, y + dy)
                if dg in walk and (x + dx, y) not in walk and (x, y + dy) not in walk:
                    for c in ((x, y), dg):
                        if c not in keep:
                            walk.discard(c)
                            ch = True
                            break
                    break
            nb = [n for n in n4(x, y) if n in walk]
            if (x, y) in walk and len(nb) <= 1 and (x, y) not in keep and not ({(x, y)} | set(nb)) & poi:
                walk.discard((x, y))
                ch = True
        walk &= reach(spawns, walk)
        if not ch:
            break
    r = reach(spawns, walk)
    walk &= r
    missing = [c for c in sorted(keep) if c not in walk]
    if missing:
        raise SystemExit("make_quay_level: route cells lost: %s" % missing[:10])

    # ---- art ----
    def near_water(x, y):
        return any(0 <= nx < W_ and 0 <= ny < H_ and g[ny][nx] == WATER for nx, ny in n4(x, y))

    rows = []
    for y in range(H_):
        row = []
        for x in range(W_):
            c = (x, y)
            t = g[y][x]
            if t == WATER:
                v = h(x, y, 1)
                row.append("W" if v < 14 else ("R" if v < 22 else "w"))
            elif c in walk:
                if c in doors:
                    row.append("d")
                elif near_water(x, y):
                    row.append("q")
                else:
                    v = h(x, y, 2)
                    row.append("~" if v < 4 and t in (GROUND, ROAD_MINOR, ROAD_MAJOR) else ("," if v < 26 or t in (PATH, PARK) else "."))
            elif t == RAIL:
                row.append("b")
            elif t == BUILDING or t == DOOR or c in story:
                row.append("=" if (near_water(x, y) or h(x, y, 3) < 14) else "#")
            else:
                row.append("#")
        rows.append(row)
    for (x, y) in story:
        rows[y][x] = "b"
    ox, oy = 18, 25
    rows[oy][ox] = "D"

    def is_wall(c):
        return 0 <= c[0] < W_ and 0 <= c[1] < H_ and rows[c[1]][c[0]] in "#="

    def facade(c):
        return is_wall(c) and (c[0], c[1] + 1) in walk

    # windows on facades (lit and dark mix), never next to a door
    doorset = set(doors)
    for y in range(H_):
        for x in range(W_):
            if facade((x, y)) and not any(abs(x - dx) <= 1 and abs(y - dy) <= 1 for dx, dy in doorset):
                v = h(x, y, 4)
                if x % 2 == 0 and v < 40:
                    rows[y][x] = "o"
                elif x % 2 == 0 and v < 62:
                    rows[y][x] = "O"
    # the eight signboards, on the door's own row, one to two cells to the right
    for (dx, dy) in doors:
        for sx in [s for s in (dx + 1, dx + 2, dx - 1) if 0 <= s < W_]:
            if is_wall((sx, dy)) or rows[dy][sx] in "oO":
                rows[dy][sx] = "S"
                break
    # landmarks: a signboard and a lit window pair on the nearest facade cell of each named place
    placed = []
    for lm in LANDMARKS:
        tx, ty = lm["tile"]
        best = None
        for yy in range(max(0, ty - 4), min(H_, ty + 5)):
            for xx in range(max(0, tx - 4), min(W_, tx + 5)):
                if facade((xx, yy)) or (rows[yy][xx] in "oO" and (xx, yy + 1) in walk):
                    d = abs(xx - tx) + abs(yy - ty)
                    if best is None or d < best[0]:
                        best = (d, xx, yy)
        if best:
            _, xx, yy = best
            rows[yy][xx] = "S"
            for wx in (xx - 1, xx + 1):
                if is_wall((wx, yy)) or rows[yy][wx] in "O":
                    rows[yy][wx] = "o"
            placed.append({**lm, "sign_tile": [xx, yy], "approach_tile": [xx, yy + 1]})

    # quay furniture: bollards and chains along the water edge, lamps on a 9 cell rhythm, only where a tile of
    # furniture leaves every neighbour with a way round
    def can_block(c):
        if c in keep or c in poi or c in doorset or c not in walk:
            return False
        trial = walk - {c}
        for n in n4(*c):
            if n in trial:
                nb = [m for m in n4(*n) if m in trial]
                if len(nb) < 2:
                    return False
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            for a in [c]:
                pass
        # diagonal only joins created by removing c
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            a, b = (c[0] + dx, c[1]), (c[0], c[1] + dy)
            if a in trial and b in trial and c not in trial:
                pass
        # blocking c must not leave two walkable neighbours joined only across a corner (a snag)
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            a, b, o = (c[0] + dx, c[1]), (c[0], c[1] + dy), (c[0] + dx, c[1] + dy)
            if a in trial and b in trial and o not in trial:
                return False
        # keep the walkable set connected
        seen = reach(spawns, trial)
        return len(seen) == len(trial)

    furniture = []
    for y in range(H_):
        for x in range(W_):
            c = (x, y)
            if rows[y][x] == "q" and sum(1 for n in n4(x, y) if n in walk) >= 3:
                v = h(x, y, 5)
                kind = "B" if v < 9 else ("c" if v < 14 else None)
                if kind and not any(abs(x - fx) + abs(y - fy) < 4 for fx, fy in furniture) and can_block(c):
                    rows[y][x] = kind
                    walk.discard(c)
                    furniture.append(c)
    lamp_n = 0
    for y in range(H_):
        for x in range(W_):
            c = (x, y)
            if rows[y][x] in "q." and (x + 2 * y) % 9 == 0 and sum(1 for n in n4(x, y) if n in walk) >= 3:
                if all(abs(x - fx) + abs(y - fy) >= 5 for fx, fy in furniture) and can_block(c):
                    rows[y][x] = "L"
                    walk.discard(c)
                    furniture.append(c)
                    lamp_n += 1

    collision = []
    for y in range(H_):
        collision.append("".join("2" if (x, y) in story else ("0" if (x, y) in walk else "1") for x in range(W_)))

    new = copy.deepcopy(cur)
    new["triggers"] = [t for t in cur["triggers"] if t.get("kind") != "save"]
    new["tiles"] = ["".join(r) for r in rows]
    new["collision"] = collision
    new["tile_legend"] = dict(LEGEND)
    new["spawns"] = new_spawns
    for i, c in enumerate(saves):
        new["triggers"].append({"x": c[0], "y": c[1], "kind": "save", "id": ("quay_rest_pier", "quay_rest_tower")[i], "once": False, "condition": ""})
    return new, placed


def main():
    check = "--check" in sys.argv
    data = load_json(MAPS)
    new, placed = build(data)
    idx = [i for i, m in enumerate(data["maps"]) if m["id"] == ROOM_ID][0]
    if check:
        same = data["maps"][idx]["tiles"] == new["tiles"] and data["maps"][idx]["collision"] == new["collision"]
        print("make_quay_level: committed map %s a fresh build" % ("matches" if same else "DIFFERS from"))
        return 0 if same else 1
    data["maps"][idx] = new
    with io.open(MAPS, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    prov = {
        "room": ROOM_ID,
        "source": "OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright",
        "extract": "data/maps/osm/southampton_town_quay.json (terrain layer, 53 by 56 at 8 m a tile)",
        "not_used": "No Google Maps data, tiles, imagery or screenshots.",
        "design_notes": "Topology, quay edge, block shapes and the eight door tiles are the extract's; pockets filled, "
                        "corridors widened, dead ends closed, signboards and lit windows added at named places.",
        "doors": {"(11,0)": "Southampton Register Office", "(8,5)": "Dancing Man", "(51,5)": "Oceana Boulevard",
                  "(26,6)": "Telephone House", "(1,11)": "Kuti's Brasserie", "(10,20)": "Red Funnel Terminal 1",
                  "(23,22)": "Playhouse (not named on screen)", "(18,25)": "Town Quay Offices"},
        "landmarks": placed,
    }
    with io.open(PROV, "w", encoding="utf-8", newline="\n") as f:
        json.dump(prov, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("make_quay_level: wrote %s (%d landmarks)" % (ROOM_ID, len(placed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
