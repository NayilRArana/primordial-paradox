"""The recorded runs the GML port is checked against: raw recipes plus replays with a hash for every tick.

Every recipe gets the still run and one wandering run per seed. Recipes named check_guard and check_lines, when
they are among the recipes, also get one wandering run with each power: those runs carry a power field and may
use mask bit 16, which the plain runs never do. Recipes named check_actor, check_fade and check_shifts are
picked up the same way as every other check recipe when they exist in patterns/check.json.
"""

import json
from fractions import Fraction
from pathlib import Path

from . import bots, replay
from .arena import Arena
from .recipe import compile_pattern, read_file

ENGINE = Path(__file__).resolve().parent.parent
OUT = ENGINE / "gamemaker" / "datafiles" / "bhe_vectors.json"
SOURCES = ("m1.json", "check.json")
SEEDS = (1, 2, 3, 4, 4294967295)
POWER_RUN_IDS = ("check_guard", "check_lines")
POWERS = ("flash", "tide", "helm", "slow")

BANDS = ((0, 1), (1, Fraction("1.15")), (2, Fraction("1.3")))
HALF = 32768            # Tipsy


def _power_run(raw, power):
    """One wandering run with a power, recorded by hand because replay recording takes no power yet."""
    pat = compile_pattern(raw)
    arena = Arena(pat, 1, power)
    source = bots.wander(1)
    inputs, hashes = [], []
    while not arena.ended:
        told = source(arena)
        mask, rate = told if isinstance(told, tuple) else (told, replay.FULL_RATE)
        arena.step(mask, rate)
        hashes.append(arena.state_hash())
        extra = [] if rate == replay.FULL_RATE else [rate]
        tail = inputs[-1] if inputs else None
        if tail and tail[0] == mask and tail[2:] == extra:
            tail[1] += 1
        else:
            inputs.append([mask, 1, *extra])
    return {"format": replay.FORMAT, "kind": "replay", "pattern": pat.id, "band": pat.band,
            "speed_mult": replay._plain(pat.speed_mult), "fingerprint": pat.fingerprint, "seed": 1,
            "power": power, "inputs": inputs, "result": replay.result_of(arena), "hashes": hashes}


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
        if isinstance(raw, dict) and raw.get("id") in POWER_RUN_IDS:
            for power in POWERS:
                runs.append(_power_run(raw, power))
    return {"format": 1, "kind": "vectors", "patterns": recipes, "runs": runs}


def text():
    recipes = [raw for name in SOURCES for raw in read_file(ENGINE / "patterns" / name).values()]
    return dumps(build(recipes, SEEDS))


def dumps(data):
    return json.dumps(data, separators=(",", ":"), default=float) + "\n"
