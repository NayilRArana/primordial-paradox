"""Tests for the rebuilt tier 0 art engine.

Run from the project folder:
    python -m pytest -q engines/art/tests/test_art_engine.py

Everything is offline: numpy, Pillow and pytest. One session fixture runs the
whole pipeline on ghost.png; the other two run it on ghost_rough.png and
knight.png so the rough-input claims are checked on a real file too.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageChops, ImageOps

from engines.art import common

ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "engines" / "art" / "examples"
SEED = 8


def run_cli(*args, cwd=None):
    return subprocess.run(
        [sys.executable, "-m", "engines.art", *[str(a) for a in args]],
        cwd=str(cwd or ROOT), capture_output=True, text=True)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@pytest.fixture(scope="session")
def ghost(tmp_path_factory):
    out = tmp_path_factory.mktemp("ghost")
    done = run_cli("all", EXAMPLES / "ghost.png", "--out", out, "--seed", SEED)
    assert done.returncode == 0, done.stderr
    return out


@pytest.fixture(scope="session")
def rough(tmp_path_factory):
    out = tmp_path_factory.mktemp("rough")
    done = run_cli("all", EXAMPLES / "ghost_rough.png", "--out", out, "--seed", SEED)
    assert done.returncode == 0, done.stderr
    return out


@pytest.fixture(scope="session")
def knight(tmp_path_factory):
    out = tmp_path_factory.mktemp("knight")
    done = run_cli("all", EXAMPLES / "knight.png", "--out", out, "--seed", SEED)
    assert done.returncode == 0, done.stderr
    return out


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---- the example drawings ------------------------------------------------

def test_three_examples_exist_and_are_drawings():
    for name in ("ghost.png", "knight.png", "ghost_rough.png"):
        path = EXAMPLES / name
        assert path.exists(), name
        image = Image.open(path).convert("L")
        assert image.size == (512, 512)
    rough_values = len(set(np.asarray(Image.open(EXAMPLES / "ghost_rough.png").convert("L")).ravel().tolist()))
    clean_values = len(set(np.asarray(Image.open(EXAMPLES / "ghost.png").convert("L")).ravel().tolist()))
    assert rough_values > clean_values, "the rough ghost should carry noise and shading"


# ---- stage 1: lines --------------------------------------------------------

def test_lines_png_is_a_clean_448_square(ghost):
    image = Image.open(ghost / "lines.png")
    assert image.size == (448, 448)
    assert image.mode == "L"
    arr = np.asarray(image)
    assert set(np.unique(arr).tolist()) == {0, 255}
    ink = arr < 128
    assert 0.02 < ink.mean() < 0.20

    info = load(ghost / "lines.json")
    assert info["stage"] == "lines"
    assert info["size"] == 448
    assert info["gap_bridged"] == 0
    assert info["closed_areas"] >= 3
    assert info["line_width"] > 4
    assert [int(k) for k in sorted(info["candidates"], key=int)] == [0, 8, 16, 24, 32, 48]


def test_rough_ghost_is_cleaned_bridged_and_still_closes(ghost, rough):
    clean = load(ghost / "lines.json")
    info = load(rough / "lines.json")
    assert info["gap_bridged"] > 0, "a real break in the rough ghost should be bridged"
    assert info["closed_areas"] >= clean["closed_areas"]
    assert info["specks_removed"] > 50, "the grey specks should be dropped"
    assert info["closed_areas"] >= 3, "the ghost body, arms or eyes stay closed"
    assert "no closed areas" not in info["warnings"]


def test_lines_accepts_other_pillow_modes_and_exif(tmp_path):
    from engines.art import lines

    base = Image.open(EXAMPLES / "ghost.png").convert("L")
    cases = {}
    rgb = tmp_path / "rgb.jpg"
    base.convert("RGB").save(rgb, quality=95)
    cases["jpeg"] = rgb
    rgba = tmp_path / "rgba.png"
    image = base.convert("RGBA")
    image.putalpha(255)
    image.save(rgba)
    cases["rgba"] = rgba
    sixteen = tmp_path / "grey16.png"
    arr = np.asarray(base, dtype=np.uint16) * 257
    Image.fromarray(arr).save(sixteen)
    assert Image.open(sixteen).mode.startswith("I")
    cases["grey16"] = sixteen
    rotated = tmp_path / "turned.jpg"
    exif = Image.Exif()
    exif[0x0112] = 6  # turn 90 degrees clockwise
    base.transpose(Image.Transpose.ROTATE_90).save(rotated, quality=95, exif=exif)

    for name, path in cases.items():
        out = tmp_path / ("out_" + name)
        result = lines.run(path, out, seed=0)
        assert (out / "lines.png").exists(), name
        assert Image.open(out / "lines.png").size == (448, 448)
        assert load(out / "lines.json")["closed_areas"] >= 3, name

    # the EXIF turn should put the picture the right way round, not on its side
    turned = Image.open(rotated)
    fixed = ImageOps.exif_transpose(turned)
    assert fixed.size == base.size
    lines.run(rotated, tmp_path / "out_exif", seed=0)
    turned_ink = np.asarray(Image.open(tmp_path / "out_exif" / "lines.png")) < 128
    right_way = tmp_path / "out_right"
    lines.run(rgb, right_way, seed=0)
    right_ink = np.asarray(Image.open(right_way / "lines.png")) < 128
    overlap = (turned_ink & right_ink).sum() / float(max(1, turned_ink.sum()))
    assert overlap > 0.8


def test_lines_refuses_blank_and_missing(tmp_path):
    blank = tmp_path / "blank.png"
    Image.new("L", (300, 300), 255).save(blank)
    done = run_cli("lines", "--in", blank, "--out", tmp_path / "out1")
    assert done.returncode == 1
    assert "no lines found" in done.stderr
    assert not (tmp_path / "out1" / "lines.png").exists()

    done = run_cli("lines", "--in", tmp_path / "nope.png", "--out", tmp_path / "out2")
    assert done.returncode == 1
    assert "not found" in done.stderr or "cannot open" in done.stderr


# ---- stage 2: concept ------------------------------------------------------

def test_concept_sheet_and_colours(ghost):
    sheet = Image.open(ghost / "concept.png")
    assert sheet.size == (766, 480)
    assert sheet.mode == "RGB"

    colored = Image.open(ghost / "colored.png")
    assert colored.size == (448, 448) and colored.mode == "RGBA"
    rgba = np.asarray(colored)
    unique = len(set(map(tuple, rgba.reshape(-1, 4).tolist())))
    assert unique <= 6, "black, four scheme colours and see-through only"

    parts = np.asarray(Image.open(ghost / "parts.png"))
    assert parts.shape == (448, 448)
    assert set(np.unique(parts).tolist()) >= {0, 255, 1, 2}
    assert (parts == 255).sum() > 500

    info = load(ghost / "concept.json")
    assert info["stage"] == "concept"
    assert info["scheme"] == "holly"
    assert info["areas"] == 5
    assert len(info["regions"]) == 5
    assert info["regions"][0]["face"] is True
    assert len(info["eyes"]) == 1 and len(info["eyes"][0]) == 2
    assert any(region["highlight"] for region in info["regions"])
    paired = [r for r in info["regions"] if r["pair"]]
    assert len(paired) == 4, "two mirror pairs: the glints and the arms"
    for region in paired:
        mate = next(r for r in info["regions"] if r["id"] == region["pair"])
        assert region["colour"] == mate["colour"], "mirrored areas share a colour"
        assert region["pair"] == mate["id"]
    assert len(info["tied_schemes"]) >= 2


def test_concept_seed_turns_a_tie(ghost, tmp_path):
    work = tmp_path / "lines"
    work.mkdir()
    shutil.copy(ghost / "lines.png", work / "lines.png")
    shutil.copy(ghost / "lines.json", work / "lines.json")
    done = run_cli("concept", "--in", work / "lines.png", "--out", work, "--seed", "1")
    assert done.returncode == 0, done.stderr
    first = load(work / "concept.json")
    assert first["seed"] == 1
    assert first["scheme"] == "tin"
    assert Image.open(work / "colored.png").size == (448, 448)


def test_eight_schemes_of_four_colours():
    assert len(common.SCHEMES) == 8
    names = [name for name, _colours in common.SCHEMES]
    assert len(set(names)) == 8
    for _name, colours in common.SCHEMES:
        assert len(colours) == 4
        for colour in colours:
            assert len(colour) == 6 and all(c in "0123456789abcdef" for c in colour)


# ---- stage 3: sprites ------------------------------------------------------

def sprite_colour_index(sprite_path, colours):
    lookup = {common.hex_rgb(c): index for index, c in enumerate(colours)}
    rgba = np.asarray(Image.open(sprite_path))
    out = np.full(rgba.shape[:2], -1, dtype=np.int16)
    for (r, g, b, a), yx in zip(rgba.reshape(-1, 4).tolist(),
                              np.indices(rgba.shape[:2]).reshape(2, -1).T.tolist()):
        if a == 255:
            out[yx[0], yx[1]] = lookup[(r, g, b)]
    return out


def test_sprite_palette_outline_and_tile_rule(ghost):
    info = load(ghost / "sprite.json")
    size = info["size"]
    assert size == 48
    image = Image.open(ghost / "sprite.png")
    assert image.size == (size, size) and image.mode == "RGBA"
    rgba = np.asarray(image)
    assert len(set(map(tuple, rgba.reshape(-1, 4).tolist()))) <= 6

    index = sprite_colour_index(ghost / "sprite.png", info["colours"])
    opaque = index >= 0

    # every pixel that touches see-through is black, the outline rule
    padded = np.pad(opaque, 1, constant_values=False)
    edge = opaque & (~padded[:-2, 1:-1] | ~padded[2:, 1:-1] | ~padded[1:-1, :-2] | ~padded[1:-1, 2:])
    assert edge.sum() > 50
    assert (index[edge] == 0).all()

    # every 8 by 8 tile keeps to one of the two sets, plus black
    sets = [set(s) for s in info["sets"]]
    assert len(sets) == 2 and all(len(s) == 2 for s in sets)
    ox, oy = info["tile_offset"]
    for ty in range((size + 7) // 8 + 1):
        for tx in range((size + 7) // 8 + 1):
            y0, x0 = ty * 8 - oy, tx * 8 - ox
            tile = index[max(0, y0):min(size, y0 + 8), max(0, x0):min(size, x0 + 8)]
            used = set(np.unique(tile[tile >= 0]).tolist())
            assert used.issubset({0} | sets[0]) or used.issubset({0} | sets[1]), (tx, ty, used)

    assert info["eyes_found"] is True
    assert len(info["eyes"]) == 2
    for x0, y0, x1, y1 in info["eyes"]:
        assert 0 <= x0 < x1 <= size and 0 <= y0 < y1 <= size
        assert (index[y0:y1, x0:x1] == 0).sum() > 0
    assert info["lost_areas"] == 0
    assert info["black_share"] < 0.5


def test_sprite_swinging_part_is_off_centre(ghost):
    info = load(ghost / "sprite.json")
    parts = np.asarray(Image.open(ghost / "sprite_parts.png"))
    assert parts.shape == (48, 48)
    swing = info["swinging_part"]
    assert isinstance(swing, int)
    assert swing in set(np.unique(parts).tolist())
    ys, xs = np.nonzero(parts == swing)
    assert abs(xs.mean() - 24) > 0.2 * 48, "the swinging part sits out to one side"


def test_sprites_stage_runs_at_several_sizes(ghost, tmp_path):
    for size in (16, 32, 128):
        out = tmp_path / ("size_%d" % size)
        done = run_cli("sprites", "--in", ghost / "concept.json", "--out", out,
                       "--seed", SEED, "--size", size)
        assert done.returncode == 0, done.stderr
        info = load(out / "sprite.json")
        assert info["size"] == size
        assert Image.open(out / "sprite.png").size == (size, size)
        assert info["eyes_found"] is True
        assert Image.open(out / "sprite_sheet.png").width > 0


def test_size_must_be_allowed():
    with pytest.raises(ValueError):
        common.parse_size(15)
    with pytest.raises(ValueError):
        common.parse_size(136)
    with pytest.raises(ValueError):
        common.parse_size(24.5)
    assert common.parse_size(48) == 48
    assert common.parse_size(16) == 16
    assert common.parse_size(128) == 128


# ---- stage 4: animation ----------------------------------------------------

def test_animation_sheet_has_thirteen_frames(ghost):
    sheet = Image.open(ghost / "sheet.png")
    assert sheet.size == (832, 64)
    assert sheet.mode == "RGBA"
    info = load(ghost / "sheet.json")
    assert info["frame_count"] == 13
    assert info["frame_w"] == 64 and info["frame_h"] == 64
    assert len(info["frames"]) == 13
    assert len(set(info["frames"])) == 13
    assert info["foot"] == [32, 56]

    seen = []
    for name in ("idle", "bob", "blink", "windup", "hurt"):
        move = info["moves"][name]
        assert len(move["frames"]) == len(move["ms"])
        seen.extend(move["frames"])
    assert sorted(seen) == list(range(13)), "the five moves cover every frame once"

    assert info["moves"]["idle"] == {"frames": [0, 1], "ms": [480, 480], "loop": True}
    assert info["moves"]["bob"] == {"frames": [2, 3, 4, 5], "ms": [140, 140, 140, 140], "loop": True}
    assert info["moves"]["windup"]["ms"] == [160, 420, 220]
    assert info["moves"]["hurt"]["ms"] == [90, 330]
    blink = info["moves"]["blink"]
    assert blink["ms"][1] == 130 and blink["loop"] is False
    assert blink["ms"][0] == info["wait_ms"]
    assert 1200 <= info["wait_ms"] < 2400 and info["wait_ms"] % 120 == 0
    assert 1 <= info["bounce"] <= 3
    assert info["swinging_part"] == load(ghost / "sprite.json")["swinging_part"]

    frames = [sheet.crop((i * 64, 0, (i + 1) * 64, 64)) for i in range(13)]

    def changed(a, b):
        return int((np.asarray(frames[a]) != np.asarray(frames[b])).any(axis=2).sum())

    assert changed(0, 1) > 0, "idle breathes"
    assert changed(6, 7) > 0, "blink closes the eyes"
    assert changed(2, 3) > 0, "bob lifts the body"
    assert changed(8, 9) > 0, "windup leans"
    assert changed(11, 12) > 0, "hurt changes"
    assert changed(6, 7) < 200, "a blink is only a few eye pixels"
    assert changed(0, 1) < 300, "idle breathing is small"


def test_animation_carries_swinging_part_from_a_sprite_with_none(ghost, tmp_path):
    work = tmp_path / "sprite"
    work.mkdir()
    for name in ("sprite.png", "sprite_parts.png", "sprite.json"):
        shutil.copy(ghost / name, work / name)
    info = load(work / "sprite.json")
    info["swinging_part"] = "none"
    work.joinpath("sprite.json").write_text(json.dumps(info), encoding="utf-8")
    done = run_cli("animation", "--in", work / "sprite.json", "--out", work, "--seed", SEED)
    assert done.returncode == 0, done.stderr
    sheet = load(work / "sheet.json")
    assert sheet["swinging_part"] == "none"
    assert Image.open(work / "sheet.png").size == (832, 64)


# ---- stage 5: video --------------------------------------------------------

def test_video_is_512_by_486_with_limited_colours(ghost):
    info = load(ghost / "video.json")
    assert (info["width"], info["height"]) == (512, 486)
    assert info["milliseconds"] == 86
    assert info["sky"] == "084058" and info["sky_name"] == "navy"
    assert info["sky_cost"] == 0
    assert info["snow_dots"] == 70
    assert info["palette_colours"] <= 55
    assert len(info["moves"]) == 8

    gif = Image.open(ghost / "video.gif")
    assert gif.size == (512, 486)
    assert gif.n_frames == info["frames"] == 151
    assert gif.info.get("loop") == 0
    gif.seek(0)
    first = gif.convert("RGB")
    colours = len(set(map(tuple, np.asarray(first).reshape(-1, 3).tolist())))
    assert colours <= 55
    assert np.asarray(first)[0, 0].tolist() == list(common.hex_rgb("084058"))

    gif.seek(6)
    later = gif.convert("RGB")
    assert (np.asarray(first) != np.asarray(later)).any(), "the snow falls"
    # the text strip is at the bottom left: some black pixels there
    bottom = np.asarray(first)[456:486, 0:200]
    assert (bottom.sum(axis=2) == 0).sum() > 10


def test_video_sky_choice_follows_brightness(ghost, tmp_path):
    info = load(ghost / "video.json")
    body = common.hex_rgb(load(ghost / "concept.json")["colours"][1])
    sky = common.hex_rgb(info["sky"])
    assert common.brightness(body) > 200
    assert abs(common.brightness(sky) - common.brightness(body)) >= 90 or info["sky_name"] == "black"
    assert info["sky"] in [value for _name, value in common.SKY_CHOICES]


# ---- manifests, determinism, refusal rules ---------------------------------

def test_manifest_lists_every_stage_and_output(ghost):
    manifest = load(ghost / "manifest.json")
    assert manifest["seed"] == SEED and manifest["tier"] == 0 and manifest["size"] == 48
    assert sorted(manifest["stages"]) == sorted(["lines", "concept", "sprites", "animation", "video"])
    assert len(manifest["outputs"]) == 14
    for name, digest in manifest["outputs"].items():
        assert (ghost / name).exists(), name
        assert sha256(ghost / name) == digest, name
    assert manifest["inputs"], "inputs are recorded with their hashes"
    for name, record in manifest["stages"].items():
        assert record["seed"] == SEED and record["tier"] == 0
        assert "--seed" in record["command"] and "8" in record["command"]
        assert "--tier" in record["command"] and "0" in record["command"]
        assert isinstance(record["choices"], list)
        for choice in record["choices"]:
            assert {"choice", "pick", "command", "why"} <= set(choice)
    assert load(ghost / "answers.json") == {}


def test_verify_passes_then_catches_tamper(ghost, tmp_path):
    done = run_cli("verify", ghost)
    assert done.returncode == 0, done.stderr
    assert "every output matches its hash" in done.stdout

    copy = tmp_path / "copy"
    shutil.copytree(ghost, copy)
    target = copy / "sprite.png"
    data = bytearray(target.read_bytes())
    data[-20] ^= 0xFF
    target.write_bytes(bytes(data))
    done = run_cli("verify", copy)
    assert done.returncode == 1
    assert "MISMATCH sprite.png" in done.stdout

    (copy / "sheet.json").unlink()
    done = run_cli("verify", copy)
    assert done.returncode == 1
    assert "MISSING sheet.json" in done.stdout


def test_same_seed_gives_the_same_bytes(ghost, tmp_path):
    again = tmp_path / "again"
    done = run_cli("all", EXAMPLES / "ghost.png", "--out", again, "--seed", SEED)
    assert done.returncode == 0, done.stderr
    manifest = load(ghost / "manifest.json")
    for name, digest in manifest["outputs"].items():
        assert sha256(again / name) == digest, "%s differs on a second run" % name
    again_manifest = load(again / "manifest.json")
    assert again_manifest["outputs"] == manifest["outputs"]
    assert again_manifest["seed"] == manifest["seed"] == SEED
    assert load(again / "answers.json") == {}


def test_rough_and_knight_pipeline_results(rough, knight):
    rough_concept = load(rough / "concept.json")
    assert rough_concept["areas"] == 5
    assert len(rough_concept["eyes"]) == 1
    rough_sprite = load(rough / "sprite.json")
    assert rough_sprite["eyes_found"] is True
    assert rough_sprite["lost_areas"] == 0
    assert load(rough / "video.json")["frames"] == 151
    assert Image.open(rough / "video.gif").size == (512, 486)

    knight_lines = load(knight / "lines.json")
    knight_concept = load(knight / "concept.json")
    knight_sprite = load(knight / "sprite.json")
    assert knight_lines["closed_areas"] >= 5
    assert knight_concept["areas"] >= 9
    assert len(knight_concept["eyes"]) >= 1
    assert knight_sprite["eyes_found"] is True
    assert knight_sprite["lost_areas"] == 0
    assert len(knight_concept["tied_schemes"]) >= 2
    assert load(knight / "manifest.json")["outputs"]
    assert len(load(knight / "manifest.json")["outputs"]) == 14


def test_single_stage_chain_builds_and_verifies(ghost, tmp_path):
    out = tmp_path / "chain"
    done = run_cli("lines", "--in", EXAMPLES / "ghost.png", "--out", out, "--seed", "4")
    assert done.returncode == 0, done.stderr
    done = run_cli("concept", "--in", out / "lines.png", "--out", out, "--seed", "4")
    assert done.returncode == 0, done.stderr
    manifest = load(out / "manifest.json")
    assert sorted(manifest["stages"]) == ["concept", "lines"]
    assert (out / "concept.png").exists()
    assert load(out / "concept.json")["seed"] == 4
    done = run_cli("verify", out)
    assert done.returncode == 0 and "every output matches its hash" in done.stdout


def test_a_run_never_writes_over_its_input(tmp_path):
    work = tmp_path / "same"
    work.mkdir()
    shutil.copy(EXAMPLES / "ghost.png", work / "lines.png")
    before = sha256(work / "lines.png")
    done = run_cli("all", work / "lines.png", "--out", work, "--seed", SEED)
    assert done.returncode == 1
    assert "would be written" in done.stderr
    assert sha256(work / "lines.png") == before


def test_tier_and_answers_are_refused_at_tier_0(tmp_path):
    done = run_cli("all", EXAMPLES / "ghost.png", "--out", tmp_path / "t1", "--tier", "1")
    assert done.returncode == 2
    assert "tier 1" in done.stderr

    answers = tmp_path / "answers.json"
    answers.write_text("{}", encoding="utf-8")
    done = run_cli("all", EXAMPLES / "ghost.png", "--out", tmp_path / "t2", "--answers", answers)
    assert done.returncode == 1
    assert "tier 0 asks no model" in done.stderr

    done = run_cli("all", EXAMPLES / "ghost.png", "--out", tmp_path / "t3", "--answers", tmp_path / "none.json")
    assert done.returncode == 1
    done = run_cli("all", EXAMPLES / "ghost.png", "--out", tmp_path / "t4", "--size", "15")
    assert done.returncode == 2
    assert "size" in done.stderr


def test_verify_needs_a_manifest(tmp_path):
    done = run_cli("verify", tmp_path)
    assert done.returncode == 1
    assert "no manifest.json" in done.stderr


def test_no_model_or_network_import(tmp_path):
    out = tmp_path / "offline"
    done = run_cli("all", EXAMPLES / "ghost.png", "--out", out, "--seed", "0")
    assert done.returncode == 0, done.stderr
    for source in (ROOT / "engines" / "art").glob("*.py"):
        text = source.read_text(encoding="utf-8").lower()
        for banned in ("import anthropic", "import requests", "import urllib", "import socket", "openai"):
            assert banned not in text, (source.name, banned)
