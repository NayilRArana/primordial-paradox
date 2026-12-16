"""Prove that every attack the game can play can be dodged, and keep the proofs in proofs/dodges.json.

An attack without random spawns plays out the same way every time, so one clean recording proves it. An attack with
random spawns needs a book of plans that covers all 2**32 seeds; see all_seeds.py. Every proof is play a person could
manage: a direction is held for at least HOLD ticks, and the hit boxes stay at least SPARE px apart.
"""

import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

from . import all_seeds, dodge
from . import fixed as fx
from .arena import FULL_RATE, Arena
from .attacks import attacks
from .recipe import compile_pattern, read_file
from .replay import _plain

BOOK = Path(__file__).resolve().parent.parent / "proofs" / "dodges.json"
SPARE = 4               # the two hit boxes are inset 2 px each, so at 4 px the drawn bullet and player do not touch
HOLD = 12               # a fifth of a second
HALF = FULL_RATE // 2   # Tipsy and Drunk
STANDARDS = ((HOLD, SPARE), (HOLD, 2), (HOLD, 0), (6, 0), (1, 0))


class ProofError(AssertionError):
    """A stored proof does not hold."""


def play(pattern, plan, seed, rate, spare):
    """Play a plan through the engine, then stand still. Raises ProofError unless it is clean with spare px to spare."""
    a = Arena(pattern, seed)
    masks = [mask for mask, ticks in plan for _ in range(ticks)]
    while not a.ended:
        a.step(masks[a.tick] if a.tick < len(masks) else 0, rate)
        if a.hits or dodge.clearance(a) < spare * fx.PX:
            raise ProofError(f"{pattern.id} band {pattern.band} seed {seed}: touched at tick {a.tick}")
    if not a.cleared:
        raise ProofError(f"{pattern.id} band {pattern.band} seed {seed}: not cleared")


def _steadiest(pattern, rate):
    """(hold, spare, plan) at the strictest standard a plan was found for."""
    for hold, spare in STANDARDS:
        plan = dodge.find(pattern, 1, hold, spare, rate)
        if plan:
            return {"hold": hold, "spare": spare, "plans": [plan]}
    return None


def _prove_fixed(job):
    raw, band, speed = job
    pattern = compile_pattern(raw, band, speed)
    return _steadiest(pattern, FULL_RATE), _steadiest(pattern, HALF)


def key_of(row):
    return row["pattern"], row["band"], Fraction(str(row["speed_mult"]))


def load():
    return json.loads(BOOK.read_text(encoding="utf-8"))["attacks"] if BOOK.exists() else []


def save(rows):
    BOOK.parent.mkdir(exist_ok=True)
    rows = sorted(rows, key=lambda r: (r["pattern"], r["band"], r["speed_mult"]))
    body = ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows)
    BOOK.write_text('{"format":1,"kind":"dodges","attacks":[\n' + body + "\n]}\n", encoding="utf-8", newline="\n")


def prove(game, say=print):
    """Bring the book up to date with the game at this path. Returns the attacks no way through was found for."""
    recipes = read_file(Path(game) / "data" / "patterns" / "all.json")
    known = {key_of(r): r for r in load()}
    rows, fixed, rolled = [], [], []
    for (pid, band, speed), enemies in attacks(game).items():
        pattern = compile_pattern(recipes[pid], band, speed)
        row = {"pattern": pid, "band": band, "speed_mult": _plain(speed), "enemies": enemies,
               "fingerprint": pattern.fingerprint, "random": all_seeds.is_random(pattern)}
        old = known.get((pid, band, speed))
        if old and old["fingerprint"] == pattern.fingerprint and old.get("full"):
            rows.append({**old, "enemies": enemies})
        else:
            (rolled if row["random"] else fixed).append((row, recipes[pid], band, speed))
    say(f"{len(rows)} attacks already proven, {len(fixed)} to search, {len(rolled)} to check on every seed")
    with ProcessPoolExecutor() as pool:
        for (row, *_), (full, half) in zip(fixed, pool.map(_prove_fixed, [job[1:] for job in fixed])):
            rows.append({**row, "full": full, "half": half})
    if fixed:
        save(rows)
    for row, raw, band, speed in rolled:
        pattern = compile_pattern(raw, band, speed)
        plans = all_seeds.prove(pattern, SPARE, say=say)
        rows.append({**row, "full": {"hold": min(n for p in plans for _, n in p[:-1]), "spare": SPARE, "plans": plans,
                                     "seeds": all_seeds.SEEDS}})
        save(rows)
    if not fixed and not rolled:
        save(rows)
    return [key_of(r) for r in rows if not r["full"]]


def check(game, seeds=50, say=print, every_seed=False):
    """Replay every stored proof through the engine, random ones on a sample of seeds, and check that the book covers
    every attack the game at this path can play. every_seed repeats the whole proof for the random ones, in a few
    minutes. Raises ProofError."""
    rows = load()
    recipes = read_file(Path(game) / "data" / "patterns" / "all.json")
    have = {key_of(r) for r in rows}
    missing = [k for k in attacks(game) if k not in have]
    if missing:
        raise ProofError(f"not proven: {missing[:5]}. Run: python3 -m bhe prove")
    for row in rows:
        pattern = compile_pattern(recipes[row["pattern"]], row["band"], Fraction(str(row["speed_mult"])))
        if pattern.fingerprint != row["fingerprint"]:
            raise ProofError(f"{row['pattern']} has changed since it was proven. Run: python3 -m bhe prove")
        full = row["full"]
        if not full:
            raise ProofError(f"{row['pattern']} band {row['band']}: no way through is known")
        if not row["random"]:
            play(pattern, full["plans"][0], 1, FULL_RATE, full["spare"])
            if row["half"]:
                play(pattern, row["half"]["plans"][0], 1, HALF, row["half"]["spare"])
            continue
        if full["seeds"] != all_seeds.SEEDS:
            raise ProofError(f"{row['pattern']}: only proven for {full['seeds']} seeds")
        if every_seed:
            failed = all_seeds.count_failures(pattern, full["spare"], full["plans"])
            say(f"{row['pattern']} band {row['band']}: {failed} of {all_seeds.SEEDS} seeds without a clean plan")
            if failed:
                raise ProofError(f"{row['pattern']} band {row['band']}: {failed} seeds have no clean plan")
        for i in range(seeds):
            seed = fx.rng_next(i * 7919 + 1)
            if not any(_clean(pattern, plan, seed, full["spare"]) for plan in full["plans"]):
                raise ProofError(f"{row['pattern']} band {row['band']}: seed {seed} has no clean plan")
    say(f"{len(rows)} attacks: every proof holds")


def _clean(pattern, plan, seed, spare):
    try:
        play(pattern, plan, seed, FULL_RATE, spare)
        return True
    except ProofError:
        return False
