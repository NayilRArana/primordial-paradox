"""Flash step sound: exact regeneration and wav parameters per REBUILD 1.7."""

import importlib.util
import json
import math
import struct
import subprocess
import sys
import wave

from helpers import ENGINE

SOUND_DIR = ENGINE / "sound"
MAKER = SOUND_DIR / "make_flash_step.py"
WAV = SOUND_DIR / "sfx_pp_flash_step.wav"


def load_maker():
    spec = importlib.util.spec_from_file_location("make_flash_step", MAKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_wav(path):
    with wave.open(str(path), "rb") as wav:
        params = {
            "channels": wav.getnchannels(),
            "sampwidth": wav.getsampwidth(),
            "framerate": wav.getframerate(),
            "nframes": wav.getnframes(),
        }
        raw = wav.readframes(params["nframes"])
    samples = list(struct.unpack(f"<{params['nframes']}h", raw))
    return params, samples


def test_maker_contract_constants():
    maker = load_maker()
    assert maker.SAMPLE_RATE == 44100
    assert maker.CHANNELS == 1
    assert maker.SAMPWIDTH == 2
    assert maker.DURATION_S == 0.32
    assert maker.PEAK_DBFS == -3
    assert maker.SEED == 2
    assert maker.N_SAMPLES == 14112


def test_committed_wav_parameters_and_peak():
    params, samples = read_wav(WAV)
    assert params == {"channels": 1, "sampwidth": 2, "framerate": 44100, "nframes": 14112}
    assert abs(params["nframes"] / params["framerate"] - 0.32) < 1e-9
    peak = max(abs(value) for value in samples)
    expected = round(32767 * 10 ** (-3 / 20))
    assert abs(peak - expected) <= 1
    assert abs(20 * math.log10(peak / 32767) + 3) < 0.1
    assert peak < 32767
    assert any(samples)
    json.dumps(params)  # params stay plain JSON numbers


def test_regeneration_matches_committed_bytes(tmp_path):
    regenerated = tmp_path / "sfx_pp_flash_step.wav"
    done = subprocess.run(
        [sys.executable, str(MAKER), "--out", str(regenerated)],
        cwd=ENGINE, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    assert regenerated.read_bytes() == WAV.read_bytes()


def test_regeneration_is_deterministic(tmp_path):
    outputs = []
    for index in range(2):
        target = tmp_path / f"regen{index}.wav"
        done = subprocess.run(
            [sys.executable, str(MAKER), str(target)],
            cwd=ENGINE, capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr
        outputs.append(target.read_bytes())
    assert outputs[0] == outputs[1] == WAV.read_bytes()
