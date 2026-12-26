"""Make sound/sfx_pp_flash_step.wav, the flash step sound.

Contract (REBUILD 1.7): 0.32 s, mono, 44100 Hz, 16 bit, peak -3 dBFS,
seed 2. A thump falling from 190 to 45 Hz, noise through two band
filters climbing from 500 to 7000 Hz in 75 ms, and crackles at
4200 Hz that thin out. The noise stream is the engine LCG from
bhe/fixed.py (state * 1664525 + 1013904223 mod 2^32), so the bytes
are the same on every run and every machine. Standard library only.
"""

import argparse
import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 44100
CHANNELS = 1
SAMPWIDTH = 2
DURATION_S = 0.32
PEAK_DBFS = -3
SEED = 2
N_SAMPLES = int(SAMPLE_RATE * DURATION_S)          # 14112

THUMP_START_HZ = 190.0
THUMP_END_HZ = 45.0
NOISE_START_HZ = 500.0
NOISE_END_HZ = 7000.0
NOISE_CLIMB_S = 0.075
NOISE_Q = 1.0
CRACKLE_HZ = 4200.0

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE / "sfx_pp_flash_step.wav"


def _next(state):
    return (state * 1664525 + 1013904223) % 4294967296


def _bandpass_coeffs(center_hz, q, rate):
    """RBJ bandpass biquad coefficients, normalised by a0."""
    w0 = 2.0 * math.pi * center_hz / rate
    alpha = math.sin(w0) / (2.0 * q)
    cos_w0 = math.cos(w0)
    a0 = 1.0 + alpha
    return (
        alpha / a0,
        0.0,
        -alpha / a0,
        -2.0 * cos_w0 / a0,
        (1.0 - alpha) / a0,
    )


class _Bandpass:
    """One biquad band filter with two samples of state."""

    def __init__(self):
        self.x1 = self.x2 = self.y1 = self.y2 = 0.0

    def step(self, coeffs, value):
        b0, b1, b2, a1, a2 = coeffs
        out = b0 * value + b1 * self.x1 + b2 * self.x2 - a1 * self.y1 - a2 * self.y2
        self.x2 = self.x1
        self.x1 = value
        self.y2 = self.y1
        self.y1 = out
        return out


def _crackle_bursts(state):
    """Burst starts, lengths and strengths. Gaps grow, so bursts thin out."""
    bursts = []
    pos = int(0.004 * SAMPLE_RATE)
    gap = 140.0
    while pos < N_SAMPLES - 60:
        state = _next(state)
        strength = 0.45 + 0.55 * (state / 4294967296.0)
        bursts.append((pos, strength))
        gap = gap * 1.22 + 10.0
        pos += int(gap)
    return bursts, state


def render_samples():
    """The flash step as 16 bit sample values, peak exactly -3 dBFS."""
    state = SEED % 4294967296
    bursts, state = _crackle_bursts(state)
    crackle = [0.0] * N_SAMPLES
    burst_len = 48
    for start, strength in bursts:
        fade = math.exp(-(start / SAMPLE_RATE) / 0.08)
        for k in range(burst_len):
            if start + k >= N_SAMPLES:
                break
            env = strength * fade * math.exp(-k / 12.0) * (1.0 - math.exp(-k / 2.0))
            crackle[start + k] += env * math.sin(2.0 * math.pi * CRACKLE_HZ * k / SAMPLE_RATE)

    first = _Bandpass()
    second = _Bandpass()
    phase = 0.0
    mix = []
    for index in range(N_SAMPLES):
        t = index / SAMPLE_RATE
        # Thump: pitch falls exponentially from 190 to 45 Hz over the sound.
        freq = THUMP_START_HZ * (THUMP_END_HZ / THUMP_START_HZ) ** (t / DURATION_S)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        thump_env = (1.0 - math.exp(-t / 0.003)) * math.exp(-t / 0.075)
        thump = math.sin(phase) * thump_env
        # Noise: engine LCG, then two band filters climbing to 7000 Hz in 75 ms.
        state = _next(state)
        noise = 2.0 * (state / 4294967296.0) - 1.0
        climb = min(1.0, t / NOISE_CLIMB_S)
        center = NOISE_START_HZ * (NOISE_END_HZ / NOISE_START_HZ) ** climb
        coeffs = _bandpass_coeffs(center, NOISE_Q, SAMPLE_RATE)
        noise = second.step(coeffs, first.step(coeffs, noise))
        noise_env = (1.0 - math.exp(-t / 0.0015)) * math.exp(-t / 0.09)
        mix.append(0.6 * thump + 0.5 * noise * noise_env + 0.4 * crackle[index])

    peak = max(abs(value) for value in mix)
    target = round(32767 * 10 ** (PEAK_DBFS / 20.0))
    scale = target / (peak * 32767.0) if peak > 0 else 0.0
    samples = []
    for value in mix:
        sample = int(round(value * scale * 32767.0))
        samples.append(max(-32768, min(32767, sample)))
    return samples


def write_wav(path, samples):
    """Write samples as a mono 16 bit 44100 Hz wav file."""
    target = Path(path)
    raw = struct.pack(f"<{len(samples)}h", *samples)
    with wave.open(str(target), "wb") as wav:
        wav.setnchannels(CHANNELS)
        wav.setsampwidth(SAMPWIDTH)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(raw)
    return target


def make(path=None):
    """Render the flash step and write it to path (default beside this file)."""
    return write_wav(path if path is not None else DEFAULT_OUT, render_samples())


def main(argv=None):
    parser = argparse.ArgumentParser(prog="make_flash_step", description="Make sfx_pp_flash_step.wav.")
    parser.add_argument("out", nargs="?", default=None, help="output wav path")
    parser.add_argument("--out", dest="out_option", default=None, help="output wav path")
    args = parser.parse_args(argv)
    target = make(args.out_option or args.out)
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
