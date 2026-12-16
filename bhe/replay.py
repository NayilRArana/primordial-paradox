"""Record a run as its seed and inputs plus one state hash per tick, and prove later that it still plays the same."""

import json

from .arena import Arena
from .recipe import Pattern

FORMAT = 1


class ReplayError(ValueError):
    """The file is not a usable replay of this pattern."""


class ReplayMismatch(AssertionError):
    """The run played differently. `tick` is the first tick whose state hash differs."""

    def __init__(self, tick, expected, got):
        super().__init__(f"first difference at tick {tick}: recorded {expected}, played {got}")
        self.tick = tick


def result_of(arena):
    return {"ticks": arena.tick, "hits": arena.hits, "cleared": arena.cleared, "capped": arena.capped}


class Recorder:
    """An arena that writes down what it is given and the state hash it reaches, tick by tick."""

    def __init__(self, pattern: Pattern, seed):
        self.pattern, self.seed = pattern, seed
        self.arena = Arena(pattern, seed)
        self.inputs, self.hashes = [], []

    def step(self, mask):
        hit = self.arena.step(mask)
        self.hashes.append(self.arena.state_hash())
        if self.inputs and self.inputs[-1][0] == mask:
            self.inputs[-1][1] += 1
        else:
            self.inputs.append([mask, 1])
        return hit

    def data(self):
        return {"format": FORMAT, "kind": "replay", "pattern": self.pattern.id,
                "fingerprint": self.pattern.fingerprint, "seed": self.seed, "inputs": self.inputs,
                "result": result_of(self.arena), "hashes": self.hashes}


def record(pattern, seed, next_input):
    """Play one phase to its end. next_input(arena) returns the input mask for the coming tick."""
    run = Recorder(pattern, seed)
    while not run.arena.ended:
        run.step(next_input(run.arena))
    return run.data()


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _check(data, pattern):
    if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("kind") != "replay":
        raise ReplayError(f"expected format {FORMAT}, kind replay")
    for name in ("pattern", "fingerprint", "seed", "inputs", "result", "hashes"):
        if name not in data:
            raise ReplayError(f"{name}: missing")
    if not _is_int(data["seed"]):
        raise ReplayError("seed: expected a whole number")
    runs = data["inputs"]
    if not isinstance(runs, list) or not all(
            isinstance(r, list) and len(r) == 2 and all(map(_is_int, r)) and 0 <= r[0] <= 15 and r[1] >= 1 for r in runs):
        raise ReplayError("inputs: expected [mask 0 to 15, ticks 1 or more] pairs")
    if sum(r[1] for r in runs) != len(data["hashes"]):
        raise ReplayError("inputs and hashes cover different numbers of ticks")
    if data["pattern"] != pattern.id:
        raise ReplayError(f"recorded on pattern {data['pattern']}, not {pattern.id}")
    if data["fingerprint"] != pattern.fingerprint:
        raise ReplayError(f"pattern {pattern.id} has changed since this was recorded")


def play(data, pattern, until=None):
    """Re-run a replay, comparing every tick. Returns the arena at the end, or after tick `until`."""
    _check(data, pattern)
    arena = Arena(pattern, data["seed"])
    hashes = data["hashes"]
    for mask, ticks in data["inputs"]:
        for _ in range(ticks):
            if arena.tick == until:
                return arena
            if arena.ended:
                raise ReplayMismatch(arena.tick + 1, hashes[arena.tick], "the run already ended")
            arena.step(mask)
            got = arena.state_hash()
            if got != hashes[arena.tick - 1]:
                raise ReplayMismatch(arena.tick, hashes[arena.tick - 1], got)
    if arena.tick == until:
        return arena
    if not arena.ended:
        raise ReplayMismatch(arena.tick + 1, "the run ended", "still going")
    if result_of(arena) != data["result"]:
        raise ReplayError(f"result: recorded {data['result']}, played {result_of(arena)}")
    return arena


def save(data, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, separators=(",", ":")) + "\n")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
