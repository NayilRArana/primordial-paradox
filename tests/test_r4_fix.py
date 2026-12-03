"""tests/test_r4_fix.py: regression guards for the round 2 r4 fix lane.

Covers three fixes and nothing else:

  1. the Morgan scene starts on a talking tile next to Morgan at (23, 31), reachable from spawn;
  2. the car park generator paints the west swing gate strip at x 0, rows 10 to 13, as G, I, I, G
     with collision 1, matching the committed halls_car_park row;
  3. tools/check_build_inputs.py names game/sprites_src/boss in ART_SOURCES, the folder
     tools/sync_art.py mirrors as BOSS_SRC.
"""

import importlib.util
import json
import os
import sys
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import check_build_inputs  # noqa: E402
import make_car_park as park  # noqa: E402


def load_json(*parts):
    with open(os.path.join(ROOT, *parts), "r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def load_sync_art():
    path = os.path.join(TOOLS, "sync_art.py")
    spec = importlib.util.spec_from_file_location("pp_sync_art_r4", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_morgan_scene_starts_on_a_reachable_talking_tile():
    maps = {m["id"]: m for m in load_json("data", "maps", "all.json")["maps"]}
    quay = maps["southampton_town_quay"]
    scenes = {s["id"]: s for s in load_json("data", "scenes", "all.json")["scenes"]}
    actors = {a["id"]: a for a in quay["actors"]}
    morgan = actors["morgan"]
    assert (morgan["x"], morgan["y"]) == (23, 31)

    def walkable(x, y):
        return (
            0 <= y < len(quay["collision"])
            and 0 <= x < len(quay["collision"][y])
            and quay["collision"][y][x] == "0"
        )

    reach = [
        (morgan["x"] + dx, morgan["y"] + dy)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        if walkable(morgan["x"] + dx, morgan["y"] + dy)
    ]
    start = quay["spawns"][load_json("data", "slice.json")["spawn"]]
    seen, queue = {(start["x"], start["y"])}, deque([(start["x"], start["y"])])
    blocked = {(a["x"], a["y"]) for a in quay["actors"]}
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (x + dx, y + dy)
            if nxt in seen or nxt in blocked or not walkable(*nxt):
                continue
            seen.add(nxt)
            queue.append(nxt)
    scene = scenes["quay_morgan_encounter"]
    start_tile = (scene["start"]["x"], scene["start"]["y"])
    assert start_tile in reach, "Morgan scene start is not next to Morgan"
    assert start_tile in seen, "Morgan scene start is not reachable from spawn"


def test_car_park_generator_paints_the_west_gate_strip_as_a_wall():
    layout = park.build_layout()
    assert [layout[y][0] for y in (10, 11, 12, 13)] == ["G", "I", "I", "G"]
    assert [layout[y][1] for y in (10, 11, 12, 13)] == ["G", "I", "I", "G"]
    index, by_glyph = park.sheet_index()
    grid, collision, _missing = park.paint(layout, index, by_glyph)
    assert [grid[y][0] for y in (10, 11, 12, 13)] == ["A", "B", "B", "A"]
    assert [collision[y][0] for y in (10, 11, 12, 13)] == ["1", "1", "1", "1"]
    row = {m["id"]: m for m in load_json("data", "maps", "all.json")["maps"]}["halls_car_park"]
    assert row["tiles"] == grid
    assert row["collision"] == collision


def test_build_input_checker_names_the_boss_folder():
    sync = load_sync_art()
    boss = os.path.abspath(sync.BOSS_SRC)
    assert os.path.basename(boss) == "boss"
    named = [os.path.abspath(folder) for folder in check_build_inputs.ART_SOURCES]
    assert boss in named, "game/sprites_src/boss is mirrored but not named in check_build_inputs.ART_SOURCES"
