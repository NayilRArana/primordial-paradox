"""Tests for the tier 0 music engine (engines/music.py).

Run from vm-rebuild:  python3 -m pytest -q engines/test_music.py

All numbers in assertions come from the book's engine description or from
running this package; the tests use a generated 8-beat song at 132 bpm.
"""

import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import pytest

from engines import music

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# Helpers


def _env(empty=False):
    if empty:
        return {}
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    return env


def run_cli(*args, env=None, cwd=ROOT):
    if env is None:
        env = _env()
    return subprocess.run(
        [sys.executable, "-m", "engines.music", *map(str, args)],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
    )


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def all_files(folder):
    folder = Path(folder)
    return {
        p.relative_to(folder).as_posix(): sha(p)
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


def riff_wav(tag, channels, rate, bits, raw):
    block = channels * bits // 8
    fmt = struct.pack("<HHIIHH", tag, channels, rate, rate * block, block, bits)
    body = (
        b"fmt " + struct.pack("<I", len(fmt)) + fmt
        + b"data" + struct.pack("<I", len(raw)) + raw
    )
    return b"RIFF" + struct.pack("<I", 4 + len(body)) + b"WAVE" + body


@pytest.fixture(scope="session")
def song(tmp_path_factory):
    path = tmp_path_factory.mktemp("song") / "song.wav"
    music.make_band_song(str(path), bpm=132.0)
    return path


@pytest.fixture(scope="session")
def result(song, tmp_path_factory):
    out = tmp_path_factory.mktemp("result")
    proc = run_cli(song, "--out", out, "--tier", "0", "--seed", "0")
    assert proc.returncode == 0, proc.stderr
    return out


# ---------------------------------------------------------------------------
# Constants and formats


def test_style_and_instrument_tables():
    assert music.STYLES == (
        "2a03", "mm", "castlevania", "vrc6", "vrc7", "fds", "mmc5",
        "n163", "s5b", "genesis", "snes_mmx", "snes_ff6", "n64",
    )
    assert len(music.STYLE_INFO) == 13
    assert set(music.STYLE_INFO) == set(music.STYLES)
    for name, info in music.STYLE_INFO.items():
        assert info["rate"] in (32000, 44100)
        assert info["channels"] in (1, 2)
        assert info["about"]
    assert music.PITCHED_INSTRUMENTS == (
        "steel_pan", "brass", "organ", "choir", "strum", "bass",
    )
    assert music.DRUM_INSTRUMENTS == (
        "kick", "snare", "hat", "tom", "bongo", "cowbell", "grater", "crash",
    )
    assert len(music.INSTRUMENTS) == 14
    assert len(music.STYLE_PLANS) == 13


def test_wav_roundtrip_16bit_mono_and_stereo(tmp_path):
    rate = 44100
    t = np.arange(rate) / rate
    mono = 0.5 * np.sin(2 * np.pi * 440 * t)
    p1 = tmp_path / "mono.wav"
    music.write_wav(p1, mono, rate)
    x1, r1 = music.read_wav(p1)
    assert r1 == rate and x1.shape == (rate, 1)
    assert abs(x1[0, 0]) < 1e-4 and np.max(np.abs(x1[:, 0] - mono)) < 1e-4

    stereo = np.stack([mono[:32000], -mono[:32000]], axis=1)
    p2 = tmp_path / "stereo.wav"
    music.write_wav(p2, stereo, 32000)
    x2, r2 = music.read_wav(p2)
    assert r2 == 32000 and x2.shape == (32000, 2)
    assert np.max(np.abs(x2[:, 0] + x2[:, 1])) < 1e-4


def test_read_wav_8bit_24bit_and_float(tmp_path):
    rate = 44100
    n = 4410
    t = np.arange(n) / rate
    tone = np.sin(2 * np.pi * 440 * t)

    raw8 = (np.round(128 + 100 * tone)).astype(np.uint8).tobytes()
    p8 = tmp_path / "pcm8.wav"
    p8.write_bytes(riff_wav(1, 1, rate, 8, raw8))
    x8, r8 = music.read_wav(p8)
    assert r8 == rate and x8.shape == (n, 1)
    assert abs(float(np.max(x8)) - 100.0 / 128.0) < 0.02

    ints24 = np.round(0.4 * tone * 8388607).astype(np.int32)
    b = ints24.reshape(-1, 1).astype("<i4").view(np.uint8).reshape(n, 4)[:, :3]
    p24 = tmp_path / "pcm24.wav"
    p24.write_bytes(riff_wav(1, 1, rate, 24, b.tobytes()))
    x24, r24 = music.read_wav(p24)
    assert r24 == rate and x24.shape == (n, 1)
    assert np.max(np.abs(x24[:, 0] - 0.4 * tone)) < 1e-3

    rawf = (0.25 * tone).astype("<f4").tobytes()
    pf = tmp_path / "float32.wav"
    pf.write_bytes(riff_wav(3, 1, rate, 32, rawf))
    xf, rf = music.read_wav(pf)
    assert rf == rate and xf.shape == (n, 1)
    assert np.max(np.abs(xf[:, 0] - 0.25 * tone)) < 1e-6


def test_prepare_audio_stereo_resample_and_refusals():
    rate = 22050
    t = np.arange(rate) / rate
    x = 0.5 * np.sin(2 * np.pi * 440 * t)
    out = music.prepare_audio(x, rate)
    assert out.shape == (44100, 2)
    assert out.dtype == np.float64
    assert float(np.max(np.abs(out))) <= 1.0
    assert np.max(np.abs(out[:, 0] - out[:, 1])) == 0.0

    with pytest.raises(music.EngineError):
        music.prepare_audio(np.zeros(8000), 44100)  # under half a second
    with pytest.raises(music.EngineError):
        music.prepare_audio(np.zeros(44100), 44100)  # silent
    with pytest.raises(music.EngineError):
        music.read_wav(__file__)  # not a wav


def test_note_names_and_fold():
    assert music._note_name(60) == "C-4"
    assert music._note_name(69) == "A-4"
    assert music._note_name(21) == "A-0"
    assert music._note_name(108) == "C-8"
    assert music._fold_to_range(100, 55, 91) == 88
    assert music._fold_to_range(30, 28, 55) == 30
    assert music._fold_to_range(20, 28, 55) == 32
    for p in (20, 30, 60, 72, 100, 110):
        folded = music._fold_to_range(p, 48, 84)
        assert 48 <= folded <= 84
        assert (folded - p) % 12 == 0


# ---------------------------------------------------------------------------
# Tempo and chroma measures


def test_tempo_cost_and_readings():
    grid = [i * 0.125 for i in range(16)]
    assert music.tempo_cost(grid, 120.0) == 0.0
    assert music.tempo_cost([], 120.0) == 1.0
    jitter = [g + (0.06 if i % 2 else 0.0) for i, g in enumerate(grid)]
    cost = music.tempo_cost(jitter, 120.0)
    assert cost > 0.5
    readings = music.tempo_readings(132.0)
    assert readings == {
        "free": 132.0, "half": 66.0, "two_thirds": 88.0, "three_halves": 198.0,
    }
    assert all(58.0 <= v <= 250.0 for v in readings.values())
    doubled = music.tempo_readings(132.0)
    assert "double" not in doubled  # 264 is outside the book's 58..250
    assert music.tempo_readings(60.0)["double"] == 120.0


def test_estimate_bpm_from_grid_onsets():
    assert music.estimate_bpm([]) == 120.0
    sixteenths = [i * 15.0 / 132.0 for i in range(33)]
    assert abs(music.estimate_bpm(sixteenths) - 132.0) < 0.01
    beats = [i * 0.5 for i in range(9)]  # 120 bpm quarter notes
    assert abs(music.estimate_bpm(beats) - 120.0) < 0.01
    eighths = [i * 60.0 / 90.0 / 2.0 for i in range(33)]  # 90 bpm eighths
    assert abs(music.estimate_bpm(eighths) - 90.0) < 0.01


def test_chroma_distance():
    rate = 44100
    t = np.arange(rate * 2) / rate

    def tone(pitches):
        sig = sum(np.sin(2 * np.pi * 440.0 * 2 ** ((p - 69) / 12.0) * t) for p in pitches)
        return sig / len(pitches)

    a = tone([60, 64, 67])
    b = tone([60, 61, 62])
    assert abs(music.chroma_distance(a, a, rate)) < 1e-9
    assert music.chroma_distance(a, b, rate) > 0.3


# ---------------------------------------------------------------------------
# Roles


def test_roles_snap_collapse_fold_and_drums():
    doc = {
        "bpm": 120.0,
        "parts": [
            {"instrument": "organ", "notes": [
                {"start": 0.0, "dur": 0.5, "pitch": 60, "vel": 1.0},
                {"start": 0.0, "dur": 0.5, "pitch": 64, "vel": 1.0},
                {"start": 0.01, "dur": 0.01, "pitch": 72, "vel": 0.5},
            ]},
            {"instrument": "bass", "notes": [
                {"start": 0.0, "dur": 0.5, "pitch": 20, "vel": 0.8},
            ]},
            {"instrument": "kick", "notes": [
                {"start": 0.0, "dur": 0.2, "pitch": None, "vel": 1.0},
            ]},
        ],
    }
    roles = music.build_roles(doc)
    assert roles["lead"] == "organ"
    assert [n["pitch"] for n in roles["lines"]["lead"]] == [72]
    assert [n["pitch"] for n in roles["lines"]["chords"]] == [60, 64]
    assert [n["pitch"] for n in roles["lines"]["bass"]] == [32]
    assert roles["lines"]["drums"][0]["instrument"] == "kick"
    assert roles["lines"]["drums"][0]["pitch"] is None
    assert roles["lines"]["drums"][0]["dur"] == 0.125
    for n in roles["lines"]["lead"] + roles["lines"]["bass"] + roles["lines"]["drums"]:
        assert 1 <= n["vel"] <= 15
        assert abs(n["start"] / roles["grid"] - round(n["start"] / roles["grid"])) < 1e-9

    with pytest.raises(music.EngineError):
        music.build_roles(doc, lead="bass")
    with pytest.raises(music.EngineError):
        music.build_roles(doc, lead="strum")
    with pytest.raises(music.EngineError):
        music.build_roles(doc, lead="brass")  # not in this song
    with pytest.raises(music.EngineError):
        music.build_roles({"bpm": 120, "parts": [
            {"instrument": "kick", "notes": [
                {"start": 0.0, "dur": 0.1, "pitch": 36, "vel": 1.0}]}]})


def test_second_line_picks_next_part():
    doc = {"bpm": 120.0, "parts": [
        {"instrument": "brass", "notes": [
            {"start": i * 0.125, "dur": 0.1, "pitch": 70, "vel": 0.8} for i in range(4)]},
        {"instrument": "organ", "notes": [
            {"start": i * 0.125, "dur": 0.1, "pitch": 60, "vel": 0.8} for i in range(2)]},
        {"instrument": "bass", "notes": [
            {"start": i * 0.125, "dur": 0.1, "pitch": 40, "vel": 0.8} for i in range(6)]},
    ]}
    roles = music.build_roles(doc)
    assert roles["lead"] == "brass"
    assert roles["second"] == "organ"
    assert len(roles["lines"]["bass"]) == 6


# ---------------------------------------------------------------------------
# The generated song and a full run


def test_generated_song_is_valid_and_deterministic(song, tmp_path):
    x, rate = music.read_wav(song)
    assert rate == 44100 and x.shape[0] == int(round(8 * 60.0 / 132.0 * 44100))
    assert x.shape[0] / rate > 0.5
    assert float(np.max(np.abs(x))) > 0.05
    second = tmp_path / "again.wav"
    music.make_band_song(str(second), bpm=132.0)
    assert song.read_bytes() == second.read_bytes()


def test_listener_documents_on_generated_song(result):
    heard = load(result / "heard.json")
    prov = load(result / "provenance.json")
    assert set(heard) == {"bpm", "parts"}
    assert abs(heard["bpm"] - 132.0) < 2.0
    total = 0
    for part in heard["parts"]:
        assert part["instrument"] in music.INSTRUMENTS
        assert part["notes"]
        for n in part["notes"]:
            total += 1
            assert 0.0 <= n["start"]
            assert n["dur"] > 0.0
            assert 0.0 < n["vel"] <= 1.0
            if part["instrument"] in music.DRUM_INSTRUMENTS:
                assert n["pitch"] is None
                if "tone" in n:
                    assert 0.0 <= n["tone"] <= 1.0
            else:
                assert isinstance(n["pitch"], int) and 0 <= n["pitch"] <= 127
                assert "tone" not in n
    assert total >= 10, "the band-generated song should give a usable note file"

    assert set(prov) >= {
        "steps", "parts", "median_match", "lowest_match", "changed_by_search",
        "from_totals", "each",
    }
    assert set(prov["steps"]) == {"network", "openings", "leftover"}
    assert len(prov["each"]) == total
    for rec in prov["each"]:
        assert set(rec) >= {
            "instrument", "pitch", "tone", "start", "dur", "vel", "from",
            "proposed", "changed", "moved_ms", "match", "energy_share",
            "merged",
        }
        assert rec["from"] in ("network", "openings", "leftover")
        assert 0.0 <= rec["match"] <= 1.0
        assert 0.0 <= rec["energy_share"] <= 1.000001
        assert rec["merged"] >= 1
        assert rec["proposed"] == {
            "instrument": rec["instrument"], "pitch": rec["pitch"],
            "tone": rec["tone"], "start": rec["start"], "sure": rec["proposed"]["sure"],
        }
        assert 0.0 <= rec["proposed"]["sure"] <= 1.0
        assert rec["changed"] == []
        assert rec["moved_ms"] == 0.0
    assert prov["from_totals"].get("network", 0) > 0
    assert prov["from_totals"].get("leftover", 0) > 0
    assert prov["from_totals"].get("openings", 0) > 0
    assert sum(prov["from_totals"].values()) == total
    for part in prov["parts"]:
        assert part["instrument"] in music.INSTRUMENTS
        assert part["notes"] == sum(part["from"].values())
    assert prov["median_match"] >= prov["lowest_match"] > 0.0
    assert prov["changed_by_search"] == 0


def test_full_run_outputs_and_manifest(result, song):
    files = all_files(result)
    wanted = {"manifest.json", "prepared.wav", "heard.json", "notes.json",
              "provenance.json", "answers.json"}
    assert wanted.issubset(files)
    for style in music.STYLES:
        assert f"styles/{style}.wav" in files
        assert f"patterns/{style}.txt" in files
    assert len(files) == 6 + 2 * 13

    assert load(result / "answers.json") == {}
    manifest = load(result / "manifest.json")
    assert manifest["engine"] == "engines.music"
    assert manifest["format"] == 1
    assert manifest["tier"] == 0
    assert manifest["seed"] == 0
    assert manifest["command"].startswith("python -m engines.music song.wav --out .")
    assert "--tier 0" in manifest["command"] and "--seed 0" in manifest["command"]
    assert manifest["answers_file"] == "answers.json"
    assert manifest["answers_sha256"] == files["answers.json"]
    assert manifest["code_sha256"] == music.code_sha256()
    assert len(manifest["code_sha256"]) == 64
    assert "numpy" in manifest["tools"] and "python" in manifest["tools"]

    stages = manifest["stages"]
    assert [s["stage"] for s in stages[:3]] == ["prepare", "listen", "tempo"]
    assert [s["stage"] for s in stages[3:]] == [f"render:{s}" for s in music.STYLES]
    assert stages[0]["inputs"] == {"given:song.wav": sha(song)}
    for st in stages:
        assert st["seed"] == 0
        assert st["choices"] == []
        assert st["answers"] is None
        assert st["command"].startswith("python -m engines.music ")
        for name, digest in st["outputs"].items():
            assert name in files
            assert files[name] == digest, name
        for name, digest in st["inputs"].items():
            if name.startswith("given:"):
                continue
            assert files[name] == digest, name
    # every output belongs to exactly one stage
    owned = {}
    for st in stages:
        for name in st["outputs"]:
            owned.setdefault(name, []).append(st["stage"])
    assert all(len(v) == 1 for v in owned.values())
    assert set(owned) == set(files) - {"manifest.json", "answers.json"}

    notes = load(result / "notes.json")
    heard = load(result / "heard.json")
    assert notes["bpm"] == heard["bpm"]
    assert notes["parts"] == heard["parts"]


def test_prepared_and_style_audio_formats(result):
    x, rate = music.read_wav(result / "prepared.wav")
    assert rate == 44100 and x.ndim == 2 and x.shape[1] == 2
    seconds = x.shape[0] / rate
    assert 3.0 < seconds < 4.0
    assert float(np.max(np.abs(x))) <= 1.0 and float(np.max(np.abs(x))) > 0.05
    with wave.open(str(result / "prepared.wav"), "rb") as w:
        assert w.getframerate() == 44100
        assert w.getnchannels() == 2
        assert w.getsampwidth() == 2

    seen = set()
    for style in music.STYLES:
        info = music.STYLE_INFO[style]
        y, yr = music.read_wav(result / "styles" / f"{style}.wav")
        assert yr == info["rate"], style
        assert y.shape[1] == info["channels"], style
        assert abs(y.shape[0] / yr - seconds) < 0.002, style
        assert float(np.max(np.abs(y))) <= 1.0
        assert float(np.max(np.abs(y))) > 0.1, style
        assert float(np.sqrt(np.mean(y ** 2))) > 0.005, style
        seen.add(sha(result / "styles" / f"{style}.wav"))
    assert len(seen) == 13, "every style should make a different sound"
    assert seen  # nonempty


def test_tracker_patterns(result):
    manifest = load(result / "manifest.json")
    total_cells = 0
    for style in music.STYLES:
        text = (result / "patterns" / f"{style}.txt").read_text(encoding="utf-8")
        assert f"style: {style} " in text
        assert "PATTERN 00" in text
        assert "ROW |" in text
        rows = [ln for ln in text.splitlines() if ln[:2].isdigit() and "|" in ln]
        assert 16 <= len(rows) <= music.MAX_STYLE_ROWS, style
        assert len(rows) % 16 == 0
        event_rows = 0
        for ln in rows:
            cells = [c.strip() for c in ln.split("|")[1:]]
            if any(cell and cell != "--- .. ." for cell in cells):
                event_rows += 1
        assert event_rows > 0, f"{style} pattern has no events"
        total_cells += event_rows
        for name in ("PULSE1", "TRIANGLE") if style in ("2a03", "mm", "castlevania") else ():
            assert name in text.splitlines()[0] or name in text
    assert total_cells > 13


def test_check_passes_and_reports_tampering(result, tmp_path):
    ok = run_cli("stages", "check", result)
    assert ok.returncode == 0
    assert "every file matches the manifest" in ok.stdout
    ok2 = run_cli("check", result)
    assert ok2.returncode == 0 and "every file matches the manifest" in ok2.stdout

    copy = tmp_path / "copy"
    shutil.copytree(result, copy)
    wav = copy / "styles" / "2a03.wav"
    data = bytearray(wav.read_bytes())
    data[-1] ^= 1
    wav.write_bytes(bytes(data))
    notes = copy / "notes.json"
    notes.write_bytes(notes.read_bytes() + b" ")
    bad = run_cli("check", copy)
    assert bad.returncode == 1
    assert set(bad.stdout.split()) == {"notes.json", "styles/2a03.wav"}

    (copy / "answers.json").write_text("{}\n ", encoding="utf-8")
    bad2 = run_cli("stages", "check", copy)
    assert bad2.returncode == 1
    assert set(bad2.stdout.split()) == {"notes.json", "styles/2a03.wav", "answers.json"}

    (copy / "styles" / "vrc6.wav").unlink()
    bad3 = run_cli("check", copy)
    assert bad3.returncode == 1
    assert "styles/vrc6.wav" in bad3.stdout.split()


def test_deterministic_across_seed_and_jobs(result, song, tmp_path):
    out2 = tmp_path / "again"
    proc = run_cli(song, "--out", out2, "--tier", "0", "--seed", "5", "--jobs", "3")
    assert proc.returncode == 0, proc.stderr
    first = all_files(result)
    second = all_files(out2)
    assert set(first) == set(second)
    assert [k for k in sorted(first) if first[k] != second[k]] == ["manifest.json"]
    m1 = load(result / "manifest.json")
    m2 = load(out2 / "manifest.json")
    assert m2["seed"] == 5
    assert m1["code_sha256"] == m2["code_sha256"]
    assert [s["outputs"] for s in m1["stages"]] == [s["outputs"] for s in m2["stages"]]
    assert all("--seed 5" in s["command"] for s in m2["stages"])


def test_stage_redo_is_byte_identical(result, tmp_path):
    work = tmp_path / "work"
    shutil.copytree(result, work)
    before = all_files(work)
    env = _env()

    for args in (
        ("prepared.wav", "--out", ".", "--only", "listen", "--tier", "0", "--seed", "0"),
        ("heard.json", "--out", ".", "--only", "tempo", "--tier", "0", "--seed", "0"),
        ("notes.json", "--out", ".", "--only", "render:vrc6", "--tier", "0", "--seed", "0"),
    ):
        proc = run_cli(*args, env=env, cwd=work)
        assert proc.returncode == 0, proc.stderr
    after = all_files(work)
    assert before == after
    assert run_cli("check", work).returncode == 0


def test_subset_styles_order_and_leftovers(song, tmp_path):
    out = tmp_path / "subset"
    proc = run_cli(song, "--out", out, "--styles", "castlevania,2a03,castlevania")
    assert proc.returncode == 0, proc.stderr
    manifest = load(out / "manifest.json")
    assert [s["stage"] for s in manifest["stages"][3:]] == [
        "render:castlevania", "render:2a03",
    ]
    assert sorted(p.name for p in (out / "styles").iterdir()) == [
        "2a03.wav", "castlevania.wav",
    ]
    assert sorted(p.name for p in (out / "patterns").iterdir()) == [
        "2a03.txt", "castlevania.txt",
    ]
    assert run_cli("check", out).returncode == 0

    # Running again into the same folder replaces the manifest; old styles stay.
    proc2 = run_cli(song, "--out", out, "--styles", "vrc6")
    assert proc2.returncode == 0, proc2.stderr
    manifest2 = load(out / "manifest.json")
    assert [s["stage"] for s in manifest2["stages"][3:]] == ["render:vrc6"]
    assert (out / "styles" / "2a03.wav").exists()
    assert run_cli("check", out).returncode == 0


def test_empty_environment_run(song, tmp_path):
    out = tmp_path / "emptyenv"
    proc = run_cli(
        song, "--out", out, "--styles", "2a03", "--seed", "0",
        env=_env(empty=True),
    )
    assert proc.returncode == 0, proc.stderr
    assert (out / "manifest.json").exists()
    assert (out / "styles" / "2a03.wav").exists()
    assert run_cli("check", out).returncode == 0


def test_refusals_write_nothing(song, tmp_path):
    bad = tmp_path / "bad"
    bad.mkdir()
    short = bad / "short.wav"
    music.write_wav(short, 0.3 * np.sin(2 * np.pi * 440 * np.arange(8000) / 44100), 44100)
    silent = bad / "silent.wav"
    music.write_wav(silent, np.zeros(44100), 44100)
    notwav = bad / "note.txt"
    notwav.write_text("hello", encoding="utf-8")
    named = bad / "prepared.wav"
    shutil.copy(song, named)
    answers = tmp_path / "answers.json"
    answers.write_text("{}", encoding="utf-8")
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")

    cases = [
        ([bad / "missing.wav", "--out", tmp_path / "o_missing"], 1),
        ([song, "--out", tmp_path / "o_tier1", "--tier", "1"], 2),
        ([song, "--out", tmp_path / "o_tier4", "--tier", "4"], 2),
        ([song, "--out", tmp_path / "o_style", "--styles", "bogus"], 1),
        ([song, "--out", tmp_path / "o_style2", "--styles", ""], 1),
        ([song, "--out", tmp_path / "o_ans", "--answers", answers], 1),
        ([song, "--out", tmp_path / "o_ans2", "--answers", broken], 1),
        ([short, "--out", tmp_path / "o_short"], 1),
        ([silent, "--out", tmp_path / "o_silent"], 1),
        ([notwav, "--out", tmp_path / "o_notwav"], 1),
        ([named, "--out", tmp_path / "o_named"], 1),
    ]
    for args, code in cases:
        proc = run_cli(*args)
        assert proc.returncode == code, (args, proc.returncode, proc.stderr)
    for name in ("o_tier1", "o_tier4", "o_style", "o_style2", "o_ans", "o_ans2",
                 "o_short", "o_silent", "o_notwav", "o_named"):
        assert not (tmp_path / name).exists(), name
    assert not (tmp_path / "missing.wav").exists()

    # bad stage name and bad answers JSON both leave an existing folder untouched
    out = tmp_path / "existing"
    out.mkdir()
    proc = run_cli("notes.json", "--out", out, "--only", "render:bogus")
    assert proc.returncode == 1
    assert list(out.iterdir()) == []
