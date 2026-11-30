"""NES 2A03 style sound effects for Primordial Paradox, synthesised from scratch.

Why this file exists
--------------------
The game needs a small, consistent set of menu, text, battle, magic and world
sounds before any of it can be wired into GML. There is no sample library in
this project and there never will be: the plan's ground rule is that every
sound is original. So each effect here is built from the four voices the real
chip has (two pulses, a triangle and a noise channel), with the pulse duties
12.5, 25 and 50 percent, the APU 15 bit LFSR in both its short (93 cycle) and
long (4 to 4068 cycle) modes, per effect envelopes and per effect pitch
sweeps. Nothing is loaded from disk and nothing is sampled.

How it relates to the music renderer
------------------------------------
The noise generator is not reimplemented. ``render_chip.lfsr_cycle`` and
``render_chip.NOISE_PERIODS`` are the project's one copy of the APU noise
hardware, so a sound effect and the title theme never disagree about what the
chip does. The pulse and triangle here are vectorised with a phase accumulator
because a sound effect sweeps its pitch every sample, which the MIDI renderer
never has to do.

Outputs, all deterministic (same bytes on every run)
---------------------------------------------------
  assets\\audio\\sfx\\<name>.wav    44100 Hz, mono, 16 bit PCM
  assets\\audio\\sfx\\<name>.ogg    Vorbis, quality 5, via ffmpeg
  assets\\audio\\sfx\\manifest.json  name, length, peak, voices, purpose
  output\\sfx_preview_3x.png       contact sheet of every waveform at 3x

Every one shot effect is normalised to a peak of -3 dBFS and gets a 5 ms raised
cosine fade at each end, so no file starts or ends on a step. A 20 Hz one pole
high pass (the APU's output capacitor, in effect) removes the DC bias that a
short burst of low noise otherwise carries.

`car_engine_loop` and `wind_quay` are the two files that loop (the drive holds the engine from shot 2 to
shot 12 of knowledge/DRIVE-SHOT-LIST.md, and the Town Quay holds the hurricane for as long as the storm is
up), so they are built as genuine loops instead: every voice in them is periodic in the file length, they
carry no fade, and the high pass is primed with the file's own tail so the filter is already in
steady state at sample 0. A fade at the seam would duck the loop once per lap,
which is the click spec 12 rule 3 exists to avoid. Their OGGs also carry
LOOPSTART and LOOPLENGTH, because rule 3 says loop points come from the file.

Usage:
    python tools\\sfx.py               build everything under the project root
    python tools\\sfx.py --out DIR     build into another folder (tests do this)
    python tools\\sfx.py --no-ogg      waveforms only, for a fast run
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import wave
from typing import Callable

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import render_chip  # noqa: E402  (the project's one copy of the APU noise hardware)

ROOT = os.path.dirname(_HERE)
OUT_REL = os.path.join("assets", "audio", "sfx")
PREVIEW_DIR_REL = "output"
PREVIEW_NAME = "sfx_preview_3x.png"
PREVIEW_SCALE = 3

SR = 44100
FADE_MS = 5.0
PEAK_DBFS = -3.0
PEAK = 10.0 ** (PEAK_DBFS / 20.0)
BIT_DEPTH = 16
LIMITER_KNEE = 0.95
# The one pole DC blocker corner, in Hz. Below the lowest thing the chip can play
# (the triangle bottoms out around 27 Hz) so it removes bias, not notes.
DC_BLOCK_HZ = 20.0

# The effects that loop instead of firing once. A loop must not be faded, because the
# fade is at both ends of the file and the file is played round and round: the seam
# would duck every lap. So the high pass is primed with the loop's own tail instead,
# which leaves the filter in the steady state a repeat would have given it.
LOOPING = {"car_engine_loop", "wind_quay", "park_ambient", "water_quay"}
LOOP_WARMUP_S = 0.10

# APU noise periods, in CPU cycles, from the hardware table.
NOISE_PERIODS = render_chip.NOISE_PERIODS
# The short mode taps bit 6, which gives a 93 cycle period.
SHORT_PERIOD = 93.0
CPU_HZ = 1789772.5

DUTY_12 = 0.125
DUTY_25 = 0.25
DUTY_50 = 0.5


# --------------------------------------------------------------- oscillators


def hz(midi: float) -> float:
    """Equal tempered frequency of a MIDI note number."""
    return 440.0 * 2.0 ** ((midi - 69.0) / 12.0)


def _count(duration: float) -> int:
    return max(1, int(round(duration * SR)))


def _times(duration: float) -> np.ndarray:
    return np.arange(_count(duration), dtype=np.float64) / SR


def _freqs(duration: float, f0: float, f1: float, curve: str = "exp") -> np.ndarray:
    """Per sample frequency from f0 to f1. Exponential by default, which is
    what a pitch sweep by ear is; linear is offered for a noise whoosh."""
    n = _count(duration)
    if f0 == f1 or n == 1:
        return np.full(n, float(f0))
    x = np.linspace(0.0, 1.0, n)
    if curve == "lin":
        return f0 + (f1 - f0) * x
    return f0 * (f1 / float(f0)) ** x


def pulse(freqs: np.ndarray, duty: float) -> np.ndarray:
    """A 2A03 pulse, DC centred so it does not bias the mix."""
    phase = np.cumsum(np.broadcast_to(freqs, freqs.shape)) / SR
    return (phase % 1.0 < duty).astype(np.float64) - float(duty)


def triangle(freqs: np.ndarray) -> np.ndarray:
    """The 16 step 2A03 triangle: 32 samples per period, quantised steps."""
    phase = np.cumsum(np.broadcast_to(freqs, freqs.shape)) / SR
    step = (phase * 32.0) % 32.0
    return 2.0 * np.abs(step - 16.0) / 16.0 - 1.0


def noise(duration: float, period0: float, period1: float, short: bool,
          curve: str = "exp") -> np.ndarray:
    """APU noise with a swept period, in CPU cycles.

    The short mode is the 93 cycle LFSR (a metallic buzz); the long mode runs
    from 4 cycles (bright hiss) to 4068 (a low rumble).
    """
    n = _count(duration)
    if short:
        periods = _freqs(duration, period0 if period0 else SHORT_PERIOD,
                         period1 if period1 else SHORT_PERIOD, curve)
        periods = np.maximum(periods, 4.0)
    else:
        periods = _freqs(duration, period0, period1, curve)
        periods = np.clip(periods, 4.0, 4068.0)
    clock_rate = CPU_HZ / periods
    clocks = np.cumsum(clock_rate / SR).astype(np.int64)
    bits = render_chip.lfsr_cycle(short)
    return bits[clocks % 32767].astype(np.float64) * 2.0 - 1.0


# ------------------------------------------------------------------ envelopes


def _envelope(duration: float, tau: float, attack_ms: float = 2.0,
              release_ms: float = 4.0) -> np.ndarray:
    """Attack ramp, exponential decay, short release, all per sample.

    The release matters: effects lay notes end to end, and a note that stops on
    a non zero sample is a click.
    """
    n = _count(duration)
    t = np.arange(n, dtype=np.float64) / SR
    attack = min(n, max(1, int(round(attack_ms * SR / 1000.0))))
    env = np.exp(-t / max(tau, 1e-4))
    ramp = np.linspace(0.0, 1.0, attack)
    env[:attack] *= ramp
    release = min(n, max(1, int(round(release_ms * SR / 1000.0))))
    if release > 1:
        env[-release:] *= np.linspace(1.0, 0.0, release)
    return env


def _mix_at(target: np.ndarray, start: float, piece: np.ndarray, gain: float = 1.0) -> None:
    i = int(round(start * SR))
    if i >= target.size:
        return
    end = min(target.size, i + piece.size)
    target[i:end] += gain * piece[: end - i]


def _notes(total: float, voice: str, notes: list[tuple], duty: float | None = None,
           gain: float = 1.0, curve: str = "exp", attack_ms: float = 2.0) -> np.ndarray:
    """Render a sequence of notes into one buffer.

    A note is (start_seconds, length_seconds, f_start, f_end, tau). For the
    noise voices f_start and f_end are periods in CPU cycles instead of Hz.
    """
    out = np.zeros(_count(total), dtype=np.float64)
    for start, length, f0, f1, tau in notes:
        if voice.startswith("noise"):
            length = min(length, total - start)
            if length <= 0:
                continue
            wave = noise(length, f0, f1, short=(voice == "noise_short"), curve=curve)
        else:
            duty = 0.5 if duty is None else duty
            wave = pulse(_freqs(length, f0, f1, curve), duty) if voice.startswith("pulse") \
                else triangle(_freqs(length, f0, f1, curve))
        _mix_at(out, start, wave * _envelope(length, tau, attack_ms), gain)
    return out


def _duty_name(duty: float) -> str:
    """Name a pulse voice the way the manifest lists it: pulse_12.5, pulse_25, pulse_50."""
    return "pulse_%g" % round(duty * 100.0, 3)


def _fanfare(total: float, notes: list[tuple], duty_lead: float, duty_harmony: float,
             harmony: float = 4.0, bass: list[tuple] | None = None) -> tuple[np.ndarray, list[str]]:
    """A lead pulse, a parallel harmony a few semitones below, and a triangle bass."""
    lead = _notes(total, "pulse", [(s, l, hz(m), hz(m2), tau) for s, l, m, m2, tau in notes],
                  duty=duty_lead, gain=1.0)
    harm = _notes(total, "pulse", [(s, l, hz(m - harmony), hz(m2 - harmony), tau)
                                   for s, l, m, m2, tau in notes],
                  duty=duty_harmony, gain=0.45)
    out = lead + harm
    voices = [_duty_name(duty_lead), _duty_name(duty_harmony)]
    if bass:
        out = out + _notes(total, "triangle",
                           [(s, l, hz(m), hz(m2), tau) for s, l, m, m2, tau in bass],
                           gain=0.7)
        voices.append("triangle")
    return out, voices


# -------------------------------------------------------------------- effects
#
# Each builder returns (audio, voices, purpose). Names and purposes are the
# strings the game code will look up, so they stay stable.


def build_menu_move() -> tuple[np.ndarray, list[str], str]:
    dur = 0.06
    audio = _notes(dur, "pulse", [(0.0, dur, hz(84), hz(84), 0.018)], duty=DUTY_12)
    return audio, ["pulse_12.5"], "Cursor moves one row in a menu. A tick, not a tune."


def build_menu_select() -> tuple[np.ndarray, list[str], str]:
    dur = 0.16
    audio = _notes(dur, "pulse", [(0.0, 0.07, hz(76), hz(76), 0.045),
                                  (0.07, 0.09, hz(88), hz(88), 0.05)], duty=DUTY_25, gain=0.9)
    return audio, ["pulse_25"], "Confirm in a menu: two steps up, second one longer."


def build_menu_cancel() -> tuple[np.ndarray, list[str], str]:
    dur = 0.18
    audio = _notes(dur, "pulse", [(0.0, dur, hz(79), hz(55), 0.11)], duty=DUTY_50)
    return audio, ["pulse_50"], "Cancel or back out of a menu: a falling square blip."


def _text_blip(midi: int) -> np.ndarray:
    dur = 0.06
    return _notes(dur, "pulse", [(0.0, dur, hz(midi), hz(midi), 0.02)], duty=DUTY_12)


def build_text_blip_a() -> tuple[np.ndarray, list[str], str]:
    return _text_blip(72), ["pulse_12.5"], "Typewriter blip for speaker A (Konrad), C5."


def build_text_blip_b() -> tuple[np.ndarray, list[str], str]:
    return _text_blip(76), ["pulse_12.5"], "Typewriter blip for speaker B (Zander), E5."


def build_text_blip_c() -> tuple[np.ndarray, list[str], str]:
    return _text_blip(79), ["pulse_12.5"], "Typewriter blip for speaker C (Percy), G5."


# PP-BLIPS (card t_c9232c57). Undertale style voice blips: one pitch and one timbre per speaker,
# played every few letters while a talk box prints. The five are built so a listener can tell Zeus
# from Kronos from Percy with the screen turned off, and so no two of them share a voice family.
#
# "8-bit" in the card is read as the 2A03 voice set, not the PCM depth: every file in this folder is
# 16 bit PCM mono at 44100, because tools/sync_art.py writes buffer_s16 from the WAV header and the
# whole effect set is that format. knowledge/SFX-BLIPS.md records the reading and what literal 8 bit
# PCM would take (sfx.json already names buffer_u8 for an 8 bit WAV, so it is one flag, not a rewrite).
def build_text_blip_zeus() -> tuple[np.ndarray, list[str], str]:
    dur = 0.070
    audio = _notes(dur, "pulse", [(0.0, dur, hz(69), hz(69), 0.022)], duty=DUTY_25)
    return audio, ["pulse_25"], "Zeus's talk blip: a mid square at A4, 70 ms, one pitch and one duty."


def build_text_blip_kronos() -> tuple[np.ndarray, list[str], str]:
    # The slight delay is inside the sound, not in the bus: a 40 ms repeat at 45 percent reads as a
    # lower voice speaking a beat behind itself, and it needs no per speaker timing the game would
    # have to implement. A delay parameter in the data would be a game script change this card may not make.
    dur = 0.200
    lead = _notes(dur, "triangle", [(0.0, 0.110, hz(45), hz(45), 0.048)])
    echo = _notes(dur, "triangle", [(0.040, 0.090, hz(45), hz(45), 0.038)], gain=0.45)
    return lead + echo, ["triangle"], "Kronos's talk blip: a low triangle at A2 with a 40 ms repeat at 45 percent."


def build_text_blip_percy() -> tuple[np.ndarray, list[str], str]:
    dur = 0.085
    hiss = noise(dur, 420.0, 1500.0, short=True) * _envelope(dur, 0.018, attack_ms=1.0)
    throat = _notes(dur, "pulse", [(0.0, 0.060, hz(52), hz(38), 0.025)], duty=DUTY_50, gain=0.7)
    mix = 0.85 * hiss + throat
    # finish() high passes at 20 Hz, and its 8 ms time constant cannot settle across an 85 ms burst:
    # the mean of the mixed burst survived that pass at 0.0066, past the 0.006 line tests\test_sfx.py
    # draws on the committed file. The cause was measured, not guessed: the short mode LFSR this voice
    # samples is biased (its 32767 sample mean is -0.656 at the bit level), so the decaying burst is a
    # slow positive bump sitting under the 20 Hz corner. A steeper pass here, before the shared master
    # chain, moves it to 0.0040 and changes no other effect. It costs the sub 60 Hz thump, which a
    # laptop speaker does not reproduce and which no part of the timbre depends on.
    mix = dc_block(mix, cutoff_hz=60.0)
    return mix, ["noise_short", "pulse_50"], \
        "Lt. Percy's talk blip: a harsh short mode noise burst with a falling square under it."


def build_text_blip_oldman() -> tuple[np.ndarray, list[str], str]:
    # Soft here is the 6 ms attack and the gentle decay; the row in data/audio.json also plays it at
    # 0.55, because every file is normalised to the same peak and loudness has to live somewhere.
    dur = 0.075
    audio = _notes(dur, "pulse", [(0.0, dur, hz(88), hz(88), 0.035)], duty=DUTY_50, attack_ms=6.0)
    return audio, ["pulse_50"], "The old man's talk blip: a soft high square at E6 with a 6 ms attack."


def build_text_blip_narrator() -> tuple[np.ndarray, list[str], str]:
    dur = 0.055
    audio = _notes(dur, "pulse", [(0.0, dur, hz(64), hz(64), 0.012)], duty=DUTY_12, attack_ms=1.0)
    return audio, ["pulse_12.5"], "The narrator's talk blip: a neutral tick at E4, dry and unaccented."


def build_footstep() -> tuple[np.ndarray, list[str], str]:
    dur = 0.09
    grit = noise(dur, 900.0, 380.0, short=True) * _envelope(dur, 0.028)
    thud = triangle(_freqs(dur, hz(38), hz(36))) * _envelope(dur, 0.03)
    audio = 0.8 * grit + 0.7 * thud
    return audio, ["noise_short", "triangle"], "One step on stone decking; alternates with the other foot."


# PP-BLIPS (card t_c9232c57): the two alternating footsteps the card asks for instead of one sound
# repeated. They differ in length, in noise clock and in thud pitch, so a walk reads as two feet
# rather than one foot stuttering. Quiet is the data row (volume 0.35), not the file: every effect is
# normalised to the same peak, so a quieter file would only be a quieter peak, not a quieter footstep.
def build_footstep_a() -> tuple[np.ndarray, list[str], str]:
    dur = 0.085
    grit = noise(dur, 760.0, 340.0, short=True) * _envelope(dur, 0.024)
    thud = triangle(_freqs(dur, hz(37), hz(35))) * _envelope(dur, 0.028)
    return 0.75 * grit + 0.6 * thud, ["noise_short", "triangle"], \
        "The first of two alternating steps: a lower noise clock and a 37 to 35 thud."


def build_footstep_b() -> tuple[np.ndarray, list[str], str]:
    dur = 0.095
    grit = noise(dur, 1040.0, 470.0, short=True) * _envelope(dur, 0.026)
    thud = triangle(_freqs(dur, hz(35), hz(33))) * _envelope(dur, 0.030)
    return 0.72 * grit + 0.62 * thud, ["noise_short", "triangle"], \
        "The second alternating step: a brighter noise clock and a 35 to 33 thud."


def build_knife_slash() -> tuple[np.ndarray, list[str], str]:
    dur = 0.220
    swish = noise(dur, 3600.0, 620.0, short=False) * _envelope(dur, 0.055, attack_ms=1.0)
    edge = noise(dur, 1400.0, 480.0, short=True) * _envelope(dur, 0.030, attack_ms=1.0)
    body = _notes(dur, "pulse", [(0.0, 0.070, hz(58), hz(43), 0.030)], duty=DUTY_50, gain=0.45)
    return 0.9 * swish + 0.35 * edge + body, ["noise_long", "noise_short", "pulse_50"], \
        "A knife slash: a long noise sweep down, a metallic short mode edge, and a falling square body."


def build_door_hatch() -> tuple[np.ndarray, list[str], str]:
    dur = 0.30
    scrape = noise(dur, 1400.0, 260.0, short=False, curve="lin") * _envelope(dur, 0.10)
    clunk = _notes(dur, "pulse", [(0.0, 0.10, hz(45), hz(36), 0.05)], duty=DUTY_25, gain=0.8)
    audio = 0.9 * scrape + clunk
    return audio, ["noise_long", "pulse_25"], "A bulkhead hatch swings open and clunks."


def build_item_get() -> tuple[np.ndarray, list[str], str]:
    dur = 0.32
    arp = [(0.00, 0.08, hz(72), hz(72), 0.05),
           (0.08, 0.08, hz(76), hz(76), 0.05),
           (0.16, 0.08, hz(79), hz(79), 0.05),
           (0.24, 0.08, hz(84), hz(84), 0.06)]
    audio = _notes(dur, "pulse", arp, duty=DUTY_25) + \
        _notes(dur, "triangle", [(0.0, dur, hz(48), hz(48), 0.30)], gain=0.5)
    return audio, ["pulse_25", "triangle"], "Pickup collected: a four note rising arpeggio."


def build_heal() -> tuple[np.ndarray, list[str], str]:
    dur = 0.52
    steps = [72, 76, 79, 84]
    arp = [(i * 0.11, 0.12, hz(m), hz(m), 0.09) for i, m in enumerate(steps)]
    shimmer = [(i * 0.11 + 0.03, 0.10, hz(m + 12), hz(m + 12), 0.06) for i, m in enumerate(steps)]
    audio = _notes(dur, "pulse", arp, duty=DUTY_25) + \
        _notes(dur, "pulse", shimmer, duty=DUTY_12, gain=0.4) + \
        _notes(dur, "triangle", [(0.0, dur, hz(48), hz(48), 0.5)], gain=0.4)
    return audio, ["pulse_25", "pulse_12.5", "triangle"], "Restorative magic: a rising shimmer with a held root."


def build_hit_light() -> tuple[np.ndarray, list[str], str]:
    dur = 0.12
    crack = noise(dur, 260.0, 1100.0, short=True) * _envelope(dur, 0.035)
    body = _notes(dur, "pulse", [(0.0, 0.07, hz(52), hz(40), 0.035)], duty=DUTY_50, gain=0.7)
    return 0.85 * crack + body, ["noise_short", "pulse_50"], "A light physical hit that does not kill."


def build_hit_heavy() -> tuple[np.ndarray, list[str], str]:
    dur = 0.34
    boom = noise(dur, 800.0, 140.0, short=False) * _envelope(dur, 0.14)
    sub = triangle(_freqs(dur, hz(33), hz(31))) * _envelope(dur, 0.12)
    snap = _notes(dur, "pulse", [(0.0, 0.10, hz(55), hz(36), 0.04)], duty=DUTY_25, gain=0.6)
    return 0.9 * boom + 0.6 * sub + snap, ["noise_long", "triangle", "pulse_25"], \
        "A heavy blow: long noise body, sub thump, short snap on top."


def build_miss() -> tuple[np.ndarray, list[str], str]:
    dur = 0.20
    air = noise(dur, 1500.0, 520.0, short=False, curve="lin") * _envelope(dur, 0.07)
    return 0.7 * air, ["noise_long"], "An attack that misses: air only, no impact, quieter than a hit."


def build_crit() -> tuple[np.ndarray, list[str], str]:
    dur = 0.42
    blast = noise(dur, 1400.0, 170.0, short=False) * _envelope(dur, 0.16)
    sub = triangle(_freqs(dur, hz(36), hz(30))) * _envelope(dur, 0.14)
    ring = _notes(dur, "pulse", [(0.0, 0.16, hz(76), hz(55), 0.06),
                                 (0.16, 0.26, hz(55), hz(43), 0.10)], duty=DUTY_50, gain=0.55)
    return 0.9 * blast + 0.55 * sub + ring, ["noise_long", "triangle", "pulse_50"], \
        "A critical hit: the heavy hit plus a two stage falling ring."


def build_gun_shot() -> tuple[np.ndarray, list[str], str]:
    """Gun card 2026-11-30: one flintlock shot, a hard short crack over a low thump."""
    dur = 0.26
    crack = noise(dur, 3800.0, 400.0, short=True) * _envelope(dur, 0.06)
    thump = triangle(_freqs(dur, hz(70), hz(34))) * _envelope(dur, 0.12)
    snap = _notes(dur, "pulse", [(0.0, 0.05, hz(96), hz(60), 0.03)], duty=DUTY_12, gain=0.5)
    return 0.8 * crack + 0.55 * thump + snap, ["noise_short", "triangle", "pulse_12.5"],         "A gun shot: a bright short noise crack, a falling triangle thump and a tiny pulse snap."


def build_crit_star() -> tuple[np.ndarray, list[str], str]:
    """Gun card 2026-11-30: the crit cue for any weapon, the heavy blast under a rising bright three note sparkle."""
    dur = 0.55
    blast = noise(dur, 1800.0, 220.0, short=False) * _envelope(dur, 0.14)
    sub = triangle(_freqs(dur, hz(40), hz(30))) * _envelope(dur, 0.16)
    sparkle = _notes(dur, "pulse", [(0.06, 0.10, hz(84), hz(84), 0.07),
                                    (0.16, 0.10, hz(91), hz(91), 0.07),
                                    (0.26, 0.26, hz(96), hz(96), 0.20)], duty=DUTY_25, gain=0.6)
    return 0.7 * blast + 0.5 * sub + sparkle, ["noise_long", "triangle", "pulse_25"],         "A critical hit for any weapon: a blast, a sub thump and a rising three note sparkle, longer and brighter than crit."


def build_zap() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Static Jab, a small bright electric zap."""
    dur = 0.16
    fizz = noise(dur, 900.0, 200.0, short=True) * _envelope(dur, 0.05)
    tone = _notes(dur, "pulse", [(0.0, 0.05, hz(96), hz(84), 0.03), (0.05, 0.09, hz(88), hz(100), 0.05)], duty=DUTY_12, gain=0.6)
    return 0.55 * fizz + tone, ["noise_short", "pulse_12.5"], "A small electric zap: a quick high pulse chirp over a short fizz."


def build_thunder_crack() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Sky Splitter, a hard crack and a rolling boom."""
    dur = 0.60
    crack = noise(dur, 4200.0, 300.0, short=False) * _envelope(dur, 0.12)
    roll = triangle(_freqs(dur, hz(38), hz(28))) * _envelope(dur, 0.30)
    snap = _notes(dur, "pulse", [(0.0, 0.06, hz(100), hz(60), 0.03)], duty=DUTY_12, gain=0.6)
    return 0.85 * crack + 0.6 * roll + snap, ["noise_long", "triangle", "pulse_12.5"], "A thunder crack: bright noise snap, falling pulse, long sub roll."


def build_kirin_gather() -> tuple[np.ndarray, list[str], str]:
    """KIRIN 2026-11-30: the sky gathers, a rising hum with distant rolls (Ember call 2, polish_ember_log_kirin.md)."""
    dur = 1.40
    hum = _notes(dur, "pulse", [(0.0, 1.40, hz(45), hz(81), 1.2)], duty=DUTY_25, gain=0.55, curve="exp")
    drone = triangle(_freqs(dur, hz(33), hz(45))) * _envelope(dur, 1.6)
    roll = noise(dur, 2400.0, 900.0, short=False, curve="lin") * _envelope(dur, 0.9, attack_ms=300.0)
    arp = _notes(dur, "pulse", [(0.35, 0.12, hz(69), hz(69), 0.08), (0.70, 0.12, hz(73), hz(73), 0.08), (1.05, 0.12, hz(76), hz(76), 0.08), (1.25, 0.12, hz(81), hz(81), 0.08)], duty=DUTY_50, gain=0.4)
    return 0.6 * hum + 0.7 * drone + 0.35 * roll + arp, ["pulse_25", "triangle", "noise_long", "pulse_50"], "A rising pulse hum over a swelling triangle drone, distant noise rolls and four climbing blips."


def build_kirin_strike() -> tuple[np.ndarray, list[str], str]:
    """KIRIN 2026-11-30: the dragon bolt lands, a double crack then a long rumble tail."""
    dur = 1.40
    crack = noise(dur, 5200.0, 260.0, short=False) * _envelope(dur, 0.10)
    crack2 = np.zeros(crack.size)
    _mix_at(crack2, 0.10, (noise(0.30, 4200.0, 300.0, short=False) * _envelope(0.30, 0.08))[: crack.size], 1.0)
    bite = _notes(dur, "pulse", [(0.0, 0.25, hz(100), hz(35), 0.08)], duty=DUTY_50, gain=0.6)
    tail = triangle(_freqs(dur, hz(25), hz(20))) * _envelope(dur, 0.55)
    roll = noise(dur, 1400.0, 500.0, short=False) * _envelope(dur, 0.45, attack_ms=120.0)
    echo = _notes(dur, "pulse", [(0.25, 0.20, hz(57), hz(55), 0.12), (0.55, 0.20, hz(45), hz(43), 0.12)], duty=DUTY_12, gain=0.5)
    return 0.8 * crack + 0.6 * crack2 + bite + 0.8 * tail + 0.35 * roll + echo, ["noise_long", "pulse_50", "triangle", "pulse_12.5"], "A huge double crack with a falling pulse bite, a deep triangle rumble tail and two rolling echoes."


def build_splash() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Tide Step, a short water splash."""
    dur = 0.32
    wash = noise(dur, 1800.0, 700.0, short=False, curve="lin") * _envelope(dur, 0.14)
    drops = _notes(dur, "pulse", [(0.04, 0.05, hz(84), hz(72), 0.03), (0.12, 0.05, hz(79), hz(67), 0.03)], duty=DUTY_25, gain=0.35)
    return 0.75 * wash + drops, ["noise_long", "pulse_25"], "A splash: a noise wash that decays, with two little drop blips."


def build_entropy() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Entropy, a slow falling warble like time running down."""
    dur = 0.70
    notes = [(i * 0.07, 0.09, hz(79 - i), hz(77 - i), 0.06) for i in range(9)]
    warble = _notes(dur, "pulse", notes, duty=DUTY_50, gain=0.55)
    low = triangle(_freqs(dur, hz(48), hz(36))) * _envelope(dur, 0.4)
    return warble + 0.5 * low, ["pulse_50", "triangle"], "A falling stepped warble over a sinking triangle: time running down."


def build_rumble() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Gem Quake, a low rumble with stone chips."""
    dur = 0.70
    rum = noise(dur, 500.0, 160.0, short=False) * _envelope(dur, 0.35)
    sub = triangle(_freqs(dur, hz(30), hz(27))) * _envelope(dur, 0.35)
    chips = _notes(dur, "pulse", [(0.10, 0.03, hz(70), hz(55), 0.02), (0.30, 0.03, hz(66), hz(52), 0.02), (0.50, 0.03, hz(72), hz(56), 0.02)], duty=DUTY_50, gain=0.4)
    return 0.8 * rum + 0.7 * sub + chips, ["noise_long", "triangle", "pulse_50"], "An earth rumble: low noise, a deep triangle and three stone chips."


def build_trident_thrust() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Percy's trident, a fast thrust with a ringing tip."""
    dur = 0.24
    air = noise(dur, 3000.0, 900.0, short=False, curve="lin") * _envelope(dur, 0.08)
    ring = _notes(dur, "pulse", [(0.07, 0.15, hz(91), hz(88), 0.10)], duty=DUTY_12, gain=0.45)
    return 0.6 * air + ring, ["noise_long", "pulse_12.5"], "A trident thrust: a quick air rush and a ringing metal tip."


def build_tidal_whoosh() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Percy's tidal wall, a long rising then falling whoosh."""
    dur = 0.70
    sweep = noise(dur, 2600.0, 500.0, short=False, curve="lin") * _envelope(dur, 0.30)
    body = triangle(_freqs(dur, hz(36), hz(44))) * _envelope(dur, 0.30)
    return 0.7 * sweep + 0.5 * body, ["noise_long", "triangle"], "A tidal wall: a long noise sweep over a swelling low triangle."


def build_whirlpool_swirl() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Percy's whirlpool, a turning pulse sweep."""
    dur = 0.70
    notes = [(i * 0.06, 0.08, hz(60 + (i % 4) * 3), hz(58 + (i % 4) * 3), 0.05) for i in range(11)]
    turn = _notes(dur, "pulse", notes, duty=DUTY_25, gain=0.5)
    water = noise(dur, 1500.0, 600.0, short=False, curve="lin") * _envelope(dur, 0.35)
    return turn + 0.4 * water, ["pulse_25", "noise_long"], "A whirlpool: a wobbling pulse run over a soft water noise."


def build_finale_crash() -> tuple[np.ndarray, list[str], str]:
    """FX2 2026-11-30: Percy's finale, the biggest crash in the set."""
    dur = 0.90
    blast = noise(dur, 2600.0, 120.0, short=False) * _envelope(dur, 0.35)
    sub = triangle(_freqs(dur, hz(34), hz(24))) * _envelope(dur, 0.40)
    ring = _notes(dur, "pulse", [(0.0, 0.12, hz(80), hz(50), 0.05), (0.12, 0.30, hz(50), hz(36), 0.18)], duty=DUTY_50, gain=0.55)
    return 0.9 * blast + 0.65 * sub + ring, ["noise_long", "triangle", "pulse_50"], "A finale crash: a long blast, a deep sub and a falling two stage ring."


def build_level_up() -> tuple[np.ndarray, list[str], str]:
    dur = 1.20
    melody = [(0.00, 0.14, 67, 67, 0.13),
              (0.14, 0.14, 72, 72, 0.13),
              (0.28, 0.14, 76, 76, 0.13),
              (0.42, 0.28, 79, 79, 0.22),
              (0.70, 0.50, 84, 84, 0.40)]
    bass = [(0.00, 0.42, 48, 48, 0.42), (0.42, 0.28, 55, 55, 0.28),
            (0.70, 0.50, 48, 48, 0.50)]
    audio, voices = _fanfare(dur, melody, DUTY_25, DUTY_12, harmony=4.0, bass=bass)
    return audio, voices, "Level up: a short fanfare, five notes, third above and a bass root."


def build_encounter_swoosh() -> tuple[np.ndarray, list[str], str]:
    dur = 0.70
    sweep = noise(dur, 3200.0, 260.0, short=False) * _envelope(dur, 0.28, attack_ms=60.0)
    rise = _notes(dur, "pulse", [(0.05, 0.35, hz(45), hz(81), 0.30)],
                  duty=DUTY_12, gain=0.45, attack_ms=40.0)
    return 0.85 * sweep + rise, ["noise_long", "pulse_12.5"], \
        "Encounter transition: a noise sweep down with a rising pulse under it."


def build_thunder_soft() -> tuple[np.ndarray, list[str], str]:
    dur = 1.45
    roll = _freqs(dur, 1.0, 1.0)
    swell = np.exp(-_times(dur) / 0.55) * (0.75 + 0.25 * np.sin(2.0 * np.pi * 6.0 * _times(dur)))
    clap = noise(dur, 2200.0, 120.0, short=False) * swell * roll
    rumble = triangle(_freqs(dur, hz(29), hz(28))) * _envelope(dur, 0.7, attack_ms=120.0)
    return 0.9 * clap + 0.45 * rumble, ["noise_long", "triangle"], \
        "Distant thunder for a scene or the storm cloud: long decay, low rumble under it."


def build_wave_wash() -> tuple[np.ndarray, list[str], str]:
    dur = 1.10
    t = _times(dur)
    swell = np.exp(-((t - 0.35) ** 2) / (2.0 * 0.24 ** 2))
    wash = noise(dur, 1100.0, 240.0, short=False) * swell
    foam = noise(dur, 300.0, 900.0, short=True) * swell * 0.25
    return 0.95 * wash + foam, ["noise_long", "noise_short"], \
        "A wave breaking and draining: noise only, a swell then a fall."


def build_alarm() -> tuple[np.ndarray, list[str], str]:
    dur = 0.64
    seq = [(0.00, 0.14, 88, 88, 0.14), (0.16, 0.14, 84, 84, 0.14),
           (0.32, 0.14, 88, 88, 0.14), (0.48, 0.16, 84, 84, 0.16)]
    audio = _notes(dur, "pulse", [(s, l, hz(m), hz(m), tau) for s, l, m, m, tau in seq],
                   duty=DUTY_50, attack_ms=4.0)
    return audio, ["pulse_50"], "Ship alarm or a timed hazard: two tones alternating, square and hard."


def build_save_jingle() -> tuple[np.ndarray, list[str], str]:
    dur = 1.40
    melody = [(0.00, 0.16, 72, 72, 0.15),
              (0.16, 0.16, 76, 76, 0.15),
              (0.32, 0.16, 79, 79, 0.15),
              (0.48, 0.22, 84, 84, 0.20),
              (0.72, 0.66, 79, 79, 0.60)]
    bass = [(0.00, 0.48, 48, 48, 0.48), (0.48, 0.24, 55, 55, 0.24),
            (0.72, 0.66, 48, 48, 0.66)]
    audio, voices = _fanfare(dur, melody, DUTY_12, DUTY_25, harmony=3.0, bass=bass)
    return audio, voices, "Save confirmed: the level up fanfare's cousin, a third above instead of a fourth."


def build_game_over() -> tuple[np.ndarray, list[str], str]:
    dur = 1.40
    melody = [(0.00, 0.24, 69, 69, 0.24), (0.26, 0.24, 65, 65, 0.24),
              (0.52, 0.32, 62, 62, 0.32), (0.86, 0.52, 57, 57, 0.52)]
    bass = [(0.00, 1.40, 45, 45, 1.40)]
    audio = _notes(dur, "pulse", [(s, l, hz(m), hz(m), tau) for s, l, m, m, tau in melody],
                   duty=DUTY_25) + \
        _notes(dur, "pulse", [(s, l, hz(m - 5), hz(m - 5), tau) for s, l, m, m, tau in melody],
               duty=DUTY_12, gain=0.4) + \
        _notes(dur, "triangle", [(s, l, hz(m), hz(m), tau) for s, l, m, m, tau in bass], gain=0.6)
    return audio, ["pulse_25", "pulse_12.5", "triangle"], \
        "Death or a lost run: four notes down the minor scale, slow, with a held low root."


# The drive's bed, shot 2 to shot 12 of knowledge/DRIVE-SHOT-LIST.md: "engine from here to
# the end". It is the one effect that is a loop, so it is built as one.
#
# The film's engine is a four cylinder at idle: a firing at 60 Hz (900 rpm times four
# cylinders over two crank turns, near enough for a sound effect), a 30 Hz crank half order
# under it for the body, a 120 Hz second order for the block, and a short noise tick on each
# firing for the combustion. Everything is periodic in the buffer, so the loop has no seam to
# hide: the file is one 4410 sample pattern (three 0.1 s wobbles, six firings) repeated eight
# times, which is why tools/sfx.py can prove the repeat instead of fading it.
ENGINE_FIRING_HZ = 60.0
ENGINE_SUB_HZ = 30.0
ENGINE_SECOND_HZ = 120.0
ENGINE_WOBBLE_HZ = 10.0


def build_car_engine_loop() -> tuple[np.ndarray, list[str], str]:
    dur = 0.80
    n = _count(dur)
    firing = int(round(SR / ENGINE_FIRING_HZ))          # 735 samples, one firing
    block = firing * 2                                   # 1470: one whole 30 Hz cycle
    wobble_samples = int(round(SR / ENGINE_WOBBLE_HZ))   # 4410: three blocks, 8 in the file
    if n % block or n % wobble_samples:
        raise AssertionError("the engine loop length must divide into whole blocks")

    local = (np.arange(block) % firing) / float(SR)
    # Each firing opens with a 2.5 ms attack and is nearly gone 16.7 ms later, so the tick
    # lands on the next firing instead of smearing across it.
    chug = np.clip(local / 0.0025, 0.0, 1.0) * np.exp(-local / 0.0045)

    body = pulse(_freqs(block / float(SR), ENGINE_FIRING_HZ, ENGINE_FIRING_HZ), DUTY_25)
    second = pulse(_freqs(block / float(SR), ENGINE_SECOND_HZ, ENGINE_SECOND_HZ), DUTY_12)
    sub = triangle(_freqs(block / float(SR), ENGINE_SUB_HZ, ENGINE_SUB_HZ))
    grit = noise(block / float(SR), 2000.0, 1200.0, short=False) * chug

    # Measured share of the finished file's magnitude: 40 percent under 80 Hz, 13 percent
    # 80 to 200, 17 percent 200 Hz to 1 kHz, 19 percent 1 to 8 kHz. The triangle carries the
    # body because a 25 percent pulse at 60 Hz is mostly harmonics; the pulse is kept quiet
    # under it for the firing fundamental, and the noise is a slow LFSR clock so it reads as
    # combustion rather than hiss.
    one_block = (0.30 * body * (0.55 + 0.45 * chug)
                 + 0.20 * second * (0.35 + 0.65 * chug)
                 + 0.85 * sub
                 + 0.28 * grit)
    # A 10 Hz load wobble gives the idle some hunt without leaving the loop's period.
    wobble_one = 1.0 + 0.10 * np.sin(2.0 * np.pi * np.arange(wobble_samples) / float(wobble_samples))
    audio = np.tile(one_block, n // block) * np.tile(wobble_one, n // wobble_samples)
    return audio, ["pulse_25", "pulse_12.5", "triangle", "noise_long"], \
        "The drive's engine: a four cylinder at idle, 60 Hz firing, held under the whole film as a loop."


# The quay's hurricane (card t_321826d8, JUDGE-PANEL 2026-11-16 fix 4). The panel asks the musician lane for
# "a hurricane wind loop for quay"; the engine draws the storm over the Town Quay already (game\scripts\pp_storm)
# and the only thing missing from the room was the sound of it.
#
# The 2A03 noise channel is the wind, and the loop is proved rather than faded the same way the engine's is:
# the APU's 15 bit LFSR repeats exactly every 32767 clocks, so a file that walks exactly one whole cycle of it
# is the same sound when it starts again. The cycle is spread over the file by reading clock floor(i * 32767 / n),
# so the last sample sits on the state just before the first one and the wrap is one more LFSR step, which is
# the same step every other pair of samples makes. At period 202 CPU cycles (the table's mid dark setting) one
# cycle is 3.698 s, which is a gust long enough to read as weather and short enough to ship.
WIND_PERIOD = 202.0
WIND_CLOCKS = 32767
WIND_SAMPLES = int(round(WIND_CLOCKS * SR * WIND_PERIOD / CPU_HZ))
WIND_ROAR_HZ = 900.0
WIND_ROAR_GAIN = 0.85
WIND_SPRAY_GAIN = 0.20


def _loop_lowpass(signal: np.ndarray, cutoff_hz: float) -> np.ndarray:
    """A one pole low pass run over two copies of a periodic signal, keeping the second.

    A plain filter would start from silence at sample 0 and settle over the first milliseconds, which
    would make the loop's first samples quieter than its last and so break the period. Running it over
    the file twice and keeping the second pass leaves it in exactly the state a repeat would have given
    it, which is the same trick finish(loop=True) plays on the DC blocker.
    """
    a = math.exp(-2.0 * math.pi * cutoff_hz / SR)
    doubled = np.concatenate((signal, signal))
    out = np.empty_like(doubled)
    state = 0.0
    for index in range(doubled.size):
        state = (1.0 - a) * doubled[index] + a * state
        out[index] = state
    return out[signal.size:]


def build_wind_quay() -> tuple[np.ndarray, list[str], str]:
    n = WIND_SAMPLES
    clocks = (np.arange(n, dtype=np.int64) * WIND_CLOCKS) // n
    bits = render_chip.lfsr_cycle(False)
    hiss = bits[clocks % WIND_CLOCKS].astype(np.float64) * 2.0 - 1.0
    # Two layers out of one stream, both linear so both stay exactly periodic: the roar is the noise low
    # passed to 900 Hz (the body of the wind) and the spray is its first difference (the grit in it). The
    # differencing is circular, so the seam carries the same pair of samples the file's own start does.
    roar = _loop_lowpass(hiss, WIND_ROAR_HZ)
    spray = np.diff(np.concatenate((hiss[-1:], hiss)))
    # The gust: three sines whose periods divide the file exactly (1, 3 and 7 cycles a lap), so the swell
    # is part of the loop instead of a shape that ends where it started. Normalised to a peak of 1 and a
    # trough near 0.5, which is a wind that leans on the wall and eases off, not a siren.
    t = np.arange(n, dtype=np.float64) / float(n)
    gust = (1.0 + 0.34 * np.sin(2.0 * np.pi * t + 0.7)
            + 0.16 * np.sin(2.0 * np.pi * 3.0 * t + 2.1)
            + 0.10 * np.sin(2.0 * np.pi * 7.0 * t + 0.3))
    gust = gust / gust.max()
    audio = gust * (WIND_ROAR_GAIN * roar + WIND_SPRAY_GAIN * spray)
    return audio, ["noise_long"], \
        "The Town Quay's hurricane: one whole APU noise cycle at period 202, low passed, gusted in the file's own period."


# -------------------------------------------------------------------------------------------------------------
# Card PP-CUTSCENE-REAL (t_83c3840b): the three beds the intro asks for. The car park is engine, a door and the
# park itself; the quay is wind (shipped above) and water; the merge is the one event the card says may not be
# silent. Each of the three is built the way the two existing loops are built: every voice is either periodic in
# the file length or exactly zero at both ends, so the loop's seam is the same step as any inside it and no fade
# hides a join that would duck once per lap.
PARK_SAMPLES = int(round(3.2 * SR))
WATER_SAMPLES = int(round(3.0 * SR))


def _window(n: int, attack: float, release: float) -> np.ndarray:
    """A raised cosine window that is exactly zero at both ends, for a voice inside a loop."""
    out = np.ones(n, dtype=np.float64)
    a = min(n, max(1, int(round(attack * SR))))
    r = min(n - a, max(1, int(round(release * SR))))
    if a > 0:
        out[:a] *= 0.5 * (1.0 - np.cos(np.pi * np.arange(a) / float(a)))
    if r > 0:
        out[-r:] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(r) / float(r)))
    return out


def _call(n: int, at_s: float, length_s: float, f0: float, f1: float, duty: float, gain: float) -> np.ndarray:
    """One pulse sweep placed inside a longer buffer, windowed to silence at both of its own ends."""
    out = np.zeros(n, dtype=np.float64)
    count = _count(length_s)
    start = int(round(at_s * SR))
    if start + count > n:
        count = n - start
    sweep = pulse(_freqs(count / float(SR), f0, f1), duty)
    out[start:start + count] += gain * sweep * _window(count, 0.01, 0.05)
    return out


def _slap(n: int, at_s: float, length_s: float, period: float, gain: float) -> np.ndarray:
    """A noise burst placed inside a longer buffer, windowed to silence: water against stone."""
    out = np.zeros(n, dtype=np.float64)
    count = _count(length_s)
    start = int(round(at_s * SR))
    if start + count > n:
        count = n - start
    burst = noise(count / float(SR), period, period, short=False)
    out[start:start + count] += gain * burst * _window(count, 0.004, length_s * 0.85)
    return out


def build_park_ambient() -> tuple[np.ndarray, list[str], str]:
    """The Montefiore car park while the car is still there: a soft breeze, the engine gone, two gulls."""
    n = PARK_SAMPLES
    clocks = (np.arange(n, dtype=np.int64) * WIND_CLOCKS) // n
    bits = render_chip.lfsr_cycle(False)
    hiss = bits[clocks % WIND_CLOCKS].astype(np.float64) * 2.0 - 1.0
    breeze = _loop_lowpass(hiss, 420.0)
    # A 50 Hz triangle under it is the town, not a note: it is quiet enough to read as the ground tone of a
    # place with a road behind it, and its period divides the file so it wraps cleanly.
    t = np.arange(n, dtype=np.float64) / SR
    hum = triangle(np.full(n, 50.0)) * 0.10
    gulls = (_call(n, 0.45, 0.16, 1500.0, 1050.0, DUTY_25, 0.16)
             + _call(n, 0.66, 0.13, 1320.0, 980.0, DUTY_25, 0.12)
             + _call(n, 2.05, 0.15, 1420.0, 1000.0, DUTY_25, 0.13))
    audio = 0.55 * breeze + hum + gulls
    return audio, ["noise_long", "triangle", "pulse_25"], \
        "The halls car park: low passed breeze over a 50 Hz triangle ground tone, three gull calls placed inside the loop."


def build_water_quay() -> tuple[np.ndarray, list[str], str]:
    """The Itchen against the Town Quay: a low wash with three slaps a lap, all periodic in the file."""
    n = WATER_SAMPLES
    clocks = (np.arange(n, dtype=np.int64) * WIND_CLOCKS) // n
    bits = render_chip.lfsr_cycle(False)
    hiss = bits[clocks % WIND_CLOCKS].astype(np.float64) * 2.0 - 1.0
    wash = _loop_lowpass(hiss, 260.0)
    # The tide breath: two sines whose periods divide the file (1 and 5 cycles a lap), so the swell wraps.
    t = np.arange(n, dtype=np.float64) / float(n)
    breath = 1.0 + 0.22 * np.sin(2.0 * np.pi * t + 0.4) + 0.10 * np.sin(2.0 * np.pi * 5.0 * t + 1.9)
    slaps = (_slap(n, 0.12, 0.30, 900.0, 0.20)
             + _slap(n, 1.05, 0.26, 1150.0, 0.16)
             + _slap(n, 1.95, 0.32, 760.0, 0.18))
    audio = 0.60 * wash * breath + slaps
    return audio, ["noise_long"], \
        "The quay's water: a low wash breathed in the file's own period with three water slaps placed inside the loop."


def build_merge_swell() -> tuple[np.ndarray, list[str], str]:
    """B7: Konrad walks into Zander. A rising pulse under a noise shimmer, closed by one hard chip click.

    It is a one shot, not a loop, so it takes the ordinary fade at both ends: the card only says the merge may
    not be silent, and a swell that starts and ends on silence is the honest shape for a single event.
    """
    dur = 0.75
    n = _count(dur)
    t = np.arange(n, dtype=np.float64) / float(n)
    rising = pulse(_freqs(dur, 180.0, 720.0), DUTY_50)
    shimmer = noise(dur, 1400.0, 320.0, short=True) * (0.15 + 0.55 * t)
    # The short LFSR's mean over 0.75 s is not zero (it is a swept period, not a whole cycle), and an envelope on
    # top of it turns that mean into an offset the 20 Hz blocker cannot take out of a file this short. Measured
    # out of the layer itself, so what is left carries no constant.
    shimmer = shimmer - shimmer.mean()
    body = rising * (0.55 + 0.45 * np.sin(np.pi * np.minimum(t / 0.7, 1.0)))
    # The click: 18 ms at the foot of the swell, after the rise has stopped, so the merge lands on a closure.
    # Its own mean is taken out of it: a narrow pulse is a DC step as much as a transient, and this file is a one
    # shot a mixer sums with everything else, so it must not carry an offset (tests/test_sfx.py measures it).
    click = np.zeros(n, dtype=np.float64)
    at = int(round(0.55 * SR))
    count = min(n - at, _count(0.018))
    tick = pulse(_freqs(count / float(SR), 880.0, 660.0), DUTY_12) * _window(count, 0.001, 0.012)
    tick = tick - tick.mean()
    click[at:at + count] = 0.55 * tick
    audio = body + shimmer + click
    # One constant out of the whole thing, last: every layer is either a pulse or a burst, and a one shot this
    # short cannot rely on the blocker alone. The fade at both ends is what keeps this from being an offset the
    # file starts on.
    audio = audio - audio.mean()
    # Headroom for the blocker's overshoot (it adds about a fifth at this rate of change) so the limiter in
    # finish() never engages: a limited one shot is asymmetric, and an asymmetric transient carries a constant
    # the 20 Hz blocker cannot take out. The file's final level is set by finish() either way.
    audio = audio * 0.60
    return audio, ["pulse_50", "noise_short", "pulse_12.5"], \
        "The merge: a 180 to 720 Hz pulse swell under a short noise shimmer, closed by one 18 ms chip click."


# The order is the order in the manifest and on the preview sheet. It follows
# the game: menus, then text, then the world, then battle, then magic, then
# jingles, then death. car_engine_loop is the last entry and the only loop.
EFFECTS: list[tuple[str, "Callable[[], tuple[np.ndarray, list[str], str]]", list[str]]] = [
    ("menu_move", build_menu_move, []),
    ("menu_select", build_menu_select, []),
    ("menu_cancel", build_menu_cancel, []),
    ("text_blip_a", build_text_blip_a, ["text_blip"]),
    ("text_blip_b", build_text_blip_b, ["text_blip"]),
    ("text_blip_c", build_text_blip_c, ["text_blip"]),
    ("text_blip_zeus", build_text_blip_zeus, ["voice_blip"]),
    ("text_blip_kronos", build_text_blip_kronos, ["voice_blip"]),
    ("text_blip_percy", build_text_blip_percy, ["voice_blip"]),
    ("text_blip_oldman", build_text_blip_oldman, ["voice_blip"]),
    ("text_blip_narrator", build_text_blip_narrator, ["voice_blip"]),
    ("footstep", build_footstep, []),
    ("footstep_a", build_footstep_a, ["footsteps"]),
    ("footstep_b", build_footstep_b, ["footsteps"]),
    ("door_hatch", build_door_hatch, []),
    ("item_get", build_item_get, []),
    ("heal", build_heal, []),
    ("knife_slash", build_knife_slash, []),
    ("hit_light", build_hit_light, []),
    ("hit_heavy", build_hit_heavy, []),
    ("miss", build_miss, []),
    ("crit", build_crit, []),
    ("gun_shot", build_gun_shot, []),
    ("crit_star", build_crit_star, []),
    ("zap", build_zap, []),
    ("thunder_crack", build_thunder_crack, []),
    ("kirin_gather", build_kirin_gather, []),
    ("kirin_strike", build_kirin_strike, []),
    ("splash", build_splash, []),
    ("entropy", build_entropy, []),
    ("rumble", build_rumble, []),
    ("trident_thrust", build_trident_thrust, []),
    ("tidal_whoosh", build_tidal_whoosh, []),
    ("whirlpool_swirl", build_whirlpool_swirl, []),
    ("finale_crash", build_finale_crash, []),
    ("level_up", build_level_up, []),
    ("encounter_swoosh", build_encounter_swoosh, []),
    ("thunder_soft", build_thunder_soft, []),
    ("wave_wash", build_wave_wash, []),
    ("alarm", build_alarm, []),
    ("save_jingle", build_save_jingle, []),
    ("game_over", build_game_over, []),
    ("car_engine_loop", build_car_engine_loop, []),
    ("wind_quay", build_wind_quay, []),
    # Card PP-CUTSCENE-REAL (t_83c3840b): the intro's own beds. Two loops and one event.
    ("park_ambient", build_park_ambient, []),
    ("water_quay", build_water_quay, []),
    ("merge_swell", build_merge_swell, []),
]

# The period each loop actually repeats at, in samples. car_engine_loop is one 4410 sample block
# (three 0.1 s wobbles) tiled eight times; wind_quay is one whole APU noise cycle, so its period is
# the whole file. A loop's period is measured here rather than guessed by a reader, and
# tests/test_sfx.py checks each file against the number written here.
LOOP_PERIODS = {"car_engine_loop": 4410, "wind_quay": WIND_SAMPLES,
                "park_ambient": PARK_SAMPLES, "water_quay": WATER_SAMPLES}

# The names a caller may ask for, including the grouped text_blip.
NAME_GROUPS = {
    "text_blip": ["text_blip_a", "text_blip_b", "text_blip_c"],
    # PP-BLIPS (card t_c9232c57): the five per speaker voices a talk box asks for by name, and the
    # two alternating steps, grouped so a caller can ask for the family and get a member.
    "voice_blip": ["text_blip_zeus", "text_blip_kronos", "text_blip_percy",
                   "text_blip_oldman", "text_blip_narrator"],
    "footsteps": ["footstep_a", "footstep_b"],
}
REQUIRED_NAMES = [
    "menu_move", "menu_select", "menu_cancel", "text_blip", "footstep", "door_hatch",
    "item_get", "heal", "hit_light", "hit_heavy", "miss", "crit", "level_up",
    "encounter_swoosh", "thunder_soft", "wave_wash", "alarm", "save_jingle", "game_over",
]


# --------------------------------------------------------------------- master


def dc_block(signal: np.ndarray, cutoff_hz: float = DC_BLOCK_HZ) -> np.ndarray:
    """A one pole high pass at 20 Hz, which is what the APU's output capacitor does.

    Without it an effect that is a short burst of low pitch noise has a real DC
    offset (measured: miss sat at -0.137, footstep at -0.112, because a decaying
    burst spends more time above zero than below). A DC offset eats mixer
    headroom and thumps when a file is started, so it goes.
    """
    if signal.size == 0:
        return signal
    a = math.exp(-2.0 * math.pi * cutoff_hz / SR)
    out = np.empty_like(signal)
    previous_in = 0.0
    previous_out = 0.0
    for index in range(signal.size):
        value = signal[index]
        previous_out = value - previous_in + a * previous_out
        previous_in = value
        out[index] = previous_out
    return out


def finish(audio: np.ndarray, loop: bool = False) -> np.ndarray:
    """Remove DC, soft limit, fade both ends with a raised cosine, then set the peak.

    The order is deliberate. A linear fade would still sit at half level a
    couple of milliseconds from the seam, so a square wave would arrive at the
    file's end with a step; the raised cosine reaches near zero much sooner.

    A looping file takes no fade (see LOOPING): its high pass is run over the
    file's own tail first and that warm up is dropped, so sample 0 starts from
    the state a repeat would have left behind and the seam is the same step as
    any other inside the file.
    """
    mix = np.asarray(audio, dtype=np.float64)
    if mix.size == 0:
        return mix
    if loop:
        warm = min(mix.size, max(1, int(round(LOOP_WARMUP_S * SR))))
        mix = dc_block(np.concatenate((mix[-warm:], mix)))[warm:]
    else:
        mix = dc_block(mix)
    peak = float(np.abs(mix).max())
    if peak > LIMITER_KNEE:
        mix = render_chip.soft_limit(mix, LIMITER_KNEE)
    if not loop:
        fade = min(int(round(FADE_MS * SR / 1000.0)), mix.size // 2)
        if fade > 0:
            ramp = 0.5 * (1.0 - np.cos(np.pi * np.arange(fade) / float(fade)))
            mix[:fade] *= ramp
            mix[-fade:] *= ramp[::-1]
    peak = float(np.abs(mix).max())
    if peak > 0:
        mix = mix / peak * PEAK
    return mix


def measure(audio: np.ndarray) -> dict:
    peak = float(np.abs(audio).max()) if audio.size else 0.0
    rms = float(np.sqrt(np.mean(audio ** 2))) if audio.size else 0.0
    dc = float(np.mean(audio)) if audio.size else 0.0
    window = max(1, int(round(FADE_MS * SR / 1000.0)))
    edge = audio[:window]
    step = float(np.max(np.abs(np.diff(edge)))) if edge.size > 1 else 0.0
    return {
        "length_seconds": round(audio.size / SR, 6),
        "length_samples": int(audio.size),
        "peak_dbfs": round(20.0 * math.log10(peak), 3) if peak > 0 else None,
        "rms_dbfs": round(20.0 * math.log10(rms), 3) if rms > 0 else None,
        "dc_offset": round(dc, 6),
        "first_sample": round(float(audio[0]), 6),
        "last_sample": round(float(audio[-1]), 6),
        "edge_max_step": round(step, 6),
    }


def write_wav(path: str, audio: np.ndarray) -> None:
    ints = np.clip(np.round(audio * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(SR)
        handle.writeframes(ints.tobytes())


def write_ogg(wav_path: str, ogg_path: str, loop_samples: int | None = None) -> str | None:
    """Encode one wav to Vorbis. A loop also carries its loop points in the OGG itself.

    Spec 12 rule 3 says loop points come from the OGG's own loop metadata and never from a
    code side guess, so a looping effect writes LOOPSTART and LOOPLENGTH as Vorbis comments
    over the whole file. A one shot effect gets no tags, because a tag on it would claim a
    loop the sound does not have.
    """
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        return "ffmpeg not found on PATH"
    command = [ffmpeg, "-y", "-loglevel", "error", "-i", wav_path]
    if loop_samples is not None:
        command += ["-metadata", "LOOPSTART=0", "-metadata", "LOOPLENGTH=%d" % int(loop_samples)]
    command += ["-ac", "1", "-ar", str(SR), "-c:a", "libvorbis", "-q:a", "5", ogg_path]
    done = subprocess.run(
        command, stdin=subprocess.DEVNULL, capture_output=True, text=True,
    )
    if done.returncode != 0:
        return (done.stderr or "").strip()[:300] or "ffmpeg failed"
    if not os.path.exists(ogg_path) or os.path.getsize(ogg_path) == 0:
        return "ffmpeg wrote no ogg"
    return None


def build(out_dir: str, make_ogg: bool = True, fade_ms: float | None = None) -> dict:
    """Render every effect into out_dir and return the manifest."""
    global FADE_MS
    if fade_ms is not None:
        FADE_MS = float(fade_ms)
    os.makedirs(out_dir, exist_ok=True)
    effects = []
    for name, builder, groups in EFFECTS:
        audio, voices, purpose = builder()
        looping = name in LOOPING
        audio = finish(audio, loop=looping)
        wav_path = os.path.join(out_dir, "%s.wav" % name)
        write_wav(wav_path, audio)
        entry = {"name": name, "voices": voices, "purpose": purpose,
                 "groups": groups, "loop": looping, "files": {"wav": "%s.wav" % name}}
        entry.update(measure(audio))
        if looping:
            entry["loop_start"] = 0
            entry["loop_length"] = int(audio.size)
            entry["loop_period"] = int(LOOP_PERIODS.get(name, audio.size))
        if make_ogg:
            ogg_path = os.path.join(out_dir, "%s.ogg" % name)
            error = write_ogg(wav_path, ogg_path,
                              loop_samples=int(audio.size) if looping else None)
            if error is None:
                entry["files"]["ogg"] = "%s.ogg" % name
            else:
                entry["files"]["ogg"] = None
                entry["ogg_error"] = error
        effects.append(entry)

    manifest = {
        "generated_by": "tools/sfx.py",
        "source": "synthesised from the 2A03 voice set; no sampled or copied audio",
        "sample_rate": SR,
        "channels": 1,
        "bit_depth": BIT_DEPTH,
        "peak_target_dbfs": PEAK_DBFS,
        "fade_ms": FADE_MS,
        "fade_shape": "raised_cosine",
        "dc_block_hz": DC_BLOCK_HZ,
        "voice_set": ["pulse_12.5", "pulse_25", "pulse_50", "triangle",
                      "noise_short", "noise_long"],
        "looping_names": sorted(LOOPING),
        "required_names": REQUIRED_NAMES,
        "name_groups": NAME_GROUPS,
        "effects": effects,
    }
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    return manifest


# -------------------------------------------------------------------- preview


def _font(size: int):
    """A monospaced TrueType face at this size, or Pillow's built in bitmap font.

    A candidate that is missing is skipped, and one that exists but cannot be opened
    (a truncated or locked font file) falls through to the next candidate rather than
    ending the preview: the sheet is a measurement aid and must still be written.
    """
    from PIL import ImageFont
    for candidate in ("C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/arial.ttf"):
        if not os.path.exists(candidate):
            continue
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def write_preview(manifest: dict, wav_dir: str, png_path: str) -> dict:
    """A contact sheet of every effect, drawn at three times its natural size.

    One cell per effect, two columns: a full waveform in the top line and the
    first 60 ms below it, so the attack is visible as well as the overall shape.
    """
    from PIL import Image, ImageDraw

    cell_w, cell_h = 260, 54
    cols = 2
    rows = (len(manifest["effects"]) + cols - 1) // cols
    scale = PREVIEW_SCALE
    sheet = Image.new("RGB", (cell_w * cols * scale, cell_h * rows * scale), (16, 16, 24))
    draw = ImageDraw.Draw(sheet)
    font = _font(9 * scale)
    small = _font(7 * scale)
    wav_cache = {}
    for index, entry in enumerate(manifest["effects"]):
        col, row = index % cols, index // cols
        ox, oy = col * cell_w * scale, row * cell_h * scale
        draw.rectangle([ox + 2, oy + 2, ox + cell_w * scale - 3, oy + cell_h * scale - 3],
                       outline=(60, 60, 90))
        name = entry["name"]
        draw.text((ox + 6, oy + 4), name, fill=(220, 220, 240), font=font)
        draw.text((ox + 6, oy + 6 + 9 * scale),
                  "%.2fs  %+.2f dBFS  %s" % (entry["length_seconds"], entry["peak_dbfs"],
                                             ",".join(entry["voices"])[:28]),
                  fill=(150, 170, 200), font=small)
        if name not in wav_cache:
            with wave.open(os.path.join(wav_dir, entry["files"]["wav"]), "rb") as handle:
                raw = handle.readframes(handle.getnframes())
            wav_cache[name] = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
        audio = wav_cache[name]
        top = oy + 4 + 18 * scale
        mid = top + 12 * scale
        width = cell_w * scale - 12
        for line_index, (start, span) in enumerate((
                (0, audio.size),
                (0, min(audio.size, int(0.06 * SR))))):
            seg = audio[start:start + span]
            base = mid + line_index * 22 * scale
            if seg.size == 0:
                continue
            n = min(width, seg.size)
            buckets = np.array_split(seg, n)
            highs = np.array([b.max() for b in buckets])
            lows = np.array([b.min() for b in buckets])
            for x in range(n):
                draw.line([(ox + 6 + x, base - highs[x] * 9 * scale),
                           (ox + 6 + x, base - lows[x] * 9 * scale)],
                          fill=(120, 220, 160) if line_index == 0 else (240, 190, 120))
            draw.line([(ox + 6, base), (ox + 6 + n, base)], fill=(40, 40, 60))
    os.makedirs(os.path.dirname(os.path.abspath(png_path)) or ".", exist_ok=True)
    sheet.save(png_path)
    return {"preview": os.path.abspath(png_path), "scale": scale,
            "width": sheet.width, "height": sheet.height, "cells": len(manifest["effects"])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Synthesise the NES style sound effect set.")
    parser.add_argument("--out", default=os.path.join(ROOT, OUT_REL))
    parser.add_argument("--preview", default=os.path.join(ROOT, PREVIEW_DIR_REL, PREVIEW_NAME))
    parser.add_argument("--no-ogg", action="store_true")
    parser.add_argument("--no-preview", action="store_true")
    args = parser.parse_args(argv)

    manifest = build(args.out, make_ogg=not args.no_ogg)
    if args.no_ogg and os.path.isdir(args.out) and any(
            n.endswith(".ogg") for n in os.listdir(args.out)):
        # --no-ogg exists for a fast iteration loop. It is not a way to refresh a folder
        # whose manifest lists oggs: the manifest written here would drop them, and the
        # committed set would then claim 21 wav and no ogg while 21 oggs sit beside them.
        print("Q: --no-ogg wrote a manifest without ogg entries, but %s already holds oggs."
              % args.out)
        print("Q: run tools\\sfx.py without --no-ogg to restore the committed manifest.")
    missing = [e["name"] for e in manifest["effects"] if e["files"].get("ogg") is None] \
        if not args.no_ogg else []
    for entry in manifest["effects"]:
        print("P: %-18s %5.3fs  peak %+.2f dBFS  rms %+.2f dBFS  %s"
              % (entry["name"], entry["length_seconds"], entry["peak_dbfs"],
                 entry["rms_dbfs"], ",".join(entry["voices"])))
    print("P: %d effects, %d wav, %d ogg" %
          (len(manifest["effects"]), len(manifest["effects"]),
           sum(1 for e in manifest["effects"] if e["files"].get("ogg"))))
    if missing:
        print("P: ogg failures: %s" % ", ".join(missing))
    if not args.no_preview:
        info = write_preview(manifest, args.out, args.preview)
        print("P: preview %s at %dx" % (info["preview"], info["scale"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
