"""Every attack the game can play can be dodged, and the tools that say so are right."""

import json
import random
import shutil
from fractions import Fraction

import pytest

from bhe import all_seeds, arena, dodge, prove, recipe
from bhe import fixed as fx
from bhe.attacks import attacks
from helpers import GAME, GAME_PATTERNS, frame, pattern

needs_game = pytest.mark.skipif(not GAME_PATTERNS.exists(), reason="the parent game checkout is not here")
needs_cc = pytest.mark.skipif(not (shutil.which("cc") or shutil.which("gcc")), reason="no C compiler")


@needs_game
def test_every_attack_in_the_game_has_a_proof_that_holds():
    told = []
    prove.check(GAME, seeds=40, say=told.append)
    rows = prove.load()
    assert told == [f"{len(rows)} attacks: every proof holds"] and len(rows) >= len(attacks(GAME))
    assert {r["pattern"] for r in rows} == set(recipe.read_file(GAME_PATTERNS))
    assert all(r["full"]["spare"] == prove.SPARE and r["full"]["hold"] >= prove.HOLD for r in rows if not r["random"])


@needs_game
def test_attacks_follow_the_games_data():
    found = attacks(GAME)
    assert ("percy_wall", 2, Fraction("1.3")) in found                 # Percy's third mercy band, from a phase row
    assert "morgan" in found[("officer_paperwork", 0, Fraction(1))]    # only reached through a TALK answer
    # A PCSO is tier 1, so heat 5 is four over: band 2, five percent faster for each.
    assert ("sig_police_pcso", 2, Fraction("1.2")) in found and ("sig_police_pcso", 1, Fraction("1.05")) in found
    assert ("tutorial_slow_rain", 1, Fraction("1.05")) not in found    # sailors have neither bands nor heat


def test_a_false_proof_is_caught(monkeypatch, tmp_path):
    raw = pattern(frame(origin={"x": 60, "y": 116}, speed=2, life=100), length=120)
    pat = recipe.compile_pattern(raw)
    with pytest.raises(prove.ProofError, match="touched"):
        prove.play(pat, [[0, 120]], 1, arena.FULL_RATE, 0)
    plan = dodge.find(pat)
    prove.play(pat, plan, 1, arena.FULL_RATE, 4)
    with pytest.raises(prove.ProofError, match="touched"):
        prove.play(pat, plan, 1, arena.FULL_RATE, 60)


def test_an_impossible_pattern_is_not_proven():
    """A wall of 32 px blocks across the whole box, with no gap. The search must come back empty."""
    wall = [frame(origin={"x": 40 + 28 * i, "y": 40}, size=32, speed=2, angle=90, life=200) for i in range(7)]
    pat = recipe.compile_pattern(pattern(*wall, length=200))
    assert all(dodge.find(pat, 1, hold, 0, most=1500) is None for hold in (12, 4))
    gap = recipe.compile_pattern(pattern(*wall[:4], *wall[5:], length=200))
    assert dodge.find(gap, 1, 12, 0) is not None


def test_plans_are_ones_a_person_could_play():
    pat = recipe.compile_pattern(pattern(*(frame(at=20 * i, origin="top", angle=90, speed=2) for i in range(8)), length=260))
    for seed in range(5):
        plan = dodge.find(pat, seed, 12, 4)
        assert all(ticks >= 12 for _, ticks in plan[:-1])
        prove.play(pat, plan, seed, arena.FULL_RATE, 4)


# ---- all_seeds.c against the engine

def straight(rng):
    """A random pattern of the kind all_seeds models."""
    frames = []
    for _ in range(rng.randint(1, 5)):
        origin = rng.choice(["top", "bottom", "left", "right", {"x": rng.randint(40, 220), "y": rng.randint(60, 180)}])
        frames.append(frame(at=rng.randint(0, 90), count=rng.randint(1, 3), spread=rng.randint(0, 90), delay=rng.randint(0, 9),
                            origin=origin, angle=rng.randint(0, 359), speed=Fraction(rng.randint(4, 40), 10),
                            accel=rng.choice([0, 0, Fraction(3, 100), Fraction(-2, 100)]), life=rng.randint(20, 160),
                            size=rng.choice([8, 16, 32]), jitter_angle=rng.choice([0, 6, 20, 90])))
    return recipe.compile_pattern(pattern(*frames, length=150))


def plans_for(rng):
    return [[[rng.choice(dodge.MASKS), rng.randint(5, 40)] for _ in range(8)] for _ in range(3)]


@needs_cc
def test_the_seed_checker_never_calls_a_touched_plan_safe():
    """On random patterns, plans and seeds. It may refuse a plan the engine clears only for its own stated reason: the
    plan stands inside the 24 px exclusion as something spawns."""
    rng, agreed, safe = random.Random(5), 0, 0
    for _ in range(60):
        pat, plans = straight(rng), plans_for(rng)
        checker = all_seeds.Checker(pat, 2)
        for plan in plans:
            text = checker.text([plan])
            for seed in (rng.randrange(1 << 32), 0, (1 << 32) - 1):
                says = checker.run(text, seed, seed + 1)[1] == 0
                truth = prove._clean(pat, plan, seed, 2)
                assert truth or not says, (pat.fingerprint, plan, seed)
                agreed += says == truth
                safe += says
    assert safe > 25 and agreed > 400


@needs_cc
def test_the_look_up_gives_the_same_count_as_playing_every_seed_out():
    """Long ranges go through the table, short ones do not."""
    rng = random.Random(11)
    for _ in range(6):
        pat = straight(rng)
        checker = all_seeds.Checker(pat, 1)
        text = checker.text(plans_for(rng) + [[[0, 10]]])
        size, start = 1 << 20, rng.randrange(1 << 31)
        whole = checker.run(text, start, start + size)[1]
        halves = [checker.run(text, start + i * size // 2, start + (i + 1) * size // 2)[1] for i in range(2)]
        assert whole == sum(halves)


@needs_cc
def test_the_seed_checker_refuses_what_it_does_not_model():
    for over in ({"curve": 1}, {"wobble": {"amp": 2, "period": 20}}, {"origin": "corner"}):
        with pytest.raises(ValueError, match="only models"):
            all_seeds.Checker(recipe.compile_pattern(pattern(frame(**over))), 4)
    with pytest.raises(ValueError, match="only models"):
        all_seeds.Checker(recipe.compile_pattern(pattern(frame(), aim="at_marker")), 4)


def test_proof_file_is_plain_json():
    if prove.BOOK.exists():
        data = json.loads(prove.BOOK.read_text(encoding="utf-8"))
        assert data["format"] == 1 and fx.RNG_MOD == all_seeds.SEEDS
