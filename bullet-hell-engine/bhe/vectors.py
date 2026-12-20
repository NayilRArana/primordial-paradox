"""The recorded runs the GML port is checked against: raw recipes plus replays with a hash for every tick."""

import json
from fractions import Fraction
from pathlib import Path

from . import bots, replay
from .recipe import compile_pattern, read_file

ENGINE = Path(__file__).resolve().parent.parent
OUT = ENGINE / "gamemaker" / "datafiles" / "bhe_vectors.json"
SOURCES = ("m1.json", "check.json")
SEEDS = (1, 2, 3, 4, 4294967295)


BANDS = ((0, 1), (1, Fraction("1.15")), (2, Fraction("1.3")))
HALF = 32768            # Tipsy


def build(recipes, seeds):
    """recipes are raw objects from read_file. Each is played standing still once, then wandering on every seed, with the
    mercy band changing from seed to seed and every fourth run at half speed."""
    runs = []
    for raw in recipes:
        runs.append(replay.record(compile_pattern(raw), 1, bots.still))
        for i, seed in enumerate(seeds):
            source = bots.wander(seed)
            runs.append(replay.record(compile_pattern(raw, *BANDS[i % 3]), seed,
                                      bots.slowed(source, HALF) if i % 4 == 3 else source))
    return {"format": 1, "kind": "vectors", "patterns": recipes, "runs": runs}


def text():
    recipes = [raw for name in SOURCES for raw in read_file(ENGINE / "patterns" / name).values()]
    return dumps(build(recipes, SEEDS))


def dumps(data):
    return json.dumps(data, separators=(",", ":"), default=float) + "\n"
