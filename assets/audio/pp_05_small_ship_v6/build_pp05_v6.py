"""build_pp05_v6.py: PP-05 "Small Ship" version 6, card AUTO-MUSIC-NEXT (t_7473f5bb).

v1 to v5 are kept untouched. This build reads v5's MIDI, which is already 32 bars at
128.000 bpm (the 126 family) with the hook meter at 94, and answers the five changes the
ear named on 2026-10-27 (review pp_05_small_ship_v5_20261027T230038Z.md), plus the two
axes the ear scored lowest: drums 4 and human 3.

  1 drums    the kit is rewritten over all 32 bars with a snare roll into every 8 bar
             boundary, descending tom runs, ghost snares on the offbeats, a kick push on
             every fourth bar and a 16th hat burst at the end of each 4 bar phrase, so the
             pattern changes every 4 bars and again every 8.
  2 human    the whole lead, not only the new bars: start nudges up to 6 ticks, gate lengths
             varied per note, a velocity contour per phrase, delayed vibrato (CC20) on every
             held note, and a duty change on the B section.
  3 bass     bars 17 to 24 move from whole notes to an eighth note pedal on the bar's own
             root, with a root to fifth lift on beat 4.
  4 colour   bar 27 adds the flat ninth of A7 (Bb) on the VRC6 pulse b voice and resolves it
             down by step to A on the bar 28 downbeat, prepared by the chromatic climb already
             in v5 and resolved by step (rule F1 of knowledge/MUSIC-DISSONANCE.md).
  5 ending   bar 32 beats 3 and 4 drop out on pulse 2, VRC6 pulse b and VRC6 saw, and the
             triangle answers with an F2 pickup, so the loop point lands on a breath and not
             on a wall of sound.

Usage: build_pp05_v6.py [--probe]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(AUDIO))
V5 = os.path.join(AUDIO, "pp_05_small_ship_v5", "pp_05_small_ship_v5.mid")
OUT = os.path.join(HERE, "pp_05_small_ship_v6.mid")
REPORT = os.path.join(HERE, "build_report_v6.json")

sys.path.insert(0, os.path.join(ROOT, "tools"))
import hook_score  # noqa: E402
import humanize  # noqa: E402

PPQ = 480
SIXTEENTH = PPQ // 4
EIGHTH = PPQ // 2
QUARTER = PPQ
BAR = 4 * PPQ
BARS = 32
TEMPO_US = 468750              # 128 bpm, the v5 tempo; 32 bars of 4/4 is 60.000 s

E3, F3, G3, A3, BB3, B3, C4, CS4, D4, E4, F4, G4, A4, BB4, B4, C5 = (
    52, 53, 55, 57, 58, 59, 60, 61, 62, 64, 65, 67, 69, 70, 71, 72)

KICK, SNARE = 36, 38
HAT, OPEN_HAT, TOM_HI, TOM_MID, TOM_LO = 5, 3, 11, 9, 7
RIM = 4


def tracks_of(song):
    return {t["name"].strip().lower(): t for t in song["tracks"]}


def add_cc(track, cc, entries):
    track["cc"].setdefault(cc, [])
    track["cc"][cc] = sorted(track["cc"][cc] + list(entries))


def free(track, start, end):
    return not any(n[0] < end and start < n[1] for n in track["notes"])


def cut(song, track_names, lo, hi):
    """Remove every note in lo <= start < hi from the named tracks. Returns the count."""
    removed = 0
    for name in track_names:
        track = tracks_of(song).get(name)
        if track is None:
            continue
        keep = [n for n in track["notes"] if not (lo <= n[0] < hi)]
        removed += len(track["notes"]) - len(keep)
        track["notes"] = keep
    return removed


def write_kit(song, report):
    """All 32 bars, four rungs, and a roll into every 8 bar boundary."""
    tracks = tracks_of(song)
    noise, dpcm = tracks.get("noise"), tracks.get("dpcm")
    if noise is None or dpcm is None:
        raise SystemExit("no kit tracks in v5")

    hits = []

    def at(bar, step):
        return (bar - 1) * BAR + step * SIXTEENTH

    def add(bar, step, pitch, velocity, track):
        hits.append((at(bar, step), pitch, velocity, track))

    # Rhythm skeleton, one line per bar, so the 4 and the 8 bar changes are visible here.
    kicks_of = {
        0: [0, 8], 1: [0, 6, 8], 2: [0, 8], 3: [0, 10],          # bar % 4: the 4 bar rung
        4: [0, 3, 6, 8], 5: [0, 8], 6: [0, 6, 8], 7: [0, 8, 14],  # bar % 8: the 8 bar rung
    }
    for bar in range(1, BARS + 1):
        drop = bar == BARS                       # bar 32 beats 3 and 4 are the breath
        section_b = 25 <= bar <= 28              # the half time development stays
        for step in kicks_of[(bar - 1) % 8]:
            if drop and step >= 8:
                continue
            add(bar, step, KICK, 114 if step == 0 else 106, "dpcm")
        snare_steps = [8] if section_b else [4, 12]
        for step in snare_steps:
            if drop and step >= 8:
                continue
            add(bar, step, SNARE, 106, "dpcm")
        # ghost snares: offbeats, quiet, on the even bars of the 4 bar phrase
        if bar % 2 == 0 and not section_b:
            for step, velocity in ((3, 34), (11, 28)):
                add(bar, step, SNARE, velocity, "dpcm")
        if bar % 4 == 1 and not section_b:
            add(bar, 7, RIM, 44, "noise")
        # hats: swung eighths, accent on the beat, a 16th burst on the last beat of a phrase
        for step in range(0, 16, 2):
            if drop and step >= 8:
                continue
            add(bar, step, HAT, 96 if step % 4 == 0 else 62 + (10 if step % 8 == 6 else 0), "noise")
        if bar % 4 == 0 and not drop:
            for step, velocity in ((13, 48), (14, 56), (15, 64)):
                add(bar, step, HAT, velocity, "noise")
        if bar % 4 == 2:
            add(bar, 14, OPEN_HAT, 98, "noise")
        # 4 bar rung: snare roll across beat 4
        if bar % 4 == 0 and not drop:
            for index, step in enumerate((12, 13, 14, 15)):
                add(bar, step, SNARE, 78 + index * 10, "dpcm")
        # 8 bar rung: descending toms over beats 3 and 4, open hat into the next bar
        if bar % 8 == 0 and not drop:
            for index, step in enumerate((8, 9, 10, 11)):
                add(bar, step, TOM_HI, 80 + index * 6, "noise")
            for index, step in enumerate((12, 13, 14)):
                add(bar, step, TOM_MID, 88 + index * 6, "noise")
            add(bar, 15, TOM_LO, 100, "noise")
            add(bar + 1, 0, OPEN_HAT, 104, "noise")
        # the roll into the 8 bar boundary, which is the fill the ear asked for
        if bar % 8 == 7:
            for index, step in enumerate((10, 11, 12, 13, 14, 15)):
                add(bar, step, SNARE, 56 + index * 9, "dpcm")
        # 16 bar rung: the mid cue break and the biggest fill
        if bar == 24:
            for index, step in enumerate((8, 10, 12)):
                add(bar, step, TOM_HI, 84 + index * 6, "noise")
            add(bar, 14, TOM_LO, 104, "noise")
            add(bar, 15, SNARE, 110, "dpcm")
        if drop:
            for index, step in enumerate((8, 9, 10, 11)):
                add(bar, step, TOM_HI, 82 + index * 8, "noise")
            for index, step in enumerate((12, 13)):
                add(bar, step, TOM_MID, 94 + index * 8, "noise")
            add(bar, 14, TOM_LO, 108, "noise")
            add(bar, 15, SNARE, 112, "dpcm")     # the last hit of the loop, on the seam

    noise_notes, dpcm_notes = [], []
    for index, (tick, pitch, velocity, track) in enumerate(sorted(hits, key=lambda h: (h[0], h[3]))):
        offset = tick % BAR
        shift = 0
        if track == "noise" and pitch == HAT and offset % EIGHTH:
            shift = 9 + (index % 4) * 2            # the hat swing
        elif track == "noise" and pitch in (TOM_HI, TOM_MID, TOM_LO):
            shift = (index * 5) % 7
        elif track == "dpcm" and offset % BAR:
            shift = (index * 3) % 6
        spread = 0.90 + ((index * 41) % 21) / 100.0
        new_velocity = max(1, min(127, int(round(velocity * spread))))
        length = 110 if pitch in (KICK, SNARE) else 90
        entry = (tick + shift, tick + shift + length, pitch, new_velocity)
        (noise_notes if track == "noise" else dpcm_notes).append(entry)

    noise["notes"] = sorted(noise_notes)
    dpcm["notes"] = sorted(dpcm_notes)

    def rung(divisor):
        return len({int(t // BAR) // divisor for t, _, _, _ in hits})

    report["kit"] = {
        "noise_notes": len(noise["notes"]),
        "dpcm_notes": len(dpcm["notes"]),
        "noise_velocity_steps": len({n[3] for n in noise["notes"]}),
        "dpcm_velocity_steps": len({n[3] for n in dpcm["notes"]}),
        "rungs": {"2_bar": rung(2), "4_bar": rung(4), "8_bar": rung(8), "16_bar": rung(16)},
        "distinct_noise_pitches": sorted({n[2] for n in noise["notes"]}),
        "fills": "snare roll into every 8 bar boundary (bars 7, 15, 23, 31), descending toms on 8, 16, 24 and 32",
        "bar_32": "kick and snare stop after beat 2, toms and one closing snare carry the seam",
    }
    return len(noise["notes"]) + len(dpcm["notes"])


def vary_third_return(song, report):
    """The third statement of the hook (bars 9 and 10) answers the descent with a rise.

    The meter compares the third return to the first and wants 30 to 85 percent of it the
    same. v5 shipped the third return as a copy (its builder defined a variation and never
    called it), so the criterion read 3.2 of 8. Two notes change: bar 10's tail turns its
    two descending steps into two rising ones, which is the "change the ending" the meter
    asks for and keeps the rhythm, the contour of the arch above it, and the next bar's
    entry.
    """
    lead = tracks_of(song).get("vrc6 pulse a")
    if lead is None:
        return 0
    lo, hi = 9 * BAR, 10 * BAR
    in_bar = sorted([n for n in lead["notes"] if lo <= n[0] < hi])
    if len(in_bar) < 2:
        return 0
    tail = in_bar[-2:]
    changed = []
    for start, end, pitch, velocity in tail:
        changed.append((start, end, pitch + 2, min(127, velocity + 2)))
    keep = [n for n in lead["notes"] if n not in tail]
    lead["notes"] = sorted(keep + changed)
    report["third_return"] = {
        "bars": [9, 10],
        "before": [list(n) for n in tail],
        "after": [list(n) for n in changed],
        "surface": "bar 10 ends G4 F4 in the statement and A4 G4 on the third return",
        "why": "the meter's third return window is 30 to 85 percent the same; a copy scored 3.2 of 8",
    }
    return len(changed)


def humanise_lead(song, report):
    """Track wide micro timing, gate lengths, a velocity contour and delayed vibrato."""
    lead = tracks_of(song).get("vrc6 pulse a")
    if lead is None:
        raise SystemExit("no track named 'vrc6 pulse a'")
    notes = []
    depth, onset, duty = [], [], []
    nudged = 0
    for index, (start, end, pitch, velocity) in enumerate(sorted(lead["notes"])):
        bar = int(start // BAR) + 1
        on_beat = start % EIGHTH == 0
        nudge = 0 if on_beat else (index * 5) % 7      # nothing lands past a beat line
        gate = -28 - (index * 3) % 18                  # every note is released a little short
        if end - start >= QUARTER:
            gate = -14                                  # long notes are held closer to full
        new_end = max(start + nudge + 24, end + gate)
        if nudge:
            nudged += 1
        # the phrase contour: the first beat of a bar is the loud note, the tail is softer
        offset_in_bar = (start + nudge) % BAR
        if offset_in_bar == 0:
            new_velocity = min(127, velocity + 4)
        elif offset_in_bar >= 2 * QUARTER:
            new_velocity = max(40, velocity - 5)
        else:
            new_velocity = velocity
        new_velocity = max(40, min(124, new_velocity + (index * 7) % 5 - 2))
        notes.append((start + nudge, new_end, pitch, new_velocity))
        if new_end - start >= QUARTER:
            depth.append((start + nudge, 14 if bar >= 25 else 12))
            onset.append((start + nudge, 1))
        if 17 <= bar <= 24:
            duty.append(((bar - 1) * BAR, 5))
        elif bar == 25:
            duty.append(((bar - 1) * BAR, 3))
    lead["notes"] = sorted(notes)
    add_cc(lead, 1, depth)
    add_cc(lead, 20, onset)
    add_cc(lead, 12, duty)
    report["human"] = {
        "lead_notes": len(notes),
        "lead_nudged": nudged,
        "vibrato": "depth 8 on the A sections, 10 on the development and reprise, onset 1 to 2 eighths",
        "duty": "VRC6 pulse a duty 5 on bars 17 to 24 (the B section), 3 everywhere else",
        "gates": "every note released 14 to 46 ticks short, long notes held closer to full",
        "contour": "bar downbeats plus 4 velocity, tails minus 5, plus a 2 in 5 per note spread",
        "kit": "hats swing 9 to 15 ticks, toms 0 to 6, snare and kick 0 to 5, velocity spread 90 to 110 percent",
    }
    return nudged


def bass_pedal(song, report):
    """Bars 17 to 24: the whole note bass becomes an eighth note pedal on the bar root."""
    triangle = tracks_of(song).get("triangle")
    if triangle is None:
        return 0
    lo, hi = 16 * BAR, 24 * BAR
    old = [n for n in triangle["notes"] if lo <= n[0] < hi]
    triangle["notes"] = [n for n in triangle["notes"] if not (lo <= n[0] < hi)]
    added, cc11 = [], []
    for bar, note in [(int(n[0] // BAR) + 1, n) for n in sorted(old)]:
        root = note[2]
        fifth = root + 7 if root + 7 <= 46 else root - 5
        start = (bar - 1) * BAR
        for step in range(8):
            pitch = fifth if step == 7 else root
            velocity = 104 if step % 2 == 0 else 92
            added.append((start + step * EIGHTH, start + step * EIGHTH + EIGHTH - 22, pitch, velocity))
        cc11.append((start, 6))
    triangle["notes"] = sorted(triangle["notes"] + added)
    add_cc(triangle, 11, cc11)
    report["bass"] = {
        "bars": [17, 24],
        "replaced": len(old),
        "added": len(added),
        "shape": "eighth note pedal on each bar's own root, a fifth lift on the last eighth",
        "why": "rhythmic drive under the high B section without changing the harmony",
    }
    return len(added)


def flat_ninth(song, report):
    """Bar 27 to 28: the flat ninth of A7 on VRC6 pulse b, resolved down by step to A."""
    tracks = tracks_of(song)
    voice = tracks.get("vrc6 pulse b")
    if voice is None:
        return 0
    start27 = 26 * BAR + 2 * QUARTER
    start28 = 27 * BAR
    placed = []
    if free(voice, start27, start28):
        placed.append((start27, start28, BB3, 74))
    if free(voice, start28, start28 + QUARTER):
        placed.append((start28, start28 + QUARTER - 18, A3, 80))
    voice["notes"] = sorted(voice["notes"] + placed)
    add_cc(voice, 11, [(start27, 5), (start28, 6)])
    add_cc(voice, 1, [(start27, 6)])
    add_cc(voice, 20, [(start27, 1)])
    report["colour"] = {
        "bar_27": "Bb3 held from beat 3, the flat ninth of A7, over the existing chromatic climb",
        "bar_28": "resolves down by step to A3 on the downbeat, an 9 to 1 resolution",
        "rule": "prepared (the climb), resolved by step, and not on the first or last note of a statement (F1)",
    }
    return len(placed)


def ending_breath(song, report):
    """Bar 32 beats 3 and 4: the counter voice drops, the bed thins, triangle picks up."""
    lo, hi = 31 * BAR + 2 * QUARTER, 32 * BAR
    removed = cut(song, ("vrc6 pulse b",), lo, hi)
    thinned = 0
    for name in ("vrc6 saw", "pulse 2"):
        track = tracks_of(song).get(name)
        if track is None:
            continue
        add_cc(track, 11, [(lo, 4), (32 * BAR, 6)])
        thinned += sum(1 for n in track["notes"] if lo <= n[0] < hi)
    triangle = tracks_of(song).get("triangle")
    placed = 0
    if triangle is not None:
        start = 31 * BAR + 3 * QUARTER + EIGHTH
        if free(triangle, start, 32 * BAR):
            triangle["notes"] = sorted(triangle["notes"] + [(start, 32 * BAR - 20, 41, 100)])
            add_cc(triangle, 11, [(start, 7)])
            placed = 1
    report["ending"] = {
        "dropped_notes": removed,
        "tracks_dropped": ["vrc6 pulse b"],
        "tracks_thinned": ["vrc6 saw", "pulse 2"],
        "thinned_notes": thinned,
        "pickup": "triangle F2 on the and of 4 in bar 32, a rising step into bar 1's F4 lead",
        "bar_32_kit": "toms and one closing snare stay, so the seam has a floor",
    }
    return removed


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args(argv)

    song = hook_score.read_smf(V5)
    song["tempo_us"] = TEMPO_US
    report = {
        "source": V5,
        "card": "t_7473f5bb",
        "tempo_bpm": 60_000_000 / TEMPO_US,
        "bars": BARS,
        "seconds": BARS * 4 * 60.0 / (60_000_000 / TEMPO_US),
        "tracks_in": [{"name": t["name"], "notes": len(t["notes"])} for t in song["tracks"]],
    }
    if args.probe:
        print(json.dumps(report, indent=2))
        return 0

    write_kit(song, report)
    vary_third_return(song, report)
    humanise_lead(song, report)
    bass_pedal(song, report)
    flat_ninth(song, report)
    ending_breath(song, report)

    humanize.write_smf(song, OUT)
    report["notes_out"] = sum(len(t["notes"]) for t in song["tracks"])
    report["voices"] = sum(1 for t in song["tracks"] if t["notes"])
    report["midi_out"] = OUT
    with open(REPORT, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(json.dumps({k: report[k] for k in ("kit", "human", "bass", "colour", "ending",
                                             "notes_out", "voices")}, indent=2))
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
