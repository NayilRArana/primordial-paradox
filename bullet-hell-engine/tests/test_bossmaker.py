"""Bossmaker: jittered candidates, dodge and still bot screening, ranking, CLI."""

import copy
import json
import subprocess
import sys
from fractions import Fraction

import pytest

from bhe import bossmaker
from bhe.recipe import compile_pattern
from helpers import ENGINE, frame, pattern


def describe(**over):
    out = {
        "id": "testboss",
        "name": "Test Boss",
        "seed": 12345,
        "count": 4,
        "modes_allowed": ["free"],
        "themes": [],
    }
    out.update(over)
    return out


def plain_numbers(node):
    if isinstance(node, float):
        return Fraction(str(node))
    if isinstance(node, dict):
        return {key: plain_numbers(value) for key, value in node.items()}
    if isinstance(node, list):
        return [plain_numbers(value) for value in node]
    return node


def solid_wall_recipe():
    frames = [
        frame(at=10, origin={"x": x, "y": 54}, speed=Fraction("1.5"), angle=90, life=300, size=32)
        for x in (48, 72, 96, 120, 144, 168, 192)
    ]
    return pattern(*frames, id="solid_wall", name="Solid Wall", length=200, max_concurrent=24)


def test_example_writes_a_valid_describe(tmp_path):
    target = tmp_path / "describe.json"
    assert bossmaker.main(["--example", str(target)]) == 0
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data == bossmaker.EXAMPLE_DESCRIBE
    assert bossmaker.validate_describe(data) == data
    assert set(data) == {"id", "name", "seed", "count", "modes_allowed", "themes"}


@pytest.mark.parametrize("bad", [
    {"count": 0},
    {"count": -1},
    {"seed": True},
    {"modes_allowed": []},
    {"modes_allowed": ["bogus"]},
    {"modes_allowed": ["free", "free"]},
    {"themes": "fan"},
    {"id": ""},
    {"name": ""},
])
def test_describe_validation_refuses_bad_fields(bad):
    with pytest.raises(ValueError):
        bossmaker.validate_describe(describe(**bad))


def test_describe_validation_refuses_missing_and_unknown():
    data = describe()
    del data["seed"]
    with pytest.raises(ValueError):
        bossmaker.validate_describe(data)
    with pytest.raises(ValueError):
        bossmaker.validate_describe(describe(extra_field=1))


def test_generate_is_deterministic_and_compiles_at_every_band():
    seeds = bossmaker.seed_recipes()
    snapshot = copy.deepcopy(seeds)
    first = bossmaker.generate_candidates(describe(), seeds)
    second = bossmaker.generate_candidates(describe(), seeds)
    assert first == second
    assert seeds == snapshot
    assert len(first) == 4
    assert len({row["id"] for row in first}) == 4
    for recipe_data in first:
        assert recipe_data["id"].startswith("testboss_")
        engine_recipe = plain_numbers(recipe_data)
        for band in (0, 1, 2):
            compiled = compile_pattern(engine_recipe, band)
            assert compiled.length == recipe_data["length"]
            assert 1 <= compiled.length <= 900
        for frame_data in recipe_data["frames"]:
            assert 0 <= float(frame_data["speed"]) <= 4
            assert 1 <= frame_data["count"] <= 24
            assert 0 <= frame_data["delay"] <= 12
            assert 4 <= frame_data["life"] <= 900
            assert frame_data["size"] in (8, 16, 32)
            assert 0 <= frame_data["spread"] <= 360
            assert 0 <= frame_data["angle"] <= 359


def test_generate_changes_with_seed():
    one = bossmaker.generate_candidates(describe(seed=1))
    two = bossmaker.generate_candidates(describe(seed=2))
    assert one != two


def test_solid_wall_candidate_is_rejected():
    row = bossmaker.evaluate_recipe(
        solid_wall_recipe(), bands=(0,), dodge_budget=600)
    assert row["accepted"] is False
    assert any("dodge" in reason for reason in row["reasons"])
    assert row["band_results"][0]["dodge"] is False


def test_trivial_candidate_a_still_bot_never_meets_is_rejected():
    recipe_data = pattern(
        frame(at=10, origin={"x": 50, "y": 80}, speed=1, angle=180, life=200, size=8),
        id="trivial", name="Trivial", length=120)
    row = bossmaker.evaluate_recipe(recipe_data, bands=(0,), dodge_budget=600)
    assert row["accepted"] is False
    assert any("still" in reason for reason in row["reasons"])
    assert row["band_results"][0]["dodge"] is True
    assert row["band_results"][0]["still_hits"] == [0, 0, 0]


def test_ranking_puts_more_wander_hits_first_then_length():
    rows = [
        {"id": "b", "bot_hits": {"wander": 3}, "length": 500},
        {"id": "a", "bot_hits": {"wander": 3}, "length": 600},
        {"id": "c", "bot_hits": {"wander": 9}, "length": 100},
    ]
    assert [row["id"] for row in bossmaker.rank_rows(rows)] == ["c", "a", "b"]


def test_cli_example_is_deterministic_and_output_rows_are_ranked(tmp_path):
    desc_path = tmp_path / "describe.json"
    out_path = tmp_path / "candidates.json"
    out_path2 = tmp_path / "candidates2.json"
    desc_path.write_text(json.dumps(describe()), encoding="utf-8")
    for target in (out_path, out_path2):
        done = subprocess.run(
            [sys.executable, "-m", "bhe.bossmaker", str(desc_path), "--out", str(target)],
            cwd=ENGINE, capture_output=True, text=True, timeout=300)
        assert done.returncode == 0, done.stderr
    assert out_path.read_bytes() == out_path2.read_bytes()
    rows = json.loads(out_path.read_text(encoding="utf-8"))
    assert isinstance(rows, list)
    keys = [(row["bot_hits"]["wander"], row["length"]) for row in rows]
    assert keys == sorted(keys, reverse=True)
    for row in rows:
        assert set(row) >= {"id", "fingerprint", "recipe", "band_results", "bot_hits"}
        assert row["id"].startswith("testboss_")
        assert row["bot_hits"]["still"] > 0
        assert [band["band"] for band in row["band_results"]] == [0, 1, 2]
        assert all(band["dodge"] for band in row["band_results"])
        engine_recipe = plain_numbers(row["recipe"])
        assert compile_pattern(engine_recipe, 0).fingerprint == row["fingerprint"]
        assert row["band_results"][0]["fingerprint"] == row["fingerprint"]
