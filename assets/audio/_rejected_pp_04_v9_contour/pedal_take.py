"""pedal_take.py: build PP-04 fight take F by moving the answer tail into the pedal window.

Card t_5b93b0cc (AUTO-MUSIC-NEXT, musician lane), 2026-11-13.

Reads assets/audio/pp_04_fight_baroque_v8/pp_04_fight_baroque_v8.mid (the arranged
score take E ships) and writes a NEW file, pp_04_fight_baroque_v9.mid, in which the
three statements whose answer tail drops to G#4/A4 (68/69) end inside the leitmotif's
own five semitone window instead (E5 to B4 = 76 to 71). The leitmotif's five pitches
76 74 72 71 71 are byte for byte untouched; only the two tail notes of statements 1, 2
and 4 move, and statement 3 keeps a different, in window tail so the variation on the
third return survives.

Byte level patch, no re-serialisation: only note pitch bytes change, so every delta,
length and running status byte stays as the file wrote it. Usage: pedal_take.py OUT.mid
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(r"D:\AI Agent Automations\Shared\projects\primordial-paradox")
SRC = ROOT / "assets" / "audio" / "pp_04_fight_baroque_v8" / "pp_04_fight_baroque_v8.mid"
MELODY_TRACK = "pulse 1"

# (absolute tick, old pitch, new pitch) for the three tails that leave the window.
# Statement tails sit at these ticks in the 16 bar score; statement 3 already reads pedal.
TAILS = [
    (3360, 68, 71), (3600, 69, 72),        # statement 1, bars 1-2
    (11040, 68, 71), (11280, 69, 72),      # statement 2, bars 5-6
    (26400, 68, 71), (26640, 69, 72),      # statement 4, bars 13-14
]


def read_varlen(data: bytearray, pos: int):
    val = 0
    while True:
        b = data[pos]
        pos += 1
        val = (val << 7) | (b & 0x7F)
        if not b & 0x80:
            return val, pos


def track_chunks(data: bytearray):
    """Yield (name, start_of_chunk_data, end) for each MTrk chunk."""
    pos = 0
    assert data[0:4] == b"MThd", "not a MIDI file"
    hlen = struct.unpack(">I", data[4:8])[0]
    pos = 8 + hlen
    while pos + 8 <= len(data):
        cid = bytes(data[pos:pos + 4])
        clen = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        body = pos + 8
        if cid == b"MTrk":
            yield body, body + clen
        pos = body + clen


def track_name(data: bytearray, start: int, end: int):
    pos, running, tick = start, None, 0
    while pos < end:
        delta, pos = read_varlen(data, pos)
        tick += delta
        if data[pos] == 0xFF:
            meta = data[pos + 1]
            ln, q = read_varlen(data, pos + 2)
            if meta == 0x03:
                return bytes(data[q:q + ln]).decode("latin-1")
            pos = q + ln
            if meta == 0x2F:
                return None
            continue
        status = data[pos]
        if status & 0x80:
            pos += 1
            if status < 0xF0:
                running = status
        else:
            status = running
        kind = status & 0xF0
        if kind in (0xC0, 0xD0):
            pos += 1
        else:
            pos += 2
    return None


def patch(path_in: Path, path_out: Path, tails):
    data = bytearray(path_in.read_bytes())
    patched = []
    for start, end in track_chunks(data):
        if track_name(data, start, end) != MELODY_TRACK:
            continue
        pos, running, tick = start, None, 0
        while pos < end:
            delta, pos = read_varlen(data, pos)
            tick += delta
            if data[pos] == 0xFF:
                meta = data[pos + 1]
                ln, q = read_varlen(data, pos + 2)
                pos = q + ln
                if meta == 0x2F:
                    break
                continue
            status = data[pos]
            if status & 0x80:
                pos += 1
                if status < 0xF0:
                    running = status
            else:
                status = running
            kind = status & 0xF0
            if kind in (0xC0, 0xD0):
                pos += 1
                continue
            pitch_off = pos
            pitch = data[pitch_off]
            vel = data[pitch_off + 1]
            pos += 2
            if kind in (0x80, 0x90) and vel > 0:
                for t, old, new in tails:
                    if tick == t and pitch == old:
                        data[pitch_off] = new
                        patched.append((t, old, new))
    missing = [t for t in tails if t[0] not in [p[0] for p in patched]]
    path_out.write_bytes(bytes(data))
    return patched, missing


def main(argv=None):
    argv = argv or sys.argv[1:]
    out = Path(argv[0]) if argv else Path("pp_04_fight_baroque_v9.mid")
    patched, missing = patch(SRC, out, TAILS)
    print("source", SRC)
    print("wrote", out, out.stat().st_size, "bytes")
    print("patched", len(patched), "note(s):", patched)
    print("missing", missing)
    return 0 if not missing and len(patched) == len(TAILS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
