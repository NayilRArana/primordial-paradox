"""Bossmaker: jitter seed recipes into screened boss candidates.

Usage: python3 -m bhe.bossmaker describe.json --out candidates.json
       python3 -m bhe.bossmaker --example describe.json

The describe file holds id, name, seed, count, modes_allowed and themes.
count is the number of jittered candidates generated and screened; the
output holds only the survivors. Jitter is deterministic from seed and
stays inside the ranges bhe.recipe.compile_pattern accepts. Fields this
maker does not know (actor, fade and moves steps beyond the jittered
numbers) are carried through unchanged by the deep copy.

Screening, per candidate and per mercy band 0, 1 and 2:
  - bhe.dodge.find must find a clean plan within the dodge budget
    (most tries, in the current dodge.py API), or the candidate is out;
  - a still bot (bhe.bots.still) must be hit at least once over the
    still seeds at some band, or the candidate is trivial and out.
Survivors are ranked by total wander bot hits, then pattern length,
then id. Output rows carry id, fingerprint, recipe, band_results and
bot_hits. The fingerprint is the band 0 compiled fingerprint.
"""

import argparse
import copy
import json
import sys
from fractions import Fraction
from pathlib import Path

from . import bots, dodge, fixed as fx
from .arena import Arena
from .recipe import RecipeError, compile_pattern, read_file

ENGINE_ROOT = Path(__file__).resolve().parent.parent
SEED_FILES = ("m1.json", "m2.json", "check.json")
MODES = ("free", "guard", "lines")
SIZES = (8, 16, 32)
DEFAULT_DODGE_BUDGET = 4000
STILL_SEEDS = (1, 2, 3)
WANDER_SEEDS = (7, 8, 9)
DESCRIBE_FIELDS = {"id", "name", "seed", "count", "modes_allowed", "themes"}

EXAMPLE_DESCRIBE = {
    "id": "exampleboss",
    "name": "Example Boss",
    "seed": 1977,
    "count": 12,
    "modes_allowed": ["free"],
    "themes": ["fan", "spiral"],
}

__all__ = [
    "EXAMPLE_DESCRIBE",
    "BossmakerError",
    "build_candidates",
    "evaluate_recipe",
    "generate_candidates",
    "load_describe",
    "main",
    "rank_rows",
    "seed_recipes",
    "validate_describe",
    "write_example",
]


class BossmakerError(ValueError):
    """The describe file or candidate generation input is invalid."""


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def validate_describe(data):
    """Check a describe object and return a plain copy of it."""
    if not isinstance(data, dict):
        raise BossmakerError("describe: expected an object")
    for name in sorted(DESCRIBE_FIELDS - data.keys()):
        raise BossmakerError(f"describe.{name}: missing")
    for name in sorted(data.keys() - DESCRIBE_FIELDS):
        raise BossmakerError(f"describe.{name}: unknown field")
    boss_id = data["id"]
    if not isinstance(boss_id, str) or not boss_id or any(ch.isspace() for ch in boss_id):
        raise BossmakerError("describe.id: expected a short name with no spaces")
    if not isinstance(data["name"], str) or not data["name"].strip():
        raise BossmakerError("describe.name: expected a non-empty name")
    if not _is_int(data["seed"]):
        raise BossmakerError("describe.seed: expected a whole number")
    if not _is_int(data["count"]) or not 1 <= data["count"] <= 100:
        raise BossmakerError("describe.count: expected a whole number from 1 to 100")
    modes = data["modes_allowed"]
    if not isinstance(modes, list) or not modes:
        raise BossmakerError("describe.modes_allowed: expected a non-empty list")
    seen = set()
    for mode in modes:
        if mode not in MODES:
            raise BossmakerError(f"describe.modes_allowed: {mode!r} is not one of free, guard, lines")
        if mode in seen:
            raise BossmakerError(f"describe.modes_allowed: duplicate mode {mode!r}")
        seen.add(mode)
    themes = data["themes"]
    if not isinstance(themes, list):
        raise BossmakerError("describe.themes: expected a list of names")
    for theme in themes:
        if not isinstance(theme, str) or not theme.strip():
            raise BossmakerError("describe.themes: expected non-empty names")
    return {
        "id": boss_id,
        "name": data["name"],
        "seed": data["seed"],
        "count": data["count"],
        "modes_allowed": list(modes),
        "themes": list(themes),
    }


def load_describe(path):
    """Read and validate a describe JSON file."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise BossmakerError(f"{path}: not valid JSON ({err})") from err
    return validate_describe(data)


def write_example(path):
    """Write EXAMPLE_DESCRIBE to path as JSON."""
    target = Path(path)
    if target.parent != Path(""):
        target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(EXAMPLE_DESCRIBE, indent=2) + "\n", encoding="utf-8", newline="\n")
    return target


def seed_recipes(root=None):
    """Seed recipes from patterns/m1.json, m2.json and check.json, by id."""
    base = Path(root) if root is not None else ENGINE_ROOT
    out = {}
    for name in SEED_FILES:
        path = base / "patterns" / name
        if path.exists():
            for pid, raw in read_file(path).items():
                out.setdefault(pid, raw)
    return out


def _plain(node):
    """JSON plain numbers: Fractions become int or float, everything else recurses."""
    if isinstance(node, Fraction):
        return int(node) if node.denominator == 1 else float(node)
    if isinstance(node, dict):
        return {key: _plain(value) for key, value in node.items()}
    if isinstance(node, list):
        return [_plain(value) for value in node]
    if isinstance(node, tuple):
        return [_plain(value) for value in node]
    return node


def _engine_numbers(node):
    """Recipe numbers as the compiler takes them: int or Fraction, never float."""
    if isinstance(node, bool) or isinstance(node, (int, Fraction)):
        return node
    if isinstance(node, float):
        return Fraction(str(node))
    if isinstance(node, dict):
        return {key: _engine_numbers(value) for key, value in node.items()}
    if isinstance(node, list):
        return [_engine_numbers(value) for value in node]
    return node


class _Stream:
    """The engine random stream (bhe.fixed), so jitter is reproducible anywhere."""

    def __init__(self, seed):
        self.state = fx.rng_seed(seed)

    def pick(self, lo, hi):
        """A whole number from lo to hi inclusive, drawn from the stream."""
        self.state = fx.rng_next(self.state)
        return fx.rng_int(self.state, lo, hi)

    def chance(self, percent):
        return self.pick(1, 100) <= percent


def _number(value):
    return value if isinstance(value, Fraction) else Fraction(value)


def _clamp(value, lo, hi):
    return min(hi, max(lo, value))


def _whole_clamp(value, lo, hi):
    return int(_clamp(int(value), lo, hi))


def _fraction_clamp(value, lo, hi):
    return _clamp(_number(value), _number(lo), _number(hi))


def _pool(desc, seeds):
    if seeds is None:
        seeds = seed_recipes()
    if isinstance(seeds, dict):
        pool = list(seeds.values())
    else:
        pool = list(seeds)
    if not pool:
        raise BossmakerError("no seed recipes: patterns/m1.json, m2.json or check.json not found")
    allowed = desc["modes_allowed"]
    fitting = [raw for raw in pool if raw.get("mode", "free") in allowed]
    if fitting:
        pool = fitting
    themes = [theme.lower() for theme in desc["themes"]]
    if themes:
        matched = [
            raw for raw in pool
            if raw.get("shape") in themes
            or any(theme in str(raw.get("id", "")).lower() or theme in str(raw.get("name", "")).lower()
                   for theme in themes)
        ]
        if matched:
            pool = matched
    return pool


def _apply_mode(candidate, mode, stream):
    """Set the candidate mode. Free is the default, so it writes no field."""
    if mode == "free":
        candidate.pop("mode", None)
        candidate.pop("lines", None)
    elif mode == "guard":
        candidate["mode"] = "guard"
        candidate.pop("lines", None)
    else:
        candidate["mode"] = "lines"
        if "lines" not in candidate:
            top = stream.pick(88, 102)
            middle = top + stream.pick(20, 30)
            bottom = min(166, middle + stream.pick(20, 30))
            candidate["lines"] = [top, middle, bottom]


def _jitter_burst(burst, stream):
    if not isinstance(burst, dict):
        return
    if "count" in burst and stream.chance(35):
        burst["count"] = _whole_clamp(_number(burst["count"]) + stream.pick(-1, 1), 1, 12)
    if "spread" in burst and stream.chance(40):
        burst["spread"] = _whole_clamp(_number(burst["spread"]) + stream.pick(-20, 20), 0, 360)
    if "speed" in burst and _number(burst["speed"]) > 0 and stream.chance(60):
        burst["speed"] = _fraction_clamp(_number(burst["speed"]) * Fraction(stream.pick(85, 115), 100), 0, 4)
    if "life" in burst and stream.chance(40):
        burst["life"] = _whole_clamp(_number(burst["life"]) + stream.pick(-20, 20), 4, 900)
    if "accel" in burst and stream.chance(30):
        burst["accel"] = _fraction_clamp(_number(burst["accel"]) + Fraction(stream.pick(-1, 1), 100),
                                         Fraction(-1, 20), Fraction(1, 20))
    if "curve" in burst and stream.chance(30):
        burst["curve"] = _fraction_clamp(_number(burst["curve"]) + Fraction(stream.pick(-1, 1), 2), -6, 6)


def _jitter_step(step, stream):
    if not isinstance(step, dict):
        return
    if _is_int(step.get("after")) and stream.chance(40):
        step["after"] = _whole_clamp(step["after"] + stream.pick(-5, 5), 0, 900)
    if "speed" in step and _number(step["speed"]) > 0 and stream.chance(50):
        step["speed"] = _fraction_clamp(_number(step["speed"]) * Fraction(stream.pick(85, 115), 100), 0, 4)
    if "turn" in step and stream.chance(40):
        step["turn"] = _whole_clamp(_number(step["turn"]) + stream.pick(-15, 15), -360, 360)
    if "accel" in step and stream.chance(30):
        step["accel"] = _fraction_clamp(_number(step["accel"]) + Fraction(stream.pick(-1, 1), 100),
                                        Fraction(-1, 20), Fraction(1, 20))
    if "curve" in step and stream.chance(30):
        step["curve"] = _fraction_clamp(_number(step["curve"]) + Fraction(stream.pick(-1, 1), 2), -6, 6)
    if isinstance(step.get("burst"), dict):
        _jitter_burst(step["burst"], stream)


def _jitter_frame(frame_data, stream):
    if not isinstance(frame_data, dict):
        return
    if "at" in frame_data and stream.chance(65):
        frame_data["at"] = _whole_clamp(_number(frame_data["at"]) + stream.pick(-10, 10), 0, 899)
    if "count" in frame_data and stream.chance(35):
        frame_data["count"] = _whole_clamp(_number(frame_data["count"]) + stream.pick(-1, 2), 1, 24)
    if "delay" in frame_data and stream.chance(50):
        frame_data["delay"] = _whole_clamp(_number(frame_data["delay"]) + stream.pick(-2, 2), 0, 12)
    if "speed" in frame_data and _number(frame_data["speed"]) > 0 and stream.chance(75):
        frame_data["speed"] = _fraction_clamp(
            _number(frame_data["speed"]) * Fraction(stream.pick(85, 115), 100), Fraction(1, 10), 4)
    if "angle" in frame_data and stream.chance(50):
        frame_data["angle"] = int((_number(frame_data["angle"]) + stream.pick(-15, 15)) % 360)
    if "spread" in frame_data and stream.chance(50):
        frame_data["spread"] = _whole_clamp(_number(frame_data["spread"]) + stream.pick(-20, 20), 0, 360)
    if "accel" in frame_data and stream.chance(40):
        frame_data["accel"] = _fraction_clamp(_number(frame_data["accel"]) + Fraction(stream.pick(-1, 1), 100),
                                              Fraction(-1, 20), Fraction(1, 20))
    if "curve" in frame_data and stream.chance(40):
        frame_data["curve"] = _fraction_clamp(_number(frame_data["curve"]) + Fraction(stream.pick(-1, 1), 2), -6, 6)
    if "life" in frame_data and stream.chance(60):
        low = 40 if _number(frame_data["life"]) >= 40 else 4
        frame_data["life"] = _whole_clamp(_number(frame_data["life"]) + stream.pick(-40, 40), low, 900)
    if "jitter_angle" in frame_data and stream.chance(40):
        frame_data["jitter_angle"] = _whole_clamp(_number(frame_data["jitter_angle"]) + stream.pick(-10, 10), 0, 180)
    if "size" in frame_data and frame_data["size"] in SIZES and stream.chance(12):
        index = SIZES.index(frame_data["size"])
        frame_data["size"] = SIZES[_whole_clamp(index + stream.pick(-1, 1), 0, len(SIZES) - 1)]
    if isinstance(frame_data.get("origin"), dict):
        origin = frame_data["origin"]
        if "x" in origin and stream.chance(50):
            origin["x"] = _whole_clamp(_number(origin["x"]) + stream.pick(-16, 16), 0, 256)
        if "y" in origin and stream.chance(50):
            origin["y"] = _whole_clamp(_number(origin["y"]) + stream.pick(-16, 16), 0, 240)
    if isinstance(frame_data.get("wobble"), dict):
        wobble = frame_data["wobble"]
        if "amp" in wobble and stream.chance(40):
            wobble["amp"] = _fraction_clamp(_number(wobble["amp"]) + stream.pick(-1, 1), 0, 8)
        if "period" in wobble and stream.chance(40):
            wobble["period"] = _whole_clamp(_number(wobble["period"]) + stream.pick(-10, 10), 10, 120)
    if "warn" in frame_data and stream.chance(40):
        frame_data["warn"] = _whole_clamp(_number(frame_data["warn"]) + stream.pick(-5, 5), 0, 90)
    if isinstance(frame_data.get("moves"), list):
        for step in frame_data["moves"]:
            _jitter_step(step, stream)


def _jitter_candidate(base, desc, index, stream):
    candidate = _engine_numbers(copy.deepcopy(base))
    base_mode = candidate.get("mode", "free")
    modes = desc["modes_allowed"]
    mode = modes[stream.pick(0, len(modes) - 1)] if len(modes) > 1 else modes[0]
    if mode != base_mode:
        candidate.pop("shifts", None)
    _apply_mode(candidate, mode, stream)
    candidate["id"] = f"{desc['id']}_{index:02d}_{base.get('id', 'seed')}"
    candidate["name"] = f"{desc['name']} candidate {index + 1}"
    if "length" in candidate and stream.chance(60):
        candidate["length"] = _whole_clamp(_number(candidate["length"]) + stream.pick(-40, 40), 120, 900)
    if "max_concurrent" in candidate and stream.chance(40):
        candidate["max_concurrent"] = _whole_clamp(
            _number(candidate["max_concurrent"]) + stream.pick(-2, 2), 1, 24)
    frames = candidate.get("frames")
    if isinstance(frames, list):
        for frame_data in frames:
            _jitter_frame(frame_data, stream)
        ends = []
        for frame_data in frames:
            if isinstance(frame_data, dict) and "at" in frame_data:
                count = int(_number(frame_data.get("count", 1)))
                delay = int(_number(frame_data.get("delay", 0)))
                ends.append(int(_number(frame_data["at"])) + max(0, count - 1) * delay)
        if ends and "length" in candidate:
            candidate["length"] = _whole_clamp(max(int(_number(candidate["length"])), max(ends) + 20), 1, 900)
    return _plain(candidate)


def generate_candidates(describe_data, seeds=None):
    """count jittered candidate recipes (plain JSON numbers), deterministic from seed."""
    desc = validate_describe(describe_data)
    pool = _pool(desc, seeds)
    stream = _Stream(desc["seed"])
    out = []
    for index in range(desc["count"]):
        base = pool[stream.pick(0, len(pool) - 1)]
        out.append(_jitter_candidate(base, desc, index, stream))
    return out


def _bot_hits(pattern, seed, kind):
    arena = Arena(pattern, seed)
    source = bots.still if kind == "still" else bots.wander(seed)
    guard = 0
    while not arena.ended and guard < 5000:
        arena.step(source(arena))
        guard += 1
    return arena.hits


def evaluate_recipe(recipe_data, bands=(0, 1, 2), still_seeds=STILL_SEEDS,
                    wander_seeds=WANDER_SEEDS, dodge_budget=DEFAULT_DODGE_BUDGET,
                    hold=12, spare=4):
    """Screen one recipe. Returns a row dict with accepted and reasons."""
    plain = _plain(_engine_numbers(copy.deepcopy(recipe_data)))
    engine_recipe = _engine_numbers(copy.deepcopy(recipe_data))
    reasons = []
    band_results = []
    fingerprint = None
    length = plain.get("length") if isinstance(plain, dict) else None
    total_still = 0
    total_wander = 0
    for band in bands:
        try:
            compiled = compile_pattern(engine_recipe, band)
        except (RecipeError, KeyError, TypeError, ValueError) as err:
            reasons.append(f"compile: band {band} refused ({err})")
            band_results.append({
                "band": band, "fingerprint": None, "length": length,
                "dodge": False, "still_hits": [], "wander_hits": [],
            })
            break
        if fingerprint is None:
            fingerprint = compiled.fingerprint
        length = compiled.length
        plan = dodge.find(compiled, seed=1, hold=hold, spare=spare, most=dodge_budget)
        clean = plan is not None
        still_hits = [_bot_hits(compiled, seed, "still") for seed in still_seeds]
        wander_hits = [_bot_hits(compiled, seed, "wander") for seed in wander_seeds]
        total_still += sum(still_hits)
        total_wander += sum(wander_hits)
        band_results.append({
            "band": band,
            "fingerprint": compiled.fingerprint,
            "length": compiled.length,
            "dodge": clean,
            "still_hits": still_hits,
            "wander_hits": wander_hits,
        })
        if not clean:
            reasons.append(f"dodge: no clean plan at band {band} within {dodge_budget} tries")
            break
    if not reasons and total_still == 0:
        reasons.append(f"still: a still bot was never hit over {len(still_seeds)} seeds")
    return {
        "id": plain.get("id") if isinstance(plain, dict) else None,
        "fingerprint": fingerprint,
        "recipe": plain,
        "band_results": band_results,
        "bot_hits": {"still": total_still, "wander": total_wander},
        "length": length,
        "accepted": not reasons,
        "reasons": reasons,
    }


def _wander_of(row):
    hits = row.get("bot_hits") if isinstance(row, dict) else None
    if isinstance(hits, dict):
        return hits.get("wander", 0)
    return hits or 0


def _length_of(row):
    if isinstance(row, dict):
        if row.get("length") is not None:
            return row["length"]
        recipe_data = row.get("recipe") or {}
        if isinstance(recipe_data, dict) and recipe_data.get("length") is not None:
            return recipe_data["length"]
    return 0


def rank_rows(rows):
    """Survivors first by wander bot hits, then length, then id."""
    return sorted(rows, key=lambda row: (-_wander_of(row), -_length_of(row), str(row.get("id"))))


def build_candidates(describe_data, seeds=None, bands=(0, 1, 2), dodge_budget=DEFAULT_DODGE_BUDGET,
                     still_seeds=STILL_SEEDS, wander_seeds=WANDER_SEEDS):
    """Generate, screen and rank candidates for one describe object."""
    desc = validate_describe(describe_data)
    kept = []
    for recipe_data in generate_candidates(desc, seeds):
        row = evaluate_recipe(recipe_data, bands=bands, still_seeds=still_seeds,
                              wander_seeds=wander_seeds, dodge_budget=dodge_budget)
        if row["accepted"]:
            kept.append(row)
    return rank_rows(kept)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="bhe.bossmaker", description="Jitter, screen and rank boss attack candidates.")
    parser.add_argument("describe", nargs="?", help="describe.json input file")
    parser.add_argument("-o", "--out", default=None, help="candidates.json output file (default: stdout)")
    parser.add_argument("--example", nargs="?", const="describe.json", default=None, metavar="PATH",
                        help="write a sample describe.json to PATH (default: describe.json)")
    parser.add_argument("--dodge-budget", type=int, default=DEFAULT_DODGE_BUDGET,
                        help="dodge search tries allowed per candidate and band")
    args = parser.parse_args(argv)
    if args.example is not None:
        target = write_example(args.out or args.example)
        print(f"wrote {target}")
        return 0
    if not args.describe:
        parser.error("a describe.json path is required unless --example is given")
    try:
        desc = load_describe(args.describe)
        rows = build_candidates(desc, dodge_budget=args.dodge_budget)
    except (BossmakerError, OSError, RecipeError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    text = json.dumps(rows, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
        print(f"{args.out}: {len(rows)} candidates kept of {desc['count']} generated")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
