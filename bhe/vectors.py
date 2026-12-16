"""The recorded runs the GML port is checked against: raw recipes plus replays with a hash for every tick."""

import json
from pathlib import Path

from . import bots, replay
from .recipe import compile_pattern, read_file

ENGINE = Path(__file__).resolve().parent.parent
OUT = ENGINE / "gamemaker" / "datafiles" / "bhe_vectors.json"
SOURCES = ("m1.json", "check.json")
SEEDS = (1, 2, 3, 4, 4294967295)


def build(recipes, seeds):
    """recipes are raw objects from read_file. Each is played standing still once and wandering on every seed."""
    runs = []
    for raw in recipes:
        pattern = compile_pattern(raw)
        runs.append(replay.record(pattern, 1, bots.still))
        runs += [replay.record(pattern, seed, bots.wander(seed)) for seed in seeds]
    return {"format": 1, "kind": "vectors", "patterns": recipes, "runs": runs}


def text():
    recipes = [raw for name in SOURCES for raw in read_file(ENGINE / "patterns" / name).values()]
    return dumps(build(recipes, SEEDS))


def dumps(data):
    return json.dumps(data, separators=(",", ":"), default=float) + "\n"
