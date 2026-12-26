"""The engine against the game: same constants, and the same outcome as the GML on the game's own patterns."""

import json
import math
from fractions import Fraction
import re
import types

import pytest

from bhe import arena as ar
from bhe import fixed as fx
from bhe import recipe
from gamemaker.fix_aim import fixed_text
from gml_reference import Reference
from helpers import CHECK, GAME, GAME_PATTERNS, M1, engine_only

needs_game = pytest.mark.skipif(not GAME_PATTERNS.exists(), reason="the parent game checkout is not here")
SEEDS = range(1, 4)


def supported():
    out = []
    for path in (M1, CHECK, GAME_PATTERNS):        # CHECK uses every origin, which no game pattern does
        for raw in (recipe.read_file(path).values() if path.exists() else ()):
            for band, mult in ((0, 1), (1, Fraction("1.15")), (2, Fraction("1.3"))):
                if band == 0 or path == GAME_PATTERNS or "motion" in raw["id"]:
                    out.append((raw, recipe.compile_pattern(raw, band, mult)))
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


def near_edge(r, reach_of_doubt):
    """True when the GML's own hit or leave-the-box decision this tick was closer than reach_of_doubt, in px."""
    for h in r.hz:
        (x, y), size = r.place(h), h[6]
        hit = max(abs(x + size / 2 - r.mx - 4), abs(y + size / 2 - r.my - 4)) - size / 2
        box = [h[0] + size - 48, 208 - h[0], h[1] + size - 70, 170 - h[1]]
        if min(map(abs, [hit] + box)) < reach_of_doubt:
            return True
    return False


def compare(raw, pat, seed, style):
    """Step both in lockstep. Returns (worst position gap in px, GML hits, whether an edge call went the other way).

    An edge call is a decision the GML made by less than the two had drifted apart, or less than 1/256 px. Any other
    difference fails here.
    """
    a, r = ar.Arena(pat, seed), Reference(raw, seed, band=pat.band, speed_mult=pat.speed_mult)
    half_speed = style == "tipsy"
    worst, hits, limit = 0.0, 0, 0.05
    for mask in masks("slow" if half_speed else style, seed):
        doubt = worst + 1 / 256
        first = a.cursor
        close = near_edge(r, doubt)
        ours = a.step(mask, 32768 if half_speed else ar.FULL_RATE)
        theirs = r.step(mask & 1, mask >> 1 & 1, mask >> 2 & 1, mask >> 3 & 1, 0.5 if half_speed else 1.0)
        where = (pat.id, pat.band, seed, style, a.tick)
        hits += theirs
        # Age and ticks spent outside: the second shows a leave-the-box call at once, not when the hazard is removed.
        same = (ours == theirs and a.ended == r.ended
                and [(h.age, h.outside_steps) for h in a.hazards] == [(h[5], h[7]) for h in r.hz])
        if not same:
            assert close or near_edge(r, doubt), where
            return worst, hits, True            # the two runs are different runs from here on
        assert a.rng == r.rng and a.cursor == r.cursor, where
        worst = max(worst, abs(a.x / 256 - r.mx), abs(a.y / 256 - r.my))
        for h, g in zip(a.hazards, r.hz):
            (x, y), (gx, gy) = h.place(), r.place(g)
            worst = max(worst, abs(x / 256 - gx), abs(y / 256 - gy))
        # A spawn asked for right beside the player is thrown out to 24 px along the line between them, which multiplies
        # the thousandths of a pixel the two players differ by. So the limit grows with how close it was asked for.
        for ev in pat.events[first:a.cursor]:
            if ev.origin in ("point", "centre"):
                ox, oy = (ev.ox, ev.oy) if ev.origin == "point" else (ar.CX, ar.CY)
                near = math.hypot(ox / 256 + ev.size / 2 - r.mx - 4, oy / 256 + ev.size / 2 - r.my - 4)
                if near < 24:
                    limit = max(limit, 0.05 + 24 * 0.01 / max(near, 0.1))
        assert worst < limit, where
        if a.ended:
            assert a.cleared == r.cleared and a.hits == r.hits, where
            return worst, hits, False


def test_plays_like_the_gml():
    runs = hits = edges = 0
    for raw, pat in supported():
        for seed in SEEDS:
            for style in ("still", "slow", "twitchy", "tipsy"):
                _, h, edge = compare(raw, pat, seed, style)
                runs, hits, edges = runs + 1, hits + h, edges + edge
    print(f"{runs} runs, {hits} GML hits, {edges} settled by less than 1/256 px")
    assert hits > 0
    assert edges * 100 <= 3 * runs


@pytest.fixture(scope="module")
def check_data():
    """tools/check_data.py, the game's own Python mirror of the GML.

    The uploaded copy had the word "key" scrubbed to "k3y", which breaks every sort(key=...). That one word is put back
    in memory, and so is gamemaker/fix_aim.py when the checkout does not have it yet. The file itself is never touched.
    """
    path = GAME / "tools/check_data.py"
    if not path.exists():
        pytest.skip("the parent game checkout is not here")
    module = types.ModuleType("check_data")
    module.__file__ = str(path)
    text = fixed_text("tools/check_data.py", path.read_text(encoding="utf-8").replace("k3y=", "key="))
    exec(compile(text, str(path), "exec"), module.__dict__)
    return module


def test_paths_match_the_games_own_simulator(check_data):
    """Written by the game's agents, not by this engine's, so it is the outside opinion. Its marker stands still."""
    compared = skipped = 0
    for raw, pat in supported():
        if engine_only(raw):
            skipped += 1
            continue
        plain = check_data.apply_band(json.loads(json.dumps(raw, default=float)), pat.band, float(pat.speed_mult))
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
            for mine, (_start, *path) in zip(ours, theirs):
                for (x, y), (gx, gy) in zip(mine, path):
                    assert abs(x - gx) < 0.05 and abs(y - gy) < 0.05, (pat.id, seed)
                    compared += 1
    print(f"skipped {skipped} engine-only recipes")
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
