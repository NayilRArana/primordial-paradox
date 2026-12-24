"""Music arrangement engine, tier 0 rebuild of bullet-hell-engine engines/music.

The book (REBUILD.md section 1.50 and engines/music/RUNBOOK.md) describes one
sound file going in and the notes that were heard, where each note came from,
and the song in 13 chiptune styles coming out.

Command (from the folder that holds the engines package):

    python -m engines.music SONG.wav --out DIR [--tier 0] [--seed N]
        [--answers FILE] [--styles a,b|all] [--jobs N]
    python -m engines.music check DIR

Outputs, matching the book's runbook:

    prepared.wav       the input as 44100 Hz, 16 bit, two sides
    heard.json         the note file as the listener wrote it
    provenance.json    for every part and every note, where it came from
    notes.json         the same notes with the chosen tempo
    styles/STYLE.wav   one file per style
    patterns/STYLE.txt tracker pattern text (an addition, see REPORT.md)
    manifest.json      every stage: inputs, outputs, SHA-256, command, seed
    answers.json       model answers; {} at tier 0

Tier 0 is free: standard library plus numpy, offline, deterministic, no model
calls. Tiers 1 to 3 are refused by this rebuild.

This rebuild keeps the book's file shapes, options, refusals, manifest keys,
roles and style list. The book's two trained listening networks (jax) are not
available from the OCR, so listen() here is a classical numpy stand-in; the
13 renderers are numpy chip-style synthesisers, not the original Node chip
emulators. See REPORT.md for the exact mapping and the gaps.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import random
import struct
import sys
import wave
from pathlib import Path

import numpy as np

ENGINE = "engines.music"
FORMAT_VERSION = 1
PREPARED_RATE = 44100
MIN_SECONDS = 0.5
MAX_STYLE_ROWS = 256

STYLES = (
    "2a03",
    "mm",
    "castlevania",
    "vrc6",
    "vrc7",
    "fds",
    "mmc5",
    "n163",
    "s5b",
    "genesis",
    "snes_mmx",
    "snes_ff6",
    "n64",
)

PITCHED_INSTRUMENTS = ("steel_pan", "brass", "organ", "choir", "strum", "bass")
DRUM_INSTRUMENTS = ("kick", "snare", "hat", "tom", "bongo", "cowbell", "grater", "crash")
INSTRUMENTS = PITCHED_INSTRUMENTS + DRUM_INSTRUMENTS
INSTRUMENT_NO = {name: i + 1 for i, name in enumerate(INSTRUMENTS)}
DRUM_PITCH = {
    "kick": 36,
    "snare": 38,
    "hat": 42,
    "tom": 45,
    "bongo": 60,
    "cowbell": 56,
    "grater": 50,
    "crash": 49,
}
RESERVED_NAMES = {
    "prepared.wav",
    "heard.json",
    "notes.json",
    "provenance.json",
    "manifest.json",
    "answers.json",
}

# Style metadata from the runbook. Rates and channel counts follow the
# runbook's "Output: ... (mono|stereo, 44100|32000)" lines.
STYLE_INFO = {
    "2a03": {"about": "NES, the game's own chip", "rate": 44100, "channels": 1},
    "mm": {"about": "in the manner of Mega Man 1 to 6", "rate": 44100, "channels": 1},
    "castlevania": {"about": "in the manner of Castlevania 1 to 3", "rate": 44100, "channels": 1},
    "vrc6": {"about": "Konami VRC6", "rate": 44100, "channels": 1},
    "vrc7": {"about": "Konami VRC7", "rate": 44100, "channels": 1},
    "fds": {"about": "Famicom Disk System", "rate": 44100, "channels": 1},
    "mmc5": {"about": "Nintendo MMC5", "rate": 44100, "channels": 1},
    "n163": {"about": "Namco 163", "rate": 44100, "channels": 1},
    "s5b": {"about": "Sunsoft 5B", "rate": 44100, "channels": 1},
    "genesis": {"about": "Mega Drive, in the manner of Sonic 1 to 3", "rate": 44100, "channels": 2},
    "snes_mmx": {"about": "SNES, in the manner of Mega Man X", "rate": 32000, "channels": 2},
    "snes_ff6": {"about": "SNES, in the manner of Final Fantasy VI", "rate": 32000, "channels": 2},
    "n64": {"about": "Nintendo 64, in the manner of Super Mario 64", "rate": 32000, "channels": 2},
}


class EngineError(ValueError):
    """A refusal: the run stops before writing anything it should not."""


class TierUnavailable(EngineError):
    """Tier 1, 2 or 3 asked for in this tier 0 rebuild."""


# ---------------------------------------------------------------------------
# Small helpers


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def write_json(path, obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=1, ensure_ascii=True) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def write_text(path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def round3(value) -> float:
    return float(round(float(value) + 0.0, 3))


def round6(value) -> float:
    return float(round(float(value) + 0.0, 6))


# ---------------------------------------------------------------------------
# WAV reading, writing and prepare


def read_wav(path):
    """Read a RIFF/WAVE file into float samples in -1..1, shape (frames, channels).

    Supports PCM 8/16/24/32 bit, IEEE float 32/64 and WAVE_FORMAT_EXTENSIBLE.
    """
    data = Path(path).read_bytes()
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise EngineError(f"cannot read input as WAV: {Path(path).name}")
    pos = 12
    fmt = None
    audio = None
    while pos + 8 <= len(data):
        cid = data[pos:pos + 4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        body = data[pos + 8:pos + 8 + size]
        pos += 8 + size + (size & 1)
        if cid == b"fmt ":
            fmt = body
        elif cid == b"data":
            audio = body
    if fmt is None or audio is None or len(fmt) < 16:
        raise EngineError(f"cannot read input as WAV: {Path(path).name}")
    tag, channels, rate, _byte_rate, block_align, bits = struct.unpack_from("<HHIIHH", fmt, 0)
    if tag == 0xFFFE and len(fmt) >= 26:
        tag = struct.unpack_from("<H", fmt, 24)[0]
    if channels < 1 or rate < 1:
        raise EngineError("WAV header has no channels or rate")
    bytes_per = bits // 8
    if bytes_per < 1 or block_align != channels * bytes_per:
        raise EngineError("WAV sample layout is not supported")
    frames = len(audio) // block_align
    if frames < 1:
        raise EngineError("WAV has no frames")
    raw = audio[:frames * block_align]
    if tag == 1:
        if bits == 8:
            x = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
        elif bits == 16:
            x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
        elif bits == 24:
            b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
            v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
            v = np.where(v >= (1 << 23), v - (1 << 24), v)
            x = v.astype(np.float64) / 8388608.0
        elif bits == 32:
            x = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
        else:
            raise EngineError(f"PCM WAV with {bits} bits is not supported")
    elif tag == 3:
        if bits == 32:
            x = np.frombuffer(raw, dtype="<f4").astype(np.float64)
        elif bits == 64:
            x = np.frombuffer(raw, dtype="<f8").astype(np.float64)
        else:
            raise EngineError(f"float WAV with {bits} bits is not supported")
    else:
        raise EngineError(f"WAV format tag {tag} is not supported")
    x = x.reshape(frames, channels)
    if not np.all(np.isfinite(x)):
        raise EngineError("input has values that are not numbers")
    return x, int(rate)


def write_wav(path, samples, rate, channels=None) -> None:
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    ch = int(x.shape[1])
    if channels is not None and ch != int(channels):
        raise EngineError("channel count does not match the samples")
    y = np.clip(x, -1.0, 1.0) * 32767.0
    ints = np.where(y >= 0.0, np.floor(y + 0.5), np.ceil(y - 0.5)).astype("<i2")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(int(rate))
        w.writeframes(ints.tobytes())


def prepare_audio(samples, rate):
    """The runbook's prepare: stereo, 44100 Hz, int16 range, clipped."""
    x = np.asarray(samples, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    n, ch = x.shape
    if n / float(rate) < MIN_SECONDS:
        raise EngineError("input is shorter than the 0.5 s minimum")
    if not np.any(np.abs(x) > 1e-5):
        raise EngineError("silent: the sound is silent")
    if ch == 1:
        x = np.repeat(x, 2, axis=1)
    elif ch > 2:
        x = x[:, :2]
    if rate != PREPARED_RATE:
        n_out = int(round(n * PREPARED_RATE / float(rate)))
        old = np.arange(n, dtype=np.float64) / float(rate)
        new = np.arange(n_out, dtype=np.float64) / float(PREPARED_RATE)
        x = np.stack([np.interp(new, old, x[:, c]) for c in range(2)], axis=1)
    x = np.clip(x, -1.0, 1.0)
    return x


def load_prepared(path):
    x, rate = read_wav(path)
    if rate != PREPARED_RATE:
        raise EngineError("prepared.wav must be 44100 Hz")
    return x


# ---------------------------------------------------------------------------
# Listener (classical numpy stand-in for the book's two listening networks)

N_FFT = 2048
STFT_HOP = 256
PITCH_MIN = 28
PITCH_MAX = 96
HARMONIC_WEIGHTS = (1.0, 0.8, 0.6, 0.45, 0.3, 0.25)
PITCH_THRESHOLD = 0.075
MAX_NOTES_PER_ONSET = 3

STEP_SENTENCES = {
    "network": "the stand-in listener heard it in the input (the book uses two trained networks here)",
    "openings": "the search added it because a short attack at a note start fitted",
    "leftover": "the search added it because it was heard after the other notes were taken away",
}


def _stft_mag(mono, rate):
    n_fft = N_FFT
    hop = STFT_HOP
    if len(mono) < n_fft:
        mono = np.pad(mono, (0, n_fft - len(mono)))
    frames = np.lib.stride_tricks.sliding_window_view(mono, n_fft)[::hop]
    window = np.hanning(n_fft)
    mag = np.abs(np.fft.rfft(frames * window, axis=1))
    freqs = np.fft.rfftfreq(n_fft, 1.0 / float(rate))
    return mag, freqs


def _rms_envelope(mono, rate):
    win = 512
    hop = 64
    pad = win
    x = np.concatenate([np.zeros(pad), mono, np.zeros(win)])
    n_frames = 1 + (len(x) - win) // hop
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n_frames]
    rms = np.sqrt(np.mean(frames * frames, axis=1))
    times = np.arange(n_frames, dtype=np.float64) * hop / float(rate)
    return times, rms


def _onsets_from_mag(mag, freqs, mono, rate):
    """Onsets from positive spectral flux, timed at the window centre.

    Returns [(time, velocity 0..1)]. The flux peak comes when the attack is at
    the leading half of the Hann window; the half window correction puts the
    time back on the attack.
    """
    band = (freqs >= 50.0) & (freqs <= 9000.0)
    m = mag[:, band]
    diff = np.diff(m, axis=0, prepend=m[:1])
    flux = np.maximum(diff, 0.0).sum(axis=1)
    scale = float(np.percentile(flux, 99))
    if scale <= 0.0:
        return []
    flux = flux / scale
    median = float(np.median(flux))
    p75 = float(np.percentile(flux, 75))
    thr = max(0.10, median + 2.5 * (p75 - median))
    cand = []
    for i in range(1, len(flux) - 1):
        if flux[i] >= thr and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1]:
            cand.append(i)
    picked = []
    for i in cand:
        if picked and (i - picked[-1]) * STFT_HOP / float(rate) < 0.07:
            if flux[i] > flux[picked[-1]]:
                picked[-1] = i
        else:
            picked.append(i)
    _times, rms = _rms_envelope(mono, rate)
    peak = float(rms.max()) if len(rms) else 0.0
    out = []
    for i in picked:
        t = i * STFT_HOP / float(rate) + N_FFT / (2.0 * rate) - 0.0005
        if t < 0.04:
            t = 0.0
        if peak > 0.0 and len(rms):
            j = int(round(t * rate / 64.0))
            lo = max(0, j - 4)
            hi = min(len(rms), j + int(0.05 * rate / 64.0))
            local = float(rms[lo:hi].max()) if hi > lo else 0.0
            vel = max(0.15, min(1.0, (local / peak) ** 0.5 * 1.5))
        else:
            vel = 0.6
        out.append((max(0.0, round(t, 6)), round(vel, 3)))
    merged = []
    for t, v in out:
        if merged and t - merged[-1][0] < 0.05:
            continue
        merged.append((t, v))
    return merged


def _spectrum_candidates(seg, freqs, resid, seg_energy):
    df = float(freqs[1] - freqs[0])
    out = []
    for midi in range(PITCH_MIN, PITCH_MAX + 1):
        f0 = 440.0 * (2.0 ** ((midi - 69) / 12.0))
        score = 0.0
        for k, w in enumerate(HARMONIC_WEIGHTS, 1):
            fk = f0 * k
            if fk >= (freqs[-1] - df):
                break
            idx = int(round(fk / df))
            if idx < 1 or idx >= len(resid) - 1:
                continue
            val = float(resid[idx - 1:idx + 2].max())
            score += w * w * val * val
        out.append((score / seg_energy, midi))
    return out


def _attenuate_harmonics(resid, freqs, midi):
    df = float(freqs[1] - freqs[0])
    f0 = 440.0 * (2.0 ** ((midi - 69) / 12.0))
    for k in range(1, 7):
        fk = f0 * k
        if fk >= (freqs[-1] - df):
            break
        idx = int(round(fk / df))
        lo = max(1, idx - 2)
        hi = min(len(resid), idx + 3)
        resid[lo:hi] *= 0.12


def _note_duration(mag, freqs, rate, f0, start_frame, fallback):
    df = float(freqs[1] - freqs[0])
    cols = []
    for k in (1, 2, 3):
        idx = int(round(f0 * k / df))
        if 1 <= idx < len(freqs):
            cols.append(idx)
    if not cols:
        return fallback
    max_frames = int(1.8 * rate / STFT_HOP)
    end = min(len(mag), start_frame + max_frames)
    e = mag[start_frame:end][:, cols].sum(axis=1)
    if len(e) == 0:
        return fallback
    peak = float(e[:min(6, len(e))].max())
    if peak <= 0.0:
        return fallback
    below = 0
    stop = len(e)
    for j, val in enumerate(e):
        if j >= 2 and val < 0.22 * peak:
            below += 1
            if below >= 3:
                stop = j
                break
        else:
            below = 0
    dur = stop * STFT_HOP / float(rate)
    return float(min(1.6, max(0.05, dur)))


def _pitch_instrument(midi, decay_ratio, centroid, flatness, dur):
    if midi <= 48:
        return "bass"
    if decay_ratio < 0.35:
        return "steel_pan"
    if dur <= 0.14:
        return "strum"
    if centroid > 1300.0:
        return "brass"
    if flatness < 0.12:
        return "choir"
    return "organ"


def _classify_drum(mag, freqs, f, rate):
    """Classify a drum at STFT frame f from its attack spectrum and high decay."""
    if f > 0:
        att = np.maximum(0.0, mag[f] - mag[f - 1])
    else:
        att = mag[f].copy()
    if float((att ** 2).sum()) <= 1e-12:
        att = mag[f].copy()
    total = float((att ** 2).sum()) + 1e-12
    low = float((att[freqs < 220.0] ** 2).sum() / total)
    high = float((att[freqs > 4000.0] ** 2).sum() / total)
    centroid = float((freqs * att).sum() / (float(att.sum()) + 1e-12))
    hi = freqs > 2500.0
    end = min(len(mag), f + int(0.3 * rate / STFT_HOP))
    e = np.sqrt((mag[f:end][:, hi] ** 2).sum(axis=1))
    if len(e) == 0:
        d_dur = 0.05
    else:
        peak = float(e[:min(3, len(e))].max())
        if peak <= 0.0:
            d_dur = 0.05
        else:
            d_dur = len(e) * STFT_HOP / float(rate)
            below = 0
            for j, val in enumerate(e):
                if j >= 2 and val < 0.25 * peak:
                    below += 1
                    if below >= 2:
                        d_dur = j * STFT_HOP / float(rate)
                        break
                else:
                    below = 0
            d_dur = max(0.03, d_dur)
    if low > 0.5 and centroid < 6500.0 and d_dur <= 0.25:
        return "kick", d_dur, high
    if high > 0.24:
        if d_dur >= 0.2:
            return "crash", d_dur, high
        if d_dur >= 0.10:
            return "snare", d_dur, high
        return "hat", d_dur, high
    if centroid < 400.0 and d_dur >= 0.1:
        return "tom", d_dur, high
    if high > 0.15 and d_dur >= 0.1:
        return "grater", d_dur, high
    return None, d_dur, high


def listen(prepared, rate):
    """Return (heard_doc, provenance_doc) for prepared audio.

    A greedy, deterministic spectral listener. Every onset is examined; up to
    three harmonic candidates are taken, the first from step "network", the
    rest from "leftover" (heard after the earlier ones were taken out). A
    short high noise at a pitched note's start becomes step "openings".
    """
    x = np.asarray(prepared, dtype=np.float64)
    mono = x.mean(axis=1)
    n = len(mono)
    seconds = n / float(rate)
    mag, freqs = _stft_mag(mono, rate)
    band = (freqs >= 40.0) & (freqs <= 9000.0)
    total_energy = float((mag[:, band] ** 2).sum()) + 1e-12
    raw_onsets = _onsets_from_mag(mag, freqs, mono, rate)
    records = []
    onset_times = []

    for start, vel in raw_onsets:
        if start >= seconds:
            continue
        onset_times.append(start)
        f = int(round(start * rate / STFT_HOP))
        f = max(0, min(len(mag) - 1, f))
        seg = mag[f:min(len(mag), f + 6)].mean(axis=0)
        seg_energy = float((seg[band] ** 2).sum()) + 1e-12
        resid = seg.copy()
        pitched = []
        for k in range(MAX_NOTES_PER_ONSET):
            scores = _spectrum_candidates(seg, freqs, resid, seg_energy)
            score, midi = max(scores, key=lambda pair: (pair[0], -pair[1]))
            if score < PITCH_THRESHOLD:
                break
            f0 = 440.0 * (2.0 ** ((midi - 69) / 12.0))
            dur = _note_duration(mag, freqs, rate, f0, f, fallback=0.08)
            decay_ratio = _decay_ratio(mag, freqs, rate, f0, f)
            centroid = float((freqs * seg).sum() / (float(seg.sum()) + 1e-12))
            flat = float(np.exp(np.log(seg + 1e-9).mean()) / (float(seg.mean()) + 1e-12))
            inst = _pitch_instrument(midi, decay_ratio, centroid, flat, dur)
            pitched.append(
                {
                    "instrument": inst,
                    "pitch": int(midi),
                    "tone": None,
                    "start": max(0.0, round6(start)),
                    "dur": round6(dur),
                    "vel": vel,
                    "sure": round3(min(1.0, 0.35 + score)),
                    "from": "network" if k == 0 else "leftover",
                    "match": round(float(max(0.05, min(1.0, score))), 4),
                    "energy_share": round6(min(1.0, seg_energy * score / total_energy)),
                    "merged": 1,
                }
            )
            _attenuate_harmonics(resid, freqs, midi)

        # A drum hit can sit on the same onset as pitched notes (a kick or hat
        # under the tune). Look at the attack spectrum and the high decay.
        drum, d_dur, d_high = _classify_drum(mag, freqs, f, rate)
        high_first = d_high
        drum_record = None
        if drum is not None:
            drum_from = "network"
            if pitched and drum in ("hat", "grater") and high_first > 0.16 and d_dur <= 0.1:
                drum_from = "openings"
            tone = None
            if drum in ("tom", "bongo"):
                tone = round3(min(1.0, max(0.0, d_high)))
            drum_record = {
                "instrument": drum,
                "pitch": None,
                "tone": tone,
                "start": max(0.0, round6(start)),
                "dur": round6(max(0.04, min(0.45, d_dur))),
                "vel": vel,
                "sure": 0.6,
                "from": drum_from,
                "match": 0.5,
                "energy_share": round6(min(1.0, float((mag[f] ** 2).sum()) / total_energy)),
                "merged": 1,
            }
        elif pitched and high_first > 0.28 and d_dur <= 0.12:
            drum_record = {
                "instrument": "grater",
                "pitch": None,
                "tone": None,
                "start": max(0.0, round6(start)),
                "dur": 0.045,
                "vel": vel,
                "sure": 0.45,
                "from": "openings",
                "match": 0.4,
                "energy_share": round6(min(1.0, float((mag[f] ** 2).sum()) / total_energy)),
                "merged": 1,
            }
        if not pitched and drum_record is None:
            # Anything that is neither harmonic nor a known drum still has to
            # be heard; call it a grater, the book's catch-all noise drum.
            drum_record = {
                "instrument": "grater",
                "pitch": None,
                "tone": None,
                "start": max(0.0, round6(start)),
                "dur": round6(max(0.04, min(0.3, d_dur))),
                "vel": vel,
                "sure": 0.4,
                "from": "network",
                "match": 0.3,
                "energy_share": round6(min(1.0, float((mag[f] ** 2).sum()) / total_energy)),
                "merged": 1,
            }
        records.extend(pitched)
        if drum_record is not None:
            records.append(drum_record)

    bpm = estimate_bpm([r["start"] for r in records])
    heard, provenance = _finish_documents(records, bpm)
    return heard, provenance


def _decay_frames(mag, start_frame, band):
    max_frames = int(0.45 * PREPARED_RATE / STFT_HOP)
    end = min(len(mag), start_frame + max_frames)
    e = np.sqrt((mag[start_frame:end][:, band] ** 2).sum(axis=1))
    if len(e) == 0:
        return 0.05
    peak = float(e[:min(3, len(e))].max())
    if peak <= 0.0:
        return 0.05
    below = 0
    for j, val in enumerate(e):
        if j >= 2 and val < 0.25 * peak:
            below += 1
            if below >= 2:
                return max(0.03, j * STFT_HOP / float(PREPARED_RATE))
        else:
            below = 0
    return max(0.03, len(e) * STFT_HOP / float(PREPARED_RATE))


def _decay_ratio(mag, freqs, rate, f0, start_frame):
    df = float(freqs[1] - freqs[0])
    cols = []
    for k in (1, 2, 3):
        idx = int(round(f0 * k / df))
        if 1 <= idx < len(freqs):
            cols.append(idx)
    if not cols:
        return 0.5
    end = min(len(mag), start_frame + int(0.5 * rate / STFT_HOP))
    e = mag[start_frame:end][:, cols].sum(axis=1)
    if len(e) < 4:
        return 0.5
    peak = float(e[:min(4, len(e))].max())
    if peak <= 0.0:
        return 0.5
    tail = float(e[-3:].mean())
    return max(0.0, min(1.0, tail / peak))


def _finish_documents(records, bpm):
    # Merge notes with one instrument, start, pitch and tone. Keep the louder
    # one (first on a tie) and count the merge.
    merged = {}
    order = []
    for rec in sorted(
        records,
        key=lambda r: (r["start"], r["instrument"], -1 if r["pitch"] is None else r["pitch"], r["from"]),
    ):
        key = (rec["instrument"], round(rec["start"], 3), rec["pitch"], rec.get("tone"))
        if key in merged:
            kept = merged[key]
            kept["merged"] += 1
            if rec["vel"] > kept["vel"]:
                for field in ("start", "dur", "vel", "sure", "from", "match", "energy_share"):
                    kept[field] = rec[field]
        else:
            merged[key] = dict(rec)
            order.append(key)

    final = [merged[k] for k in order]
    final.sort(key=lambda r: (r["start"], INSTRUMENTS.index(r["instrument"]), -1 if r["pitch"] is None else r["pitch"]))

    parts = []
    for inst in INSTRUMENTS:
        notes = []
        for rec in final:
            if rec["instrument"] != inst:
                continue
            note = {
                "start": round6(rec["start"]),
                "dur": round6(rec["dur"]),
                "pitch": None if rec["pitch"] is None else int(rec["pitch"]),
                "vel": round3(rec["vel"]),
            }
            if inst in ("tom", "bongo"):
                note["tone"] = round3(rec["tone"] if rec["tone"] is not None else 0.0)
            notes.append(note)
        if notes:
            parts.append({"instrument": inst, "notes": notes})

    heard = {"bpm": round3(bpm), "parts": parts}

    each = []
    for rec in final:
        final_note = {
            "instrument": rec["instrument"],
            "pitch": rec["pitch"],
            "tone": rec["tone"],
            "start": round6(rec["start"]),
            "sure": rec["sure"],
        }
        changed = sorted(
            key for key in ("instrument", "pitch", "tone", "start")
            if final_note[key] != rec[key]
        )
        each.append(
            {
                "instrument": rec["instrument"],
                "pitch": rec["pitch"],
                "tone": rec["tone"],
                "start": round6(rec["start"]),
                "dur": round6(rec["dur"]),
                "vel": round3(rec["vel"]),
                "from": rec["from"],
                "proposed": final_note,
                "changed": changed,
                "moved_ms": 0.0,
                "match": round(float(rec["match"]), 4),
                "energy_share": round6(rec["energy_share"]),
                "merged": int(rec["merged"]),
            }
        )

    from_counts = {}
    for rec in final:
        from_counts[rec["from"]] = from_counts.get(rec["from"], 0) + 1
    part_rows = []
    for part in parts:
        rows = [r for r in final if r["instrument"] == part["instrument"]]
        counts = {}
        for r in rows:
            counts[r["from"]] = counts.get(r["from"], 0) + 1
        part_rows.append({"instrument": part["instrument"], "notes": len(rows), "from": counts})
    matches = [float(r["match"]) for r in final] or [0.0]
    provenance = {
        "steps": dict(STEP_SENTENCES),
        "parts": part_rows,
        "median_match": round6(float(np.median(matches))),
        "lowest_match": round6(float(min(matches))),
        "changed_by_search": sum(1 for rec in each if rec["changed"]),
        "from_totals": from_counts,
        "each": each,
    }
    return heard, provenance


# ---------------------------------------------------------------------------
# Tempo and chroma (the book's two free measures)


def estimate_bpm(onsets):
    if len(onsets) < 4:
        return 120.0
    t = np.sort(np.asarray(onsets, dtype=np.float64))
    diffs = np.diff(t)
    diffs = diffs[diffs > 0.03]
    if len(diffs) == 0:
        return 120.0
    bpm0 = 60.0 / float(np.median(diffs))
    while bpm0 > 170.0:
        bpm0 /= 2.0
    while bpm0 < 58.0:
        bpm0 *= 2.0
    # Refine with a least squares fit to sixteenth rows around the first onset.
    grid = 15.0 / bpm0
    k = np.round((t - t[0]) / grid)
    if float(k[-1] - k[0]) >= 4.0:
        A = np.stack([np.ones(len(k)), k], axis=1)
        coef, _res, _rank, _sv = np.linalg.lstsq(A, t - t[0], rcond=None)
        slope = float(coef[1])
        if slope > 0.0:
            bpm = 15.0 / slope
            while bpm > 170.0:
                bpm /= 2.0
            while bpm < 58.0:
                bpm *= 2.0
            return round(bpm, 3)
    return round(bpm0, 3)


def tempo_readings(bpm):
    readings = {
        "free": 1.0 * float(bpm),
        "half": 0.5 * float(bpm),
        "double": 2.0 * float(bpm),
        "two_thirds": 2.0 / 3.0 * float(bpm),
        "three_halves": 1.5 * float(bpm),
    }
    return {k: round(v, 3) for k, v in readings.items() if 58.0 <= v <= 250.0}


def tempo_cost(starts, bpm):
    """The book's cost of a reading: 16th grid fit, luck removed, 6 places."""
    starts = [float(s) for s in starts]
    if not starts:
        return 1.0
    six = 15.0 / float(bpm)
    z = sum(complex(math.cos(2.0 * math.pi * s / six), math.sin(2.0 * math.pi * s / six)) for s in starts)
    phase = (math.atan2(z.imag, z.real) % (2.0 * math.pi)) * six / (2.0 * math.pi)
    inside = 0
    for s in starts:
        d = ((s - phase + six / 2.0) % six) - six / 2.0
        if abs(d) <= 0.016:
            inside += 1
    share = inside / len(starts)
    luck = min(0.9, 0.032 / six)
    return round(1.0 - (share - luck) / (1.0 - luck), 6)


def pick_tempo(heard):
    """Tier 0 always keeps the free reading; the note file replaces bpm."""
    bpm = float(heard.get("bpm", 120.0))
    doc = {"bpm": round3(bpm), "parts": heard["parts"]}
    return doc


def chroma_distance(first, second, rate):
    """The book's chroma distance: ten frames a second, 186 ms windows."""
    def frames(samples, rate_):
        x = np.asarray(samples, dtype=np.float64)
        mono = x.mean(axis=1) if x.ndim == 2 else x
        win = max(8, int(0.186 * rate_))
        hop = max(1, int(rate_ / 10.0))
        if len(mono) < win:
            mono = np.pad(mono, (0, win - len(mono)))
        windowed = np.lib.stride_tricks.sliding_window_view(mono, win)[::hop]
        window = np.hanning(win)
        mag = np.abs(np.fft.rfft(windowed * window, axis=1))
        freqs = np.fft.rfftfreq(win, 1.0 / float(rate_))
        band = (freqs >= 55.0) & (freqs <= 4000.0)
        mag = mag[:, band]
        f = freqs[band]
        bins = (np.round(12.0 * np.log2(f / 440.0)).astype(int)) % 12
        chroma = np.zeros((len(mag), 12), dtype=np.float64)
        for b in range(12):
            chroma[:, b] = mag[:, bins == b].sum(axis=1)
        loud = np.sqrt((chroma ** 2).sum(axis=1))
        norm = loud[:, None].copy()
        norm[norm == 0.0] = 1.0
        return chroma / norm, loud

    ca, la = frames(first, rate)
    cb, _lb = frames(second, rate)
    n = len(ca)
    if len(cb) < n:
        cb = np.vstack([cb, np.zeros((n - len(cb), 12))])
    else:
        cb = cb[:n]
    cosines = (ca * cb).sum(axis=1)
    total = float(la.sum())
    if total <= 0.0:
        return 0.0
    return round(float((la * (1.0 - cosines)).sum() / total), 6)


# ---------------------------------------------------------------------------
# Roles: the common first step of every style


def _fold_to_range(pitch, lo, hi):
    p = int(pitch)
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return max(lo, min(hi, p))


def song_seconds(doc, default=0.0):
    end = default
    for part in doc.get("parts", []):
        for n in part.get("notes", []):
            end = max(end, float(n["start"]) + float(n["dur"]))
    return end


def build_roles(doc, lead=None):
    """Snap, split into lines, fold ranges, quantise loudness.

    The book's roles: bar by bar, one pitched note becomes one line, a line
    with two notes at once keeps the higher, every other pitched note becomes
    one more line, times snap to the sixteenth grid, loudness has 15 steps,
    and notes outside a voice's range move by octaves.
    """
    bpm = float(doc.get("bpm", 120.0))
    if bpm <= 0.0:
        raise EngineError("bpm must be positive")
    grid = 60.0 / bpm / 4.0
    flat = []
    for part in doc.get("parts", []):
        inst = part.get("instrument")
        if inst not in INSTRUMENTS:
            raise EngineError(f"unknown instrument: {inst}")
        for n in part.get("notes", []):
            pitch = n.get("pitch")
            if inst in DRUM_INSTRUMENTS:
                if pitch is not None:
                    raise EngineError(f"drum note {inst} must have pitch null")
            elif pitch is None:
                raise EngineError(f"pitched note {inst} has no pitch")
            flat.append(
                {
                    "instrument": inst,
                    "start": max(0.0, round(float(n["start"]) / grid) * grid),
                    "dur": max(grid, round(float(n["dur"]) / grid) * grid),
                    "pitch": None if pitch is None else int(round(float(pitch))),
                    "vel": max(1, min(15, int(round(float(n.get("vel", 0.8)) * 15.0)))),
                    "tone": n.get("tone"),
                }
            )

    pitched = {}
    drums = []
    for n in flat:
        if n["instrument"] in DRUM_INSTRUMENTS:
            n = dict(n)
            n["dur"] = max(0.05, min(grid, float(n["dur"])))
            # tones keep their place only on toms and bongos
            if n["instrument"] in ("tom", "bongo") and n.get("tone") is None:
                n["tone"] = 0.5
            drums.append(n)
        else:
            pitched.setdefault(n["instrument"], []).append(dict(n))

    lines = {}
    extras = {}
    for inst, ns in pitched.items():
        ns.sort(key=lambda r: (r["start"], -(r["pitch"] or 0)))
        line = []
        extra = []
        for n in ns:
            if line and abs(n["start"] - line[-1]["start"]) < 1e-9:
                if n["pitch"] is not None and n["pitch"] > (line[-1]["pitch"] or 0):
                    prev = line[-1]
                    line[-1] = n
                    extra.append(prev)
                else:
                    extra.append(n)
            else:
                line.append(n)
        line.sort(key=lambda r: (r["start"], -(r["pitch"] or 0)))
        for i in range(len(line) - 1):
            gap = line[i + 1]["start"] - line[i]["start"]
            if gap > 0:
                line[i]["dur"] = max(grid * 0.5, min(line[i]["dur"], gap))
        lines[inst] = line
        extras[inst] = extra

    def score_inst(inst):
        line = lines[inst]
        if not line:
            return (0, -1.0, inst)
        mean_pitch = sum(float(n["pitch"]) for n in line) / len(line)
        return (len(line), mean_pitch, inst)

    optional = [i for i in lines if i not in ("bass", "strum")]
    if lead is not None:
        if lead not in PITCHED_INSTRUMENTS or lead in ("bass", "strum"):
            raise EngineError("lead must be a pitched part other than bass or strum")
        if lead not in lines or not lines[lead]:
            raise EngineError(f"the part named as lead has no notes: {lead}")
    elif optional:
        lead = max(optional, key=score_inst)
    elif lines:
        lead = max(lines, key=score_inst)
    else:
        lead = None

    remaining = [i for i in optional if i != lead]
    second = max(remaining, key=score_inst) if remaining else None

    lead_line = []
    if lead is not None:
        lead_line = [
            {**n, "pitch": _fold_to_range(n["pitch"], 55, 91)}
            for n in lines[lead]
        ]
    second_line = []
    if second is not None:
        second_line = [
            {**n, "pitch": _fold_to_range(n["pitch"], 48, 84)}
            for n in lines[second]
        ]
    chord_events = []
    for inst in ("bass", "strum"):
        chord_events.extend([])  # their extras are dropped, not chord voices
    for inst, line in lines.items():
        if inst in ("bass", "strum"):
            continue
        if inst in (lead, second):
            chord_events.extend(
                {**n, "pitch": _fold_to_range(n["pitch"], 48, 84)} for n in extras.get(inst, [])
            )
        else:
            chord_events.extend(
                {**n, "pitch": _fold_to_range(n["pitch"], 48, 84)} for n in line
            )
            chord_events.extend(
                {**n, "pitch": _fold_to_range(n["pitch"], 48, 84)} for n in extras.get(inst, [])
            )
    chord_events.sort(key=lambda r: (r["start"], r["pitch"] or 0))

    bass_line = []
    if "bass" in lines:
        bass_line = [{**n, "pitch": _fold_to_range(n["pitch"], 28, 55)} for n in lines["bass"]]
    strum_line = []
    if "strum" in lines:
        strum_line = [{**n, "pitch": _fold_to_range(n["pitch"], 48, 84)} for n in lines["strum"]]

    out_lines = {
        "lead": lead_line,
        "second": second_line,
        "chords": chord_events,
        "bass": bass_line,
        "strum": strum_line,
        "drums": sorted(drums, key=lambda r: (r["start"], DRUM_INSTRUMENTS.index(r["instrument"]))),
    }
    return {
        "bpm": bpm,
        "grid": grid,
        "lead": lead,
        "second": second,
        "lines": out_lines,
    }


# ---------------------------------------------------------------------------
# Style plans and synthesis

STYLE_PLANS = {
    "2a03": [
        ("PULSE1", "lead", "pulse25", 0.24, 0.0, None),
        ("PULSE2", "second", "pulse25", 0.15, 0.0, None),
        ("PULSE3", "chords", "pulse12", 0.08, 0.0, "arp"),
        ("TRIANGLE", "bass", "triangle", 0.30, 0.0, None),
        ("NOISE", "drums", "drums", 0.23, 0.0, "noise_drums"),
        ("SAMPLES", "drums", "drums", 0.12, 0.0, "hand_drums"),
    ],
    "mm": [
        ("PULSE1", "lead", "pulse25", 0.24, 0.0, None),
        ("PULSE2", "second", "pulse25", 0.15, 0.0, None),
        ("PULSE3", "chords", "pulse12", 0.08, 0.0, "arp"),
        ("TRIANGLE", "bass", "triangle", 0.30, 0.0, "gallop"),
        ("NOISE", "drums", "drums", 0.23, 0.0, "noise_drums"),
        ("SAMPLES", "drums", "drums", 0.13, 0.0, "hand_drums"),
    ],
    "castlevania": [
        ("PULSE1", "lead", "pulse25", 0.22, 0.0, None),
        ("PULSE2", "second", "pulse25", 0.14, 0.0, None),
        ("ECHO", "lead", "pulse25", 0.07, 0.0, "late_double"),
        ("CHORDS", "chords", "pulse12", 0.07, 0.0, "arp"),
        ("TRIANGLE", "bass", "triangle", 0.28, 0.0, "octave_jump"),
        ("NOISE", "drums", "drums", 0.20, 0.0, "noise_drums"),
    ],
    "vrc6": [
        ("VRC6_PULSE1", "lead", "pulse12", 0.23, 0.0, None),
        ("VRC6_PULSE2", "second", "pulse50", 0.13, 0.0, None),
        ("VRC6_SAW", "bass", "saw", 0.24, 0.0, None),
        ("PULSE1", "chords", "pulse25", 0.06, 0.0, "arp"),
        ("PULSE2_ECHO", "lead", "pulse25", 0.07, 0.0, "late_double"),
        ("NOISE", "drums", "drums", 0.22, 0.0, None),
    ],
    "vrc7": [
        ("FM1", "lead", "fm", 0.24, 0.0, None),
        ("FM2", "second", "fm", 0.14, 0.0, None),
        ("FM3", "bass", "fm", 0.24, 0.0, None),
        ("FM4", "chords", "fm", 0.07, 0.0, None),
        ("PULSE1_ECHO", "lead", "pulse25", 0.06, 0.0, "late_double"),
        ("FM5", "bass", "fm", 0.08, 0.0, "octave_down"),
        ("NOISE", "drums", "drums", 0.21, 0.0, None),
    ],
    "fds": [
        ("WAVE", "lead", "wave", 0.24, 0.0, None),
        ("PULSE1", "second", "pulse25", 0.12, 0.0, None),
        ("PULSE2_ECHO", "lead", "pulse25", 0.06, 0.0, "late_double"),
        ("CHORDS", "chords", "pulse12", 0.06, 0.0, "arp"),
        ("TRIANGLE", "bass", "triangle", 0.27, 0.0, None),
        ("NOISE", "drums", "drums", 0.22, 0.0, None),
    ],
    "mmc5": [
        ("MMC5_PULSE1", "lead", "pulse25", 0.24, 0.0, None),
        ("MMC5_PULSE2", "second", "pulse25", 0.15, 0.0, None),
        ("PULSE1", "chords", "pulse50", 0.07, 0.0, "arp"),
        ("PULSE2_ECHO", "lead", "pulse25", 0.07, 0.0, "late_double"),
        ("TRIANGLE", "bass", "triangle", 0.29, 0.0, None),
        ("NOISE", "drums", "drums", 0.22, 0.0, None),
    ],
    "n163": [
        ("WAVE1", "lead", "wave", 0.22, 0.0, None),
        ("WAVE2", "second", "wave", 0.13, 0.0, None),
        ("WAVE3", "bass", "wave", 0.26, 0.0, None),
        ("PULSE1_ECHO", "lead", "pulse25", 0.07, 0.0, "late_double"),
        ("PULSE2_CHORDS", "chords", "pulse12", 0.06, 0.0, "arp"),
        ("NOISE", "drums", "drums", 0.22, 0.0, None),
    ],
    "s5b": [
        ("S5B_A", "lead", "square", 0.22, 0.0, None),
        ("S5B_B", "second", "square", 0.14, 0.0, None),
        ("S5B_C", "chords", "square", 0.14, 0.0, "arp"),
        ("PULSE1_ECHO", "lead", "pulse25", 0.06, 0.0, "late_double"),
        ("TRIANGLE", "bass", "triangle", 0.26, 0.0, None),
        ("NOISE", "drums", "drums", 0.21, 0.0, None),
    ],
    "genesis": [
        ("FM1", "lead", "fm", 0.22, -0.15, None),
        ("FM2", "second", "fm", 0.14, 0.30, None),
        ("FM3", "bass", "fm", 0.26, 0.0, None),
        ("FM4", "chords", "fm", 0.08, -0.40, None),
        ("FM5", "chords", "fm", 0.08, 0.40, None),
        ("PSG_ECHO", "lead", "square", 0.05, 0.25, "late_double"),
        ("PSG_NOISE", "drums", "drums", 0.22, 0.0, None),
    ],
    "snes_mmx": [
        ("LEAD", "lead", "saw", 0.22, -0.10, None),
        ("LEAD_LATE", "lead", "saw", 0.12, 0.35, "late_double"),
        ("SECOND", "second", "saw", 0.12, -0.30, None),
        ("POWER", "chords", "saw", 0.09, 0.0, None),
        ("BASS", "bass", "saw", 0.25, 0.10, "short"),
        ("DRUMS", "drums", "drums", 0.20, 0.0, None),
    ],
    "snes_ff6": [
        ("STRINGS", "lead", "strings", 0.22, -0.15, None),
        ("STRINGS_LOW", "lead", "strings", 0.11, 0.25, "octave_down"),
        ("SECOND", "second", "strings", 0.12, 0.20, None),
        ("CHOIR", "chords", "choir", 0.10, -0.10, None),
        ("BASS", "bass", "bass_soft", 0.24, 0.0, None),
        ("DRUMS", "drums", "drums", 0.15, 0.0, None),
    ],
    "n64": [
        ("MARIMBA", "lead", "marimba", 0.24, -0.10, None),
        ("ACCORDION", "second", "accordion", 0.12, 0.25, None),
        ("CHOIR", "chords", "choir", 0.09, 0.0, None),
        ("STRUM", "strum", "marimba", 0.10, -0.30, None),
        ("BASS", "bass", "bass_soft", 0.22, 0.0, None),
        ("DRUMS", "drums", "drums", 0.16, 0.0, None),
    ],
}

_NOISE_TABLE = None


def _noise(n, offset):
    global _NOISE_TABLE
    if _NOISE_TABLE is None:
        rng = random.Random(20261223)
        _NOISE_TABLE = np.array([rng.random() * 2.0 - 1.0 for _ in range(1 << 16)], dtype=np.float64)
    idx = (np.arange(n) + int(offset)) % len(_NOISE_TABLE)
    return _NOISE_TABLE[idx]


def _midi_hz(pitch):
    return 440.0 * (2.0 ** ((float(pitch) - 69.0) / 12.0))


def _osc(wave, freq, n, rate):
    t = np.arange(n, dtype=np.float64) / float(rate)
    if wave in ("pulse12", "pulse25", "pulse50", "square"):
        duty = {"pulse12": 0.125, "pulse25": 0.25, "pulse50": 0.5, "square": 0.5}[wave]
        if wave == "square":
            a = np.where(np.mod(freq * t, 1.0) < 0.5, 1.0, -1.0)
            b = np.where(np.mod(freq * 1.004 * t, 1.0) < 0.5, 1.0, -1.0)
            return 0.5 * (a + b)
        return np.where(np.mod(freq * t, 1.0) < duty, 1.0, -1.0)
    if wave == "triangle":
        return 4.0 * np.abs(np.mod(freq * t, 1.0) - 0.5) - 1.0
    if wave == "saw":
        return 2.0 * np.mod(freq * t, 1.0) - 1.0
    if wave == "sine":
        return np.sin(2.0 * np.pi * freq * t)
    if wave == "wave":
        return np.sin(2.0 * np.pi * freq * t + 0.7 * np.sin(2.0 * np.pi * 5.5 * t))
    if wave == "fm":
        mod = 2.4 * np.exp(-t * 7.0)
        return np.sin(2.0 * np.pi * freq * t + mod * np.sin(2.0 * np.pi * 2.0 * freq * t))
    if wave == "strings":
        return 0.55 * (2.0 * np.mod(freq * t, 1.0) - 1.0) + 0.45 * np.sin(2.0 * np.pi * freq * t)
    if wave == "bass_soft":
        return 0.7 * (4.0 * np.abs(np.mod(freq * t, 1.0) - 0.5) - 1.0) + 0.3 * np.sin(2.0 * np.pi * freq * t)
    if wave == "marimba":
        return (
            np.sin(2.0 * np.pi * freq * t) * np.exp(-t * 9.0)
            + 0.35 * np.sin(2.0 * np.pi * 3.9 * freq * t) * np.exp(-t * 22.0)
            + 0.15 * np.sin(2.0 * np.pi * 9.2 * freq * t) * np.exp(-t * 40.0)
        )
    if wave == "accordion":
        a = np.where(np.mod(freq * t, 1.0) < 0.5, 1.0, -1.0)
        b = np.where(np.mod(freq * 1.006 * t, 1.0) < 0.5, 1.0, -1.0)
        return 0.5 * (a + b)
    if wave == "choir":
        return 0.65 * np.sin(2.0 * np.pi * freq * t + 0.25 * np.sin(2.0 * np.pi * 4.8 * t)) + 0.35 * np.sin(4.0 * np.pi * freq * t)
    return np.sin(2.0 * np.pi * freq * t)


def _envelope(wave, n, rate):
    t = np.arange(n, dtype=np.float64) / float(rate)
    if wave == "marimba":
        return np.minimum(1.0, t / 0.002)
    a, d, s, r = 0.004, 0.035, 0.72, 0.018
    if wave in ("strings", "choir"):
        a, d, s, r = 0.03, 0.05, 0.85, 0.03
    elif wave in ("fm", "accordion"):
        a = 0.003
    env = np.ones(n, dtype=np.float64)
    na = min(max(1, int(a * rate)), n)
    env[:na] = np.linspace(0.0, 1.0, na, endpoint=False)
    nd = max(1, int(d * rate))
    if n > na:
        k = min(nd, n - na)
        env[na:na + k] = 1.0 - (1.0 - s) * (np.arange(k, dtype=np.float64) / float(nd))
        env[na + k:] = s
    nr = max(1, int(r * rate))
    if n > nr:
        env[-nr:] *= np.linspace(1.0, 0.0, nr)
    return env


def _render_voice_sample(wave, pitch, dur, vel01, rate):
    n = max(1, int(round(dur * rate)))
    sig = _osc(wave, _midi_hz(pitch), n, rate) * _envelope(wave, n, rate)
    return sig * (vel01 * 0.9 + 0.1 * vel01)


def _render_drum(inst, dur, vel01, rate, tone=None, offset=0):
    if inst == "kick":
        n = max(1, int(0.17 * rate))
        t = np.arange(n) / float(rate)
        f = 46.0 + 130.0 * np.exp(-t * 32.0)
        sig = np.sin(2.0 * np.pi * np.cumsum(f) / rate) * np.exp(-t * 15.0)
    elif inst == "snare":
        n = max(1, int(0.16 * rate))
        t = np.arange(n) / float(rate)
        sig = 0.85 * _noise(n, offset) * np.exp(-t * 22.0) + 0.35 * np.sin(2.0 * np.pi * 185.0 * t) * np.exp(-t * 28.0)
    elif inst == "hat":
        n = max(1, int(0.055 * rate))
        t = np.arange(n) / float(rate)
        noise = _noise(n, offset)
        sig = 0.95 * np.diff(noise, prepend=0.0) * np.exp(-t * 75.0)
    elif inst == "crash":
        n = max(1, int(min(0.6, max(0.25, dur)) * rate))
        t = np.arange(n) / float(rate)
        sig = 0.8 * _noise(n, offset) * np.exp(-t * 7.0)
    elif inst == "grater":
        n = max(1, int(max(0.1, min(0.3, dur)) * rate))
        t = np.arange(n) / float(rate)
        sig = 0.8 * _noise(n, offset) * (0.55 + 0.45 * np.sin(2.0 * np.pi * 42.0 * t)) * np.exp(-t * 12.0)
    elif inst == "tom":
        n = max(1, int(0.2 * rate))
        t = np.arange(n) / float(rate)
        f0 = 95.0 + 45.0 * (tone if tone is not None else 0.5)
        f = f0 * (0.72 + 0.5 * np.exp(-t * 22.0))
        sig = np.sin(2.0 * np.pi * np.cumsum(f) / rate) * np.exp(-t * 13.0) + 0.15 * _noise(n, offset) * np.exp(-t * 40.0)
    elif inst == "bongo":
        n = max(1, int(0.1 * rate))
        t = np.arange(n) / float(rate)
        f0 = 330.0 * (0.85 + 0.3 * (tone if tone is not None else 0.5))
        sig = 0.6 * np.sin(2.0 * np.pi * f0 * t) * np.exp(-t * 28.0) + 0.4 * np.sin(2.0 * np.pi * f0 * 1.62 * t) * np.exp(-t * 40.0)
    elif inst == "cowbell":
        n = max(1, int(0.13 * rate))
        t = np.arange(n) / float(rate)
        a = np.where(np.mod(540.0 * t, 1.0) < 0.5, 1.0, -1.0)
        b = np.where(np.mod(800.0 * t, 1.0) < 0.5, 1.0, -1.0)
        sig = 0.5 * (a + b) * np.exp(-t * 14.0)
    else:
        n = max(1, int(0.05 * rate))
        sig = _noise(n, offset) * np.exp(-np.arange(n) / float(rate) * 40.0)
    return sig * vel01


def _event_list_with_mode(roles, source, mode):
    events = [dict(e) for e in roles["lines"].get(source, [])]
    grid = roles["grid"]
    if source == "drums":
        if mode == "hand_drums":
            return [e for e in events if e["instrument"] in ("bongo", "cowbell")]
        if mode == "noise_drums":
            return [e for e in events if e["instrument"] not in ("bongo", "cowbell")]
        return events
    if mode is None:
        return events
    if mode == "late_double":
        for e in events:
            e["start"] = e["start"] + 2.0 * grid
        return events
    if mode == "octave_down":
        for e in events:
            e["pitch"] = max(24, e["pitch"] - 12)
        # keep the second copy audible but not louder than the lead
        return events
    if mode == "short":
        for e in events:
            e["dur"] = max(0.04, e["dur"] * 0.55)
        return events
    if mode == "gallop":
        out = []
        for e in events:
            start, dur = e["start"], e["dur"]
            t = start
            k = 0
            while t < start + dur - 1e-9 and k < 64:
                left = start + dur - t
                if (k % 4) < 2:
                    step = min(grid, left)
                else:
                    step = min(2.0 * grid, left)
                n = dict(e)
                n["start"] = t
                n["dur"] = max(0.03, step * 0.85)
                n["vel"] = max(1, e["vel"] if k % 4 != 2 else max(1, e["vel"] - 2))
                out.append(n)
                t += step
                k += 1
        return out
    if mode == "octave_jump":
        out = []
        for e in events:
            start, dur = e["start"], e["dur"]
            t = start
            k = 0
            while t < start + dur - 1e-9 and k < 64:
                left = start + dur - t
                step = min(2.0 * grid, left)
                p = e["pitch"] + (12 if k % 2 else 0)
                if p > 60:
                    p -= 12
                n = dict(e)
                n["start"] = t
                n["dur"] = max(0.03, step * 0.9)
                n["pitch"] = p
                out.append(n)
                t += step
                k += 1
        return out
    if mode == "arp":
        groups = {}
        order = []
        for e in events:
            key = round(e["start"], 6)
            if key not in groups:
                groups[key] = []
                order.append(key)
            groups[key].append(e)
        out = []
        tick = grid / 4.0
        for key in sorted(order):
            grp = groups[key]
            pitches = sorted({int(e["pitch"]) for e in grp})
            if len(pitches) < 2:
                out.extend(grp)
                continue
            start = min(e["start"] for e in grp)
            end = max(e["start"] + e["dur"] for e in grp)
            vel = grp[0]["vel"]
            k = 0
            t = start
            while t < end - 1e-9 and k < 4096:
                n = dict(grp[0])
                n["start"] = t
                n["dur"] = max(0.02, min(tick, end - t) * 0.9)
                n["pitch"] = pitches[k % len(pitches)]
                n["vel"] = vel
                n["instrument"] = "organ"
                out.append(n)
                t += tick
                k += 1
        return out
    return events


def build_plans(style, doc, lead=None):
    """Return [{"name", "role", "wave", "level", "pan", "events"}] for a style."""
    roles = build_roles(doc, lead=lead)
    plans = []
    for (name, source, wave, level, pan, mode) in STYLE_PLANS[style]:
        events = _event_list_with_mode(roles, source, mode)
        plans.append(
            {
                "name": name,
                "role": source,
                "wave": wave,
                "level": level,
                "pan": pan,
                "events": events,
            }
        )
    return plans, roles


def render_style(style, doc, out_dir, seconds=None):
    """Write styles/STYLE.wav and patterns/STYLE.txt. Return hashes."""
    if style not in STYLES:
        raise EngineError(f"unknown style: {style}")
    out = Path(out_dir)
    info = STYLE_INFO[style]
    rate = info["rate"]
    if seconds is None:
        seconds = song_seconds(doc, default=1.0)
    seconds = max(MIN_SECONDS, float(seconds))
    plans, roles = build_plans(style, doc)
    n = int(round(seconds * rate))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    note_counter = 0
    for plan in plans:
        wave = plan["wave"]
        level = plan["level"]
        pan = plan["pan"]
        gl = level * math.sqrt(max(0.0, 0.5 * (1.0 - pan)))
        gr = level * math.sqrt(max(0.0, 0.5 * (1.0 + pan)))
        for ev in plan["events"]:
            s = int(round(ev["start"] * rate))
            if s >= n:
                continue
            vel01 = ev["vel"] / 15.0
            if wave == "drums":
                note_counter += 1
                sig = _render_drum(ev["instrument"], ev["dur"], vel01, rate, tone=ev.get("tone"), offset=note_counter * 977)
            else:
                note_counter += 1
                if ev.get("pitch") is None:
                    continue
                sig = _render_voice_sample(wave, ev["pitch"], ev["dur"], vel01, rate)
            e = min(n, s + len(sig))
            if e <= s:
                continue
            seg = sig[:e - s]
            left[s:e] += seg * gl
            right[s:e] += seg * gr
    if info["channels"] == 1:
        mix = (left + right) * 0.7071
        peak = float(np.max(np.abs(mix))) if n else 0.0
        if peak > 0.0:
            mix = mix * (0.85 / peak)
        samples = mix
    else:
        both = np.stack([left, right], axis=1)
        peak = float(np.max(np.abs(both))) if n else 0.0
        if peak > 0.0:
            both = both * (0.85 / peak)
        samples = both
    wav_path = out / "styles" / f"{style}.wav"
    write_wav(wav_path, samples, rate)
    pat_path = out / "patterns" / f"{style}.txt"
    write_text(pat_path, tracker_pattern(style, roles, plans))
    return {
        f"styles/{style}.wav": sha256_file(wav_path),
        f"patterns/{style}.txt": sha256_file(pat_path),
    }


def _note_name(midi):
    names = ("C-", "C#", "D-", "D#", "E-", "F-", "F#", "G-", "G#", "A-", "A#", "B-")
    m = max(0, min(127, int(midi)))
    return f"{names[m % 12]}{m // 12 - 1}"


def tracker_pattern(style, roles, plans=None):
    """FamiTracker-like text rows for the style's planned voices."""
    bpm = roles["bpm"]
    grid = roles["grid"]
    if plans is None:
        plans, _roles = build_plans(style, {"bpm": bpm, "parts": _roles_to_parts(roles)})
    rows_by_voice = []
    max_row = 0
    for plan in plans:
        rows = {}
        for ev in plan["events"]:
            row = int(round(ev["start"] / grid))
            if row > MAX_STYLE_ROWS - 1:
                continue
            if row not in rows:
                pitch = ev.get("pitch")
                if pitch is None:
                    pitch = DRUM_PITCH.get(ev["instrument"], 50)
                rows[row] = (pitch, ev["instrument"], ev["vel"])
                max_row = max(max_row, row)
        rows_by_voice.append((plan["name"], rows))
    total_rows = max(16, int(math.ceil((max_row + 1) / 16.0)) * 16)
    total_rows = min(total_rows, MAX_STYLE_ROWS)
    lines = [
        "; music arrangement engine tracker pattern (tier 0 rebuild)",
        f"; style: {style} ({STYLE_INFO[style]['about']})",
        f"; tempo: {bpm:g} bpm, row = sixteenth (six = {grid:.6f} s), rows: {total_rows}",
        "; notes: 1 = C-0 .. 127 = G-9; column: note instrument volume(hex)",
    ]
    lines.append("PATTERN 00")
    header = "ROW | " + " | ".join(name.ljust(11) for name, _ in rows_by_voice)
    lines.append(header)
    lines.append("----+" + "+".join("-" * 12 for _ in rows_by_voice))
    for row in range(total_rows):
        cells = []
        for _name, rows in rows_by_voice:
            hit = rows.get(row)
            if hit is None:
                cells.append("--- .. .".ljust(11))
            else:
                pitch, inst, vel = hit
                cell = f"{_note_name(pitch)} {INSTRUMENT_NO[inst]:02X} {min(15, max(1, int(vel))):X}"
                cells.append(cell.ljust(11))
        lines.append(f"{row:02d}  | " + " | ".join(cells))
    return "\n".join(lines) + "\n"


def _roles_to_parts(roles):
    """Rebuild a minimal note document from roles (used only for patterns)."""
    parts = {}
    for source, events in roles["lines"].items():
        for e in events:
            inst = e["instrument"]
            parts.setdefault(inst, []).append(
                {
                    "start": e["start"],
                    "dur": e["dur"],
                    "pitch": e["pitch"],
                    "vel": e["vel"] / 15.0,
                    "tone": e.get("tone"),
                }
            )
    out = []
    for inst in INSTRUMENTS:
        if inst in parts:
            out.append({"instrument": inst, "notes": parts[inst]})
    return out


# ---------------------------------------------------------------------------
# Manifest, check, full run, stages


def code_sha256():
    pkg = Path(__file__).resolve().parent
    rows = []
    for p in sorted(pkg.glob("*.py")):
        if p.name.startswith("test_"):
            continue
        rel = p.relative_to(pkg.parent).as_posix()
        rows.append(f"{rel} {sha256_file(p)}\n")
    return sha256_bytes("".join(sorted(rows)).encode("utf-8"))


def parse_styles(text):
    if text is None:
        return list(STYLES)
    raw = [t.strip() for t in str(text).split(",") if t.strip()]
    if not raw:
        raise EngineError("no styles named")
    if any(t == "all" for t in raw):
        return list(STYLES)
    out = []
    for name in raw:
        if name not in STYLES:
            raise EngineError(f"unknown style: {name}")
        if name not in out:
            out.append(name)
    return out


def _read_answers(path):
    try:
        obj = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as exc:
        raise EngineError(f"--answers file cannot be read as JSON: {exc}")
    if not isinstance(obj, dict):
        raise EngineError("--answers file must hold a JSON object")
    return obj


def check_folder(folder):
    """Return the output names that are missing or different (given: skipped)."""
    folder = Path(folder)
    manifest_path = folder / "manifest.json"
    if not manifest_path.exists():
        return ["manifest.json"]
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:
        return ["manifest.json"]
    bad = []
    seen = set()
    for stage in manifest.get("stages", []):
        for name, digest in stage.get("outputs", {}).items():
            if name.startswith("given:") or name.startswith("engine:"):
                continue
            path = folder / name
            ok = path.exists() and sha256_file(path) == digest
            if not ok and name not in seen:
                seen.add(name)
                bad.append(name)
    answers_sha = manifest.get("answers_sha256")
    if answers_sha:
        apath = folder / "answers.json"
        if (not apath.exists() or sha256_file(apath) != answers_sha) and "answers.json" not in seen:
            bad.append("answers.json")
    return bad


def _stage(command, seed, inputs, outputs):
    return {
        "stage": command.split("--only ")[1].split(" --")[0] if "--only " in command else "",
        "command": command,
        "seed": seed,
        "inputs": inputs,
        "outputs": outputs,
        "choices": [],
        "answers": None,
    }


def _manifest_command(given_name, styles, seed):
    styles_arg = "all" if list(styles) == list(STYLES) else ",".join(styles)
    return f"python -m engines.music {given_name} --out . --tier 0 --seed {seed} --styles {styles_arg}"


def _validate_given(given, out):
    given = Path(given)
    if not given.exists():
        raise EngineError(f"no such input: {given}")
    if given.suffix.lower() != ".wav":
        raise EngineError("input must be a .wav file (turn other files into .wav with ffmpeg first)")
    if given.name.lower() in RESERVED_NAMES:
        raise EngineError(f"the input is one of the files the run writes: {given.name}")
    try:
        if given.resolve() == (Path(out) / given.name).resolve():
            raise EngineError(f"the input is the file the run would write: {given.name}")
    except OSError:
        pass
    return given


def run_full(given, out_dir, tier, seed, styles, answers_path, jobs):
    if tier != 0:
        raise TierUnavailable(f"tier {tier} is not available in this tier 0 rebuild; run with --tier 0")
    if answers_path:
        if tier == 0:
            raise EngineError("--answers belongs to tier 1 to 3 runs; tier 0 asks nothing")
    if jobs is None or jobs < 1:
        raise EngineError("--jobs must be 1 or more")
    out = Path(out_dir)
    given = _validate_given(given, out)
    if not styles:
        raise EngineError("no styles named")
    samples, rate = read_wav(given)
    prepared = prepare_audio(samples, rate)
    seconds = len(prepared) / float(PREPARED_RATE)
    given_sha = sha256_file(given)

    out.mkdir(parents=True, exist_ok=True)
    old_manifest = out / "manifest.json"
    if old_manifest.exists():
        old_manifest.unlink()

    stages = []
    # prepare
    prepared_path = out / "prepared.wav"
    write_wav(prepared_path, prepared, PREPARED_RATE)
    prep_sha = sha256_file(prepared_path)
    # Listen to the int16 bytes that were written, so that redoing the listen
    # stage from prepared.wav gives exactly the same notes (book: same bytes).
    prepared = load_prepared(prepared_path)
    seconds = len(prepared) / float(PREPARED_RATE)
    stages.append(
        {
            "stage": "prepare",
            "command": f"python -m engines.music {given.name} --out . --only prepare --tier 0 --seed {seed}",
            "seed": seed,
            "inputs": {f"given:{given.name}": given_sha},
            "outputs": {"prepared.wav": prep_sha},
            "choices": [],
            "answers": None,
        }
    )
    # listen
    heard, provenance = listen(prepared, PREPARED_RATE)
    write_json(out / "heard.json", heard)
    write_json(out / "provenance.json", provenance)
    heard_sha = sha256_file(out / "heard.json")
    prov_sha = sha256_file(out / "provenance.json")
    stages.append(
        {
            "stage": "listen",
            "command": f"python -m engines.music prepared.wav --out . --only listen --tier 0 --seed {seed}",
            "seed": seed,
            "inputs": {"prepared.wav": prep_sha},
            "outputs": {"heard.json": heard_sha, "provenance.json": prov_sha},
            "choices": [],
            "answers": None,
        }
    )
    # tempo
    notes_doc = pick_tempo(heard)
    write_json(out / "notes.json", notes_doc)
    notes_sha = sha256_file(out / "notes.json")
    stages.append(
        {
            "stage": "tempo",
            "command": f"python -m engines.music heard.json --out . --only tempo --tier 0 --seed {seed}",
            "seed": seed,
            "inputs": {"heard.json": heard_sha},
            "outputs": {"notes.json": notes_sha},
            "choices": [],
            "answers": None,
        }
    )
    # render each style
    for style in styles:
        outs = render_style(style, notes_doc, out, seconds=seconds)
        stages.append(
            {
                "stage": f"render:{style}",
                "command": f"python -m engines.music notes.json --out . --only render:{style} --tier 0 --seed {seed}",
                "seed": seed,
                "inputs": {"notes.json": notes_sha},
                "outputs": outs,
                "choices": [],
                "answers": None,
            }
        )
    # answers, manifest
    write_json(out / "answers.json", {})
    answers_sha = sha256_file(out / "answers.json")
    manifest = {
        "engine": ENGINE,
        "format": FORMAT_VERSION,
        "tier": 0,
        "seed": seed,
        "command": _manifest_command(given.name, styles, seed),
        "how_to_redo": (
            "cd DIR; run the top command with the input file beside the outputs, or "
            "run each stage's command from DIR with PYTHONPATH pointing at the folder that holds engines/"
        ),
        "randomness": "none: fixed noise seeds keyed by note index; --seed is only written down",
        "tools": {"python": platform.python_version(), "numpy": np.__version__},
        "code_sha256": code_sha256(),
        "stages": stages,
        "choices": [],
        "answers_file": "answers.json",
        "answers_sha256": answers_sha,
    }
    write_json(out / "manifest.json", manifest)
    for st in stages:
        names = " ".join(st["outputs"].keys())
        print(f"[{st['stage']}] {names}")
    print(f"done: {out / 'manifest.json'}")
    return manifest


def run_stage(only, given, out_dir, tier, seed, styles, answers_path, jobs):
    if tier != 0:
        raise TierUnavailable(f"tier {tier} is not available in this tier 0 rebuild; run with --tier 0")
    if answers_path:
        raise EngineError("--answers belongs to tier 1 to 3 runs; tier 0 asks nothing")
    out = Path(out_dir)
    if only == "prepare":
        given = _validate_given(given, out)
        samples, rate = read_wav(given)
        prepared = prepare_audio(samples, rate)
        out.mkdir(parents=True, exist_ok=True)
        write_wav(out / "prepared.wav", prepared, PREPARED_RATE)
        print(f"[prepare] prepared.wav {sha256_file(out / 'prepared.wav')}")
        return
    if only == "listen":
        prepared = load_prepared(out / "prepared.wav")
        heard, provenance = listen(prepared, PREPARED_RATE)
        write_json(out / "heard.json", heard)
        write_json(out / "provenance.json", provenance)
        print(f"[listen] heard.json provenance.json")
        n = sum(len(p["notes"]) for p in heard["parts"])
        print(f"listen: {n} notes, bpm {heard['bpm']}")
        return
    if only == "tempo":
        heard = json.loads((out / "heard.json").read_text(encoding="utf-8"))
        notes = pick_tempo(heard)
        write_json(out / "notes.json", notes)
        print(f"[tempo] notes.json bpm {notes['bpm']}")
        return
    if only.startswith("render:"):
        style = only.split(":", 1)[1]
        if style not in styles:
            raise EngineError(f"unknown style: {style}")
        notes = json.loads((out / "notes.json").read_text(encoding="utf-8"))
        prepared = load_prepared(out / "prepared.wav")
        seconds = len(prepared) / float(PREPARED_RATE)
        outs = render_style(style, notes, out, seconds=seconds)
        print(f"[render:{style}] " + " ".join(outs.keys()))
        return
    raise EngineError(f"unknown stage: {only}")


# ---------------------------------------------------------------------------
# A short generated band song (demo and tests)


def make_band_song(path, bpm=132.0, seed=0):
    """Write a short song made by our own synthetic band (about 3.6 s)."""
    _ = seed  # only here so tests can vary the call without changing the tune
    beat = 60.0 / float(bpm)
    grid = beat / 4.0
    seconds = 8.0 * beat
    rate = 44100
    n = int(round(seconds * rate))
    mix = np.zeros(n, dtype=np.float64)

    def add(wave, pitch, start, dur, vel, level=1.0):
        sig = _render_voice_sample(wave, pitch, dur, vel, rate) * level * 0.5
        s = int(round(start * rate))
        e = min(n, s + len(sig))
        if e > s:
            mix[s:e] += sig[:e - s]

    lead = [76, 79, 81, 79, 76, 72, 74, 76, 77, 81, 83, 81, 79, 76, 74, 72]
    for i, p in enumerate(lead):
        add("marimba", p, i * 2 * grid, 2 * grid * 0.9, 0.9, 0.85)
    bassline = [36, 36, 43, 43, 45, 45, 41, 41]
    for i, p in enumerate(bassline):
        add("triangle", p, i * 4 * grid, 4 * grid * 0.9, 0.9, 0.75)
    bars = [(0, (60, 64, 67)), (8, (55, 59, 62)), (16, (57, 60, 64)), (24, (53, 57, 60))]
    for step, trio in bars:
        for p in trio:
            add("pulse50", p, step * grid, 8 * grid * 0.95, 0.55, 0.30)

    drum_events = []
    for b in range(8):
        drum_events.append(("kick", b * beat, 0.9, 0.0))
        if b % 2 == 1:
            drum_events.append(("snare", b * beat, 0.9, 0.0))
    for k in range(16):
        drum_events.append(("hat", k * (beat / 2.0), 0.55 if k % 2 else 0.7, 0.0))
    drum_events.append(("crash", 0.0, 0.9, 0.0))
    drum_events.append(("grater", 4.0 * beat, 0.8, 0.0))
    for j, (inst, start, vel, tone) in enumerate(drum_events):
        sig = _render_drum(inst, 0.15, vel, rate, tone=tone, offset=j * 977) * 0.42
        s = int(round(start * rate))
        e = min(n, s + len(sig))
        if e > s:
            mix[s:e] += sig[:e - s]

    peak = float(np.max(np.abs(mix)))
    if peak > 0.92:
        mix = mix * (0.92 / peak)
    write_wav(path, mix, rate)
    return float(seconds)


# ---------------------------------------------------------------------------
# Command line


def build_parser():
    ap = argparse.ArgumentParser(
        prog="python -m engines.music",
        description=(
            "One sound file in. Out come the notes that were heard, where each note "
            "came from, and the song in 13 chiptune styles. Tier 0, offline."
        ),
    )
    ap.add_argument("input", nargs="?", help="a .wav sound file")
    ap.add_argument("--out", dest="out", help="the folder to write (needed)")
    ap.add_argument("--tier", type=int, default=0, help="cost tier: 0 is free here (default 0)")
    ap.add_argument("--seed", type=int, default=0, help="written into the manifest; changes no sound")
    ap.add_argument("--answers", dest="answers", default=None, help="answers.json from a tier 1 to 3 run")
    ap.add_argument("--styles", default="all", help="a,b or all (default all)")
    ap.add_argument("--jobs", type=int, default=1, help="how many styles rendered at once; changes no file")
    ap.add_argument("--only", default=None,
                    help="redo one stage: prepare, listen, tempo, or render:STYLE")
    return ap


def cmd_check(folder):
    bad = check_folder(folder)
    if not bad:
        print("every file matches the manifest")
        return 0
    for name in bad:
        print(name)
    return 1


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] == "check":
        if len(argv) != 2:
            print("usage: python -m engines.music check DIR", file=sys.stderr)
            return 2
        return cmd_check(argv[1])
    if argv and argv[0] == "stages":
        if len(argv) == 3 and argv[1] == "check":
            return cmd_check(argv[2])
        print("usage: python -m engines.music stages check DIR", file=sys.stderr)
        return 2
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.input:
        parser.error("the input .wav file is needed")
    if not args.out:
        parser.error("--out DIR is needed")
    try:
        styles = parse_styles(args.styles)
        if args.answers:
            _read_answers(args.answers)  # unreadable files stop before the run
        if args.only:
            run_stage(args.only, args.input, args.out, args.tier, args.seed, styles, args.answers, args.jobs)
        else:
            run_full(args.input, args.out, args.tier, args.seed, styles, args.answers, args.jobs)
    except TierUnavailable as exc:
        print(f"tier unavailable: {exc}", file=sys.stderr)
        return 2
    except EngineError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
