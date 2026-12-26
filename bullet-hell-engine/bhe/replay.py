"""Record a run as its seed and inputs plus one state hash per tick, and prove later that it still plays the same."""

import json
from fractions import Fraction

from .arena import FULL_RATE, Arena
from .recipe import Pattern, compile_pattern

FORMAT = 3
LEGACY_FORMAT = 2


class ReplayError(ValueError):
    """The file is not a usable replay of this pattern."""


class ReplayMismatch(AssertionError):
    """The run played differently. `tick` is the first tick whose state hash differs."""

    def __init__(self, tick, expected, got):
        super().__init__(f"first difference at tick {tick}: recorded {expected}, played {got}")
        self.tick = tick


def _plain(number):
    """A speed multiplier as JSON writes it: 1, or 1.15."""
    return int(number) if number == int(number) else float(number)


def _speed_of(data):
    """The speed multiplier a replay was played at. GameMaker may write 1.15 as 1.1499999999999999."""
    return Fraction(str(data["speed_mult"])).limit_denominator(10000)


def _number(text):
    """A JSON decimal. GameMaker writes every number as one, so 12 arrives as 12.0."""
    value = Fraction(text)
    return int(value) if value.denominator == 1 else value


def result_of(arena):
    return {"ticks": arena.tick, "hits": arena.hits, "cleared": arena.cleared, "capped": arena.capped}


class Recorder:
    """An arena that writes down what it is given and the state hash it reaches, tick by tick."""

    def __init__(self, pattern: Pattern, seed):
        self.pattern, self.seed = pattern, seed
        self.arena = Arena(pattern, seed)
        self.inputs, self.hashes = [], []

    def step(self, mask, rate=FULL_RATE):
        hit = self.arena.step(mask, rate)
        self.hashes.append(self.arena.state_hash())
        # [mask, ticks], with the player's speed as a third number when it is not the normal one.
        extra = [] if rate == FULL_RATE else [rate]
        tail = self.inputs[-1] if self.inputs else None
        if tail and tail[0] == mask and tail[2:] == extra:
            tail[1] += 1
        else:
            self.inputs.append([mask, 1, *extra])
        return hit

    def data(self):
        return {"format": FORMAT, "kind": "replay", "pattern": self.pattern.id,
                "band": self.pattern.band, "speed_mult": _plain(self.pattern.speed_mult),
                "fingerprint": self.pattern.fingerprint, "seed": self.seed, "inputs": self.inputs,
                "result": result_of(self.arena), "hashes": self.hashes}


def record(pattern, seed, next_input):
    """Play one phase to its end. next_input(arena) returns the mask for the coming tick, or (mask, speed)."""
    run = Recorder(pattern, seed)
    while not run.arena.ended:
        told = next_input(run.arena)
        run.step(*told if isinstance(told, tuple) else (told,))
    return run.data()


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _check(data, pattern):
    if not isinstance(data, dict) or data.get("format") not in (LEGACY_FORMAT, FORMAT) or data.get("kind") != "replay":
        raise ReplayError(f"expected format {FORMAT} (or {LEGACY_FORMAT}), kind replay, found {data.get('format') if isinstance(data, dict) else type(data).__name__}")
    if data["format"] == LEGACY_FORMAT and any(getattr(ev, "warn", 0) or getattr(ev, "program", ()) for ev in pattern.events):
        raise ReplayError("format 2: this pattern uses warn or moves, which a format 2 recording cannot hold; record it again")
    for name in ("pattern", "band", "speed_mult", "fingerprint", "seed", "inputs", "result", "hashes"):
        if name not in data:
            raise ReplayError(f"{name}: missing")
    if not _is_int(data["seed"]):
        raise ReplayError("seed: expected a whole number")
    runs = data["inputs"]
    if not isinstance(runs, list) or not all(
            isinstance(r, list) and len(r) in (2, 3) and all(map(_is_int, r)) and 0 <= r[0] <= 15 and r[1] >= 1
            and (len(r) == 2 or 0 <= r[2] <= 4 * FULL_RATE) for r in runs):
        raise ReplayError("inputs: expected [mask 0 to 15, ticks 1 or more] with an optional speed")
    if sum(r[1] for r in runs) != len(data["hashes"]):
        raise ReplayError("inputs and hashes cover different numbers of ticks")
    if (data["pattern"], data["band"], _speed_of(data)) != (pattern.id, pattern.band, pattern.speed_mult):
        raise ReplayError(f"recorded on pattern {data['pattern']} band {data['band']} speed {data['speed_mult']}, "
                          f"not {pattern.id} band {pattern.band} speed {_plain(pattern.speed_mult)}")
    if data["fingerprint"] not in ("", pattern.fingerprint):         # "" when a running game wrote it; the hashes decide
        raise ReplayError(f"pattern {pattern.id} has changed since this was recorded")


def play(data, pattern, until=None):
    """Re-run a replay, comparing every tick. Returns the arena at the end, or after tick `until`."""
    _check(data, pattern)
    legacy = data["format"] == LEGACY_FORMAT
    arena = Arena(pattern, data["seed"])
    arena.legacy = 1 if legacy else 0
    hashes = data["hashes"]
    for mask, ticks, *rate in data["inputs"]:
        for _ in range(ticks):
            if arena.tick == until:
                return arena
            if arena.ended:
                raise ReplayMismatch(arena.tick + 1, hashes[arena.tick], "the run already ended")
            arena.step(mask, *rate)
            got = arena.state_hash(legacy=legacy)
            if got != hashes[arena.tick - 1]:
                raise ReplayMismatch(arena.tick, hashes[arena.tick - 1], got)
    if arena.tick == until:
        return arena
    if not arena.ended:
        raise ReplayMismatch(arena.tick + 1, "the run ended", "still going")
    if result_of(arena) != data["result"]:
        raise ReplayError(f"result: recorded {data['result']}, played {result_of(arena)}")
    return arena


def pattern_of(data, recipes):
    """Compile the pattern a replay was recorded on, from read_file's recipes."""
    if data.get("format") not in (LEGACY_FORMAT, FORMAT):
        raise ReplayError(f"expected format {FORMAT} (or {LEGACY_FORMAT}), found {data.get('format')}; record it again")
    if data.get("pattern") not in recipes:
        raise ReplayError(f"no pattern {data.get('pattern')!r} in this patterns file")
    return compile_pattern(recipes[data["pattern"]], data["band"], _speed_of(data))


def save(data, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, separators=(",", ":")) + "\n")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f, parse_float=_number)
