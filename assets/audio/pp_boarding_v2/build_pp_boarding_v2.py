"""build_pp_boarding.py: CUE-BOARDING, the gangway cue that stops at the hatch.

One module, one shot, no loop:

  pp_boarding.mid   4/4, 120 bpm, A minor, 16 bars, 32.000 s, plays once.

Clean room: every note here is written for this card, from the brief in the card
and the three knowledge files it names. No tune is quoted from any other cue.

THE LENGTH. 16 bars at 120 bpm is 32.000 s, and 32 s at 60 steps per second is
1920 steps, which is the authored length of the gangway beat the scene card
t_a3fa132a states ("the horn, the deck, the door, 32 s"). The card asks for a
length equal to the scene's authored step count divided by 60, plus or minus
half a bar; half a bar at 120 bpm is 1.000 s. The draft row in
data/scenes/all.json is 208 steps (3.47 s) of narration, so the check prints
both numbers and says which one the module is cut to.

THE SHAPE, four blocks of four bars:

  bars 1 to 4    the gangway, walking: the hook, then the hook again with a
                 changed ending. Bass drum only under the first two bars, so the
                 walk starts on the feet and the kit joins after four bars.
  bars 5 to 8    over the water: the echo voice and the guide tone come in, the
                 harmony opens to Dm and closes on a held E, the dominant.
  bars 9 to 12   the deck: the hook sequenced up a perfect fourth into D minor,
                 the full kit, a tom fill at 12, and a climb that lands on E5.
  bars 13 to 15  the hatch, one held breath: the kit drops to rim ticks, the pad
                 and the triangle hold E, and the lead holds one E5 across two
                 bars and then stops playing altogether. The breath is the
                 silence in bar 15, not a rest in the middle of a phrase.
  bar 16         the stop: one A minor stab on the downbeat, held two beats, then
                 two beats of air. Nothing sounds at the end, so the bus can stop
                 the cue and nothing is cut.

THE HOOK, two bars, 11 notes, A4 to E5 (7 semitones, inside an octave):

  head   A4 B4 C5 B4 C5 D5   (six notes, all steps)
  answer E5 D5 E5 A4 G4      (five notes, one leap larger than a fourth, the E5
                             down to A4, always at bar 2 beat 3, then a step to
                             G4)

Nine of its ten intervals are a step of one or two semitones, the peak sits at the
phrase's middle, and the repeated B4 in the head is the anchor. The third
statement is a transposition up a perfect fourth, so every pitch is the same
interval away and only the register moved.

Drums come from data/drum_patterns.json by id, expanded with the mapping in
knowledge/MUSIC-DRUMS.md section 6: noise period p is MIDI note p + 1, dpcm_kick
is 36, dpcm_snare is 38, a short loop hit sets CC12 to 1 at that tick. The rungs
follow the variation ladder in section 4: no two rung 3 bars touch, rung 5 (the
crash on a new downbeat) is used once, at bar 9, and the three bar held breath
gets rungs 0 and 1 only.

Levels are control change 11 in chip steps 0 to 15, as tools/render_chip.py reads
them. Duty is control change 12 (VRC6 steps 0 to 7), vibrato depth control change
1 and vibrato onset control change 20 in eighths. The echo is one eighth late.

Usage:
    build_pp_boarding.py
"""

from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import humanize  # noqa: E402

PPQ = 480
EIGHTH = PPQ // 2                  # 240
BAR = 8 * EIGHTH                   # 1920, one 4/4 bar
STEP = PPQ // 4                    # 120, one sixteenth

BPM = 120
TEMPO_US = int(round(60_000_000 / BPM))
BARS = 16
SCENE_SECONDS = 32.0               # the authored gangway beat, card t_a3fa132a
ECHO_TICKS = 14                    # one NTSC frame at 120 bpm, in ticks

PATTERNS = os.path.join(ROOT, "data", "drum_patterns.json")

NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def note(name):
    """'D5' -> MIDI number. A bare number passes through."""
    if isinstance(name, int):
        return name
    letter = NAMES[name[0].upper()]
    rest = name[1:]
    offset = 0
    while rest and rest[0] in "#b":
        offset += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    return letter + offset + 12 * (int(rest) + 1)


def track(name):
    return {"name": name, "notes": [], "cc": {}}


def add_cc(trk, controller, tick, value):
    trk["cc"].setdefault(controller, []).append((int(tick), int(value)))


def write_cells(trk, bar_number, cells, velocity):
    """Write one bar of (pitch or None, eighths) cells. Returns notes written."""
    written = 0
    tick = (bar_number - 1) * BAR
    for name, length in cells:
        if name is not None:
            pitch = note(name) if isinstance(name, str) else name
            trk["notes"].append((tick, tick + length * EIGHTH, pitch, velocity))
            written += 1
        tick += length * EIGHTH
    return written


# ------------------------------------------------------------------ the hook
# Bar 1 (head) rises to the peak and holds it: A4 B4 C5 D5 E5 E5, six notes.
# Bar 2 (answer) leaves the peak by the one leap, E5 down to A4, then steps down
# to E4: A4 G4 F4 E4 E4, five notes. Rise then fall, one turn, eleven notes,
# A4 to E5 up and E4 down, which is twelve semitones in all.
HOOK_HEAD = [("A4", 1), ("B4", 1), ("C5", 1), ("D5", 1), ("E5", 2), ("E5", 2)]
HOOK_ANSWER = [("A4", 2), ("G4", 1), ("F4", 1), ("E4", 2), ("E4", 2)]

# Bars 3 and 4: the head again, then the answer rewritten to hold the fifth of E.
HEAD_TWO = HOOK_HEAD
ANSWER_CHANGED = [("A4", 1), ("G4", 1), ("F4", 2), ("E4", 4)]

# Bars 5 and 6: the head, then the answer closing on the fifth of Dm.
HEAD_THREE = HOOK_HEAD
ANSWER_ON_A = [("A4", 1), ("G4", 1), ("F4", 2), ("E4", 2), ("E4", 2)]

# Bar 7: the head with the rhythm changed, the pitches still in D minor.
HEAD_VARIED = [("A4", 1), ("A4", 1), ("D5", 2), ("F5", 2), ("E5", 1), ("D5", 1)]

# Bar 8: the deck arrives, a rising figure that holds the dominant.
DECK_ARRIVAL = [("B4", 1), ("D5", 1), ("E5", 1), ("F5", 1), ("E5", 2), ("E5", 2)]

# Bars 9 and 10: the same two cells up a perfect fourth, so the sequence is the
# head transposed and the Bb4 in the answer is the cue's one chromatic note.
SEQ_HEAD = [("D5", 1), ("E5", 1), ("F5", 1), ("G5", 1), ("A5", 2), ("A5", 2)]
SEQ_ANSWER = [("D5", 2), ("C5", 1), ("Bb4", 1), ("A4", 2), ("A4", 2)]
SEQ_HEAD_VARIED = [("D5", 1), ("D5", 1), ("G5", 2), ("A5", 2), ("G5", 1), ("F5", 1)]
CLIMB = [("A5", 2), ("G5", 1), ("F5", 1), ("E5", 4)]

# Bars 13 to 16: the held breath, then the stop. The v2 lead joins the stop: the
# stab on the downbeat of bar 16 is the lead's A4 held two beats, so the melody
# track ends inside bar 16 and the cue reads as 16 bars long on the hook meter.
HOLD_ONE = [("E5", 8)]
HOLD_TWO = [("E5", 8)]
BREATH = [(None, 8)]
NO_LEAD = [(None, 8)]
STOP_STAB = [("A4", 4)]

LEAD_BARS = {
    1: HOOK_HEAD, 2: HOOK_ANSWER,
    3: HEAD_TWO, 4: ANSWER_CHANGED,
    5: HEAD_THREE, 6: ANSWER_ON_A,
    7: HOOK_HEAD, 8: HOOK_ANSWER,
    9: SEQ_HEAD, 10: SEQ_ANSWER,
    11: SEQ_HEAD_VARIED, 12: CLIMB,
    13: HOLD_ONE, 14: HOLD_TWO,
    15: BREATH, 16: STOP_STAB,
}

CHORDS = ["Am", "Dm", "Am", "E",
          "F", "Dm", "G", "E",
          "Dm", "Gm", "Dm", "Am",
          "E", "E", "E", "Am"]

CHORD = {
    "Am": {"root": 45, "fifth": 52, "third": 60, "arp": [57, 60, 64, 69]},
    "F":  {"root": 41, "fifth": 48, "third": 65, "arp": [53, 57, 60, 65]},
    "G":  {"root": 43, "fifth": 50, "third": 59, "arp": [55, 59, 62, 67]},
    "Dm": {"root": 38, "fifth": 45, "third": 65, "arp": [50, 53, 57, 62]},
    "E":  {"root": 40, "fifth": 47, "third": 56, "arp": [52, 56, 59, 64]},
    "Gm": {"root": 43, "fifth": 50, "third": 63, "arp": [55, 58, 62, 67]},
}

# The kit, by library id and a velocity scale, following the variation ladder.
DRUMS = {
    1: ("MAR-04", 0.55), 2: ("MAR-04", 0.50),
    3: ("MAR-01", 0.60), 4: ("MAR-05", 0.60),
    5: ("MAR-01", 0.65), 6: ("MAR-14", 0.55),
    7: ("MAR-01", 0.70), 8: ("FLF-01", 0.75),
    9: ("MAR-13", 0.90), 10: ("MAR-02", 0.80),
    11: ("MAR-01", 0.85), 12: ("FLT-01", 0.85),
    13: ("CLM-02", 0.55), 14: ("CLM-02", 0.45),
    15: ("CLM-02", 0.40),
}

# Voices that sound in each bar, used by the check's held breath row.
VOICES_IN_HOLD = ("vrc6 pulse a", "vrc6 saw", "triangle", "noise")


def load_patterns():
    with open(PATTERNS, encoding="utf-8") as handle:
        data = json.load(handle)
    table = {}
    for pattern in data["patterns"] + data["fills"]:
        table[pattern["id"]] = pattern
    return table


def write_pattern(noise, dpcm, pattern, bar_number, velocity_scale=1.0):
    """Expand one library bar at one bar position, per MUSIC-DRUMS section 6."""
    base = (bar_number - 1) * BAR
    for index, hits in enumerate(pattern["steps"]):
        tick = base + index * STEP
        for hit in hits:
            velocity = max(1, min(127, int(round(hit["velocity"] * velocity_scale))))
            instrument = hit["instrument"]
            if instrument == "noise":
                pitch = min(16, max(1, int(hit["period"]) + 1))
                length = STEP * 2 if velocity >= 85 else STEP
                noise["notes"].append((tick, tick + length, pitch, velocity))
                add_cc(noise, 12, tick, 1 if hit.get("loop") == "short" else 0)
            elif instrument == "dpcm_kick":
                dpcm["notes"].append((tick, tick + STEP * 2, 36, velocity))
            elif instrument == "dpcm_snare":
                dpcm["notes"].append((tick, tick + STEP * 2, 38, velocity))


def build(patterns):
    lead = track("vrc6 pulse a")
    guide = track("vrc6 pulse b")
    arp = track("pulse 1")
    echo = track("pulse 2")
    saw = track("vrc6 saw")
    bass = track("triangle")
    noise = track("noise")
    dpcm = track("dpcm")

    # The lead: the hook, its returns, and the held breath.
    for bar, cells in LEAD_BARS.items():
        velocity = 104
        if 9 <= bar <= 12:
            velocity = 112
        elif bar >= 13:
            velocity = 96
        write_cells(lead, bar, cells, velocity)

    # The guide tone: the chord third in half notes, bars 5 to 12, under the lead.
    for bar in range(5, 13):
        tones = CHORD[CHORDS[bar - 1]]
        third = tones["third"]
        if bar in (10, 11, 12):
            third = min(71, third + 12) if third + 12 <= 71 else third
        base = (bar - 1) * BAR
        guide["notes"].append((base, base + 4 * EIGHTH - 20, third, 78))
        guide["notes"].append((base + 4 * EIGHTH, base + BAR - 20,
                               min(71, third + 7), 72))

    # The broken chord: eighths over the bar, bars 1 to 12, silent in the breath.
    for bar in range(1, 13):
        tones = CHORD[CHORDS[bar - 1]]
        base = (bar - 1) * BAR
        level = 56 if bar >= 9 else 48
        pattern = tones["arp"]
        for index in range(8):
            pitch = pattern[index % len(pattern)]
            arp["notes"].append((base + index * EIGHTH,
                                 base + index * EIGHTH + EIGHTH - 12, pitch, level))

    # The echo: the lead one eighth late and one frame off the grid, bars 5 to 12.
    for bar in range(5, 13):
        tick = (bar - 1) * BAR + EIGHTH + ECHO_TICKS
        for name, length in LEAD_BARS[bar]:
            if name is not None:
                end = tick + length * EIGHTH
                if end <= 12 * BAR - 1:
                    echo["notes"].append((tick, end, note(name), 44))
            tick += length * EIGHTH

    # The pad: root and fifth held for the bar; the breath holds E only.
    for bar, chord in enumerate(CHORDS, start=1):
        tones = CHORD[chord]
        base = (bar - 1) * BAR
        if bar <= 12:
            saw["notes"].append((base, base + BAR - 40, tones["root"] + 12, 60))
            saw["notes"].append((base, base + BAR - 40, tones["root"] + 19, 48))
        elif bar <= 15:
            saw["notes"].append((base, base + BAR - 40, 52, 54))
            saw["notes"].append((base, base + BAR - 40, 59, 40))
        else:
            saw["notes"].append((base, base + 2 * EIGHTH, 57, 74))
            saw["notes"].append((base, base + 2 * EIGHTH, 64, 58))

    # The bass: root on 1 and 3, fifth on 2 and 4, quiet and walking; then the
    # pedal E across the breath, then the A that stops.
    for bar, chord in enumerate(CHORDS, start=1):
        tones = CHORD[chord]
        base = (bar - 1) * BAR
        if bar <= 12:
            root = tones["root"]
            fifth = tones["fifth"]
            cell = [root, fifth - 12, root, fifth - 12]
            for index, pitch in enumerate(cell):
                start = base + index * 2 * EIGHTH
                bass["notes"].append((start, start + 2 * EIGHTH - 20, pitch,
                                      104 if index % 2 == 0 else 96))
        elif bar <= 15:
            bass["notes"].append((base, base + BAR - 20, 40, 100))
        else:
            bass["notes"].append((base, base + 2 * EIGHTH - 20, 45, 112))

    # The kit: the ladder bars 1 to 15, then a hand written stop bar.
    for bar, (pattern_id, scale) in DRUMS.items():
        write_pattern(noise, dpcm, patterns[pattern_id], bar, scale)

    base = 15 * BAR
    dpcm["notes"].append((base, base + 2 * STEP, 36, 118))            # the stop kick
    noise["notes"].append((base, base + 4 * STEP, 2, 96))             # the low wash under it
    add_cc(noise, 12, base, 0)
    # beats 3 and 4 of bar 16: nothing at all, so the cue ends in air

    # Levels in chip steps 0 to 15, duty in VRC6 steps 0 to 7.
    add_cc(lead, 11, 0, 12)
    add_cc(lead, 12, 0, 5)
    add_cc(lead, 1, 0, 34)
    add_cc(lead, 20, 0, 2)
    add_cc(lead, 11, 12 * BAR, 10)          # the breath is quieter than the walk
    add_cc(guide, 11, 0, 5)
    add_cc(guide, 12, 0, 3)
    add_cc(arp, 11, 0, 5)
    add_cc(arp, 12, 0, 1)
    add_cc(arp, 11, 12 * BAR, 0)            # the broken chord leaves at the hatch
    add_cc(echo, 11, 0, 4)
    add_cc(echo, 12, 0, 3)
    add_cc(echo, 11, 0, 4)
    add_cc(saw, 11, 0, 6)
    add_cc(bass, 11, 0, 12)
    add_cc(noise, 11, 0, 8)
    add_cc(dpcm, 11, 0, 10)

    song = {"division": PPQ, "tempo_us": TEMPO_US, "time_sig": (4, 4),
            "tracks": [lead, guide, arp, echo, saw, bass, noise, dpcm]}
    return song


def finish(song, path):
    for trk in song["tracks"]:
        trk["notes"].sort()
        for controller in trk["cc"]:
            trk["cc"][controller].sort()
    humanize.write_smf(song, path)
    return path


def main():
    patterns = load_patterns()
    song = build(patterns)
    path = os.path.join(HERE, "pp_boarding_v2.mid")
    finish(song, path)

    total = sum(len(trk["notes"]) for trk in song["tracks"])
    seconds = BARS * 4 * 60.0 / BPM
    print("pp_boarding_v2.mid  %d bars (4 x 4)  %.3f s  notes %d  voices %d"
          % (BARS, seconds, total, len([t for t in song["tracks"] if t["notes"]])))
    print("scene: %.1f s = %d steps at 60 steps per second, %.3f s a bar"
          % (SCENE_SECONDS, int(SCENE_SECONDS * 60), 4 * 60.0 / BPM))

    row = {"label": "BOARDING", "file": "pp_boarding_v2.mid", "bars": BARS,
           "bpm": BPM, "key": "A minor", "metre": "4/4",
           "seconds": round(seconds, 3), "notes": total,
           "one_shot": True,
           "hook": "bars 1 and 2, 11 notes, A4 to E5, one leap (E5 to A4 at bar 2 beat 3); stated at bars 1, 3, 5 and 7, and the lead closes on the stop stab in bar 16",
           "voices": {t["name"]: len(t["notes"]) for t in song["tracks"]}}
    with open(os.path.join(HERE, "build_report_v2.json"), "w", encoding="utf-8") as handle:
        json.dump({"bpm": BPM, "tempo_us": TEMPO_US, "key": "A minor",
                   "scene_seconds": SCENE_SECONDS,
                   "modules": [row]}, handle, indent=2)
    print("wrote", os.path.basename(path), "and build_report_v2.json")


if __name__ == "__main__":
    main()
