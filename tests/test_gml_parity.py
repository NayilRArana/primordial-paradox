"""The engine against the game: same constants, and the same outcome as the GML on the game's own patterns."""

import json
import math
import re
import types

import pytest

from bhe import arena as ar
from bhe import fixed as fx
from bhe import recipe
from gml_reference import Reference
from helpers import GAME, GAME_PATTERNS, M1, frame, pattern

needs_game = pytest.mark.skipif(not GAME_PATTERNS.exists(), reason="the parent game checkout is not here")
SEEDS = range(1, 9)


def supported():
    out = []
    for path in (M1, GAME_PATTERNS):
        for raw in (recipe.read_file(path).values() if path.exists() else ()):
            try:
                out.append((raw, recipe.compile_pattern(raw)))
            except recipe.RecipeError as err:
                assert "not supported in Milestone 1" in str(err), err       # a refusal, never a load failure
    # No supported game pattern uses every origin, so two recipes here do: one fixed, one aimed.
    for aim in ("fixed", "at_marker"):
        raw = pattern(*(frame(at=20 * i, count=3, spread=70, delay=4, origin=origin, angle=50 * i, speed=2, size=size)
                        for i, (origin, size) in enumerate([("top", 8), ("bottom", 16), ("left", 8), ("right", 32),
                                                            ("corner", 8), ("corner", 16), ("centre", 8)])),
                      id="origins_" + aim, aim=aim, length=200)
        out.append((raw, recipe.compile_pattern(raw)))
    return out


@needs_game
def test_constants_match_pp_config():
    text = (GAME / "game/scripts/pp_config/pp_config.gml").read_text(encoding="utf-8")
    macros = dict(re.findall(r"^#macro (PP_\w+) (\d+)\s*(?://.*)?$", text, re.M))
    for gml, ours in {"PP_ARENA_W": ar.ARENA_W, "PP_ARENA_H": ar.ARENA_H, "PP_ARENA_CX": ar.ARENA_CX,
                      "PP_ARENA_CY": ar.ARENA_CY, "PP_MARKER_SIZE": ar.MARKER_SIZE,
                      "PP_MARKER_SPEED": ar.MARKER_SPEED, "PP_HITBOX_INSET": ar.HITBOX_INSET,
                      "PP_INVULN_STEPS": ar.INVULN_STEPS, "PP_SPAWN_EXCLUSION": ar.SPAWN_EXCLUSION,
                      "PP_ARENA_WARN_STEPS": ar.WARN_STEPS, "PP_ARENA_CAP_STEPS": ar.CAP_STEPS}.items():
        assert int(macros[gml]) == ours, gml


def masks(style, seed):
    """Still, or a new random direction every 11 ticks, or every 3."""
    hold = {"still": 0, "slow": 11, "twitchy": 3}[style]
    s, n, mask = fx.rng_seed(seed * 7919), 0, 0
    while True:
        if hold and n % hold == 0:
            s = fx.rng_next(s)
            mask = fx.rng_int(s, 0, 15)
        n += 1
        yield mask


def near_edge(r):
    """True when the GML's own hit or leave-the-box decision this tick was closer than one position unit (1/256 px)."""
    for x, y, _, _, _, _, size, _ in r.hz:
        reach = size / 2
        hit = max(abs(x + reach - r.mx - 4), abs(y + reach - r.my - 4)) - reach
        box = [x + size - 48, 208 - x, y + size - 70, 170 - y]
        if min(map(abs, [hit] + box)) < 1 / 256:
            return True
    return False


def compare(raw, pat, seed, style):
    """Step both in lockstep. Returns (worst position gap in px, GML hits, whether an edge call went the other way).

    Any difference that is not such an edge call fails here.
    """
    a, r = ar.Arena(pat, seed), Reference(raw, seed)
    worst, hits = 0.0, 0
    for mask in masks(style, seed):
        close = near_edge(r)
        ours = a.step(mask)
        theirs = r.step(mask & 1, mask >> 1 & 1, mask >> 2 & 1, mask >> 3 & 1)
        where = (pat.id, seed, style, a.tick)
        hits += theirs
        # Age and ticks spent outside: the second shows a leave-the-box call at once, not when the hazard is removed.
        same = (ours == theirs and a.ended == r.ended
                and [(h.age, h.outside_steps) for h in a.hazards] == [(h[5], h[7]) for h in r.hz])
        if not same:
            assert close or near_edge(r), where
            return worst, hits, True            # the two runs are different runs from here on
        assert a.rng == r.rng and a.cursor == r.cursor, where
        worst = max(worst, abs(a.x / 256 - r.mx), abs(a.y / 256 - r.my))
        for h, g in zip(a.hazards, r.hz):
            worst = max(worst, abs(h.x / 256 - g[0]), abs(h.y / 256 - g[1]))
        if a.ended:
            assert a.cleared == r.cleared and a.hits == r.hits, where
            return worst, hits, False


def test_plays_like_the_gml():
    runs = hits = edges = 0
    for raw, pat in supported():
        for seed in SEEDS:
            for style in ("still", "slow", "twitchy"):
                worst, h, edge = compare(raw, pat, seed, style)
                assert worst < 0.05, (pat.id, seed, style)
                runs, hits, edges = runs + 1, hits + h, edges + edge
    print(f"{runs} runs, {hits} GML hits, {edges} settled by less than 1/256 px")
    assert hits > 0
    assert edges * 100 <= runs          # measured 2026-12-15 over 40 seeds: 11 in 3840


@pytest.fixture(scope="module")
def check_data():
    """tools/check_data.py, the game's own Python mirror of the GML.

    The uploaded copy had the word "key" scrubbed to "k3y", which breaks every sort(key=...). That one word is put back
    in memory; the file itself is never touched, and a clean checkout runs unchanged.
    """
    path = GAME / "tools/check_data.py"
    if not path.exists():
        pytest.skip("the parent game checkout is not here")
    module = types.ModuleType("check_data")
    module.__file__ = str(path)
    exec(compile(path.read_text(encoding="utf-8").replace("k3y=", "key="), str(path), "exec"), module.__dict__)
    return module


def test_paths_match_the_games_own_simulator(check_data):
    """Written by the game's agents, not by this engine's, so it is the outside opinion. Its marker stands still."""
    compared = 0
    for raw, pat in supported():
        plain = json.loads(json.dumps(raw, default=float))
        for seed in SEEDS:
            theirs = check_data.simulate(plain, seed, True)["paths"]
            a, ours, ids = ar.Arena(pat, seed), [], {}
            while not a.ended:
                a.step(0)
                for h in a.hazards:
                    if h not in ids:
                        ids[h] = len(ours)
                        ours.append([])
                    ours[ids[h]].append((h.x / 256, h.y / 256))
            assert len(ours) == len(theirs)
            for mine, (start, *path) in zip(ours, theirs):
                # check_data aims before the exclusion push, the GML after it, so an aimed spawn that was pushed differs.
                half = 24 + 0.01
                if raw["aim"] == "at_marker" and any(
                        abs(math.hypot(start[0] + s / 2 - 128, start[1] + s / 2 - 120)) < half for s in (8, 16, 32)):
                    continue
                for (x, y), (gx, gy) in zip(mine, path):
                    assert abs(x - gx) < 0.05 and abs(y - gy) < 0.05, (pat.id, seed)
                    compared += 1
    assert compared > 10000


def test_milestone_patterns_are_legal_game_data(check_data):
    """patterns/m1.json could be pasted into data/patterns/all.json: schema, concurrency and exclusion all hold."""
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((GAME / "data/schemas/patterns.schema.json").read_text(encoding="utf-8"))
    data = json.loads(M1.read_text(encoding="utf-8"))
    jsonschema.validate(data, schema)
    for raw in data["patterns"]:
        for seed in SEEDS:
            got = check_data.simulate(raw, seed)
            assert got["finished"] and got["exclusion_violations"] == 0 and got["peak"] <= raw["max_concurrent"], raw["id"]
