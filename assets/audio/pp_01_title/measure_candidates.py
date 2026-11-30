"""measure_candidates.py: the two title theme kits, compared on the four card axes.

Card R37 (TITLE-V5) asks for the two candidate renders to be scored on four axes, with the
winner named and the margin given, as a comparison rather than a feeling. This script does
that comparison with measurements only, because the Gemini ear has no key on this machine
(see NOTES.md): it reads the two final humanized MIDIs that were rendered and the reports
each build's own tools wrote, and it writes one JSON report.

The four axes, and how a winner is decided
------------------------------------------
hook    the melody: the project's own tools/hook_score.py total, plus a note by note check
        that the lead voice is the same melody in both builds. If it is the same melody the
        axis cannot separate them, whatever the two totals say.
drums   the kit, measured bar by bar from the noise and DPCM tracks: aligned four bar blocks,
        bars where the last beat is filled, the bar to bar pattern change rate, and the
        section velocity span.
tension the dissonance the arranger placed: devices applied per eight bars, risk 3 devices,
        spacing, and a check that each device's altered note is really in the rendered MIDI.
human   performance against the grid: onsets off the sixteenth grid, distinct velocities,
        vibrato notes, short note fraction, and what the humanizer reports it changed.

A build wins an axis only when a named indicator separates the two by more than that
indicator's stated noise floor. Otherwise the axis is a tie and the report says so. The ear's
own rows for both builds were identical (7/5/6/4/7/6), so the ear cannot decide this either;
the margin below is the number of axes a measurement actually separates.

    python assets/audio/pp_01_title/measure_candidates.py
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TOOLS = os.path.join(ROOT, "tools")
AUDIO = os.path.join(ROOT, "assets", "audio")
sys.path.insert(0, TOOLS)
import hook_score  # noqa: E402  the project's own Standard MIDI File reader

CANDIDATES = (
    {
        "name": "v5",
        "label": "v5, fills on the 4 and 8 bar lines, section levels, hole at bar 44",
        "midi": os.path.join(AUDIO, "title_theme_v5", "title_theme_v5.mid"),
        "loop": os.path.join(AUDIO, "title_theme_v5", "title_theme_v5_loop.json"),
        "ogg": os.path.join(AUDIO, "title_theme_v5", "title_theme_v5.ogg"),
        "arrange": os.path.join(AUDIO, "title_theme_v5", "arrange_report_v5.json"),
        "humanize": os.path.join(AUDIO, "title_theme_v5", "humanize_v5.json"),
        "devices_from": "arrange",
    },
    {
        "name": "v4_medium",
        "label": "v4 medium, the build the ear scored 7/5/6/4/7/6",
        "midi": os.path.join(AUDIO, "title_theme_v4", "title_theme_v4_medium.mid"),
        "loop": os.path.join(AUDIO, "title_theme_v4", "title_theme_v4_medium_loop.json"),
        "ogg": os.path.join(AUDIO, "title_theme_v4", "title_theme_v4_medium.ogg"),
        "arrange": os.path.join(AUDIO, "title_theme_v4", "arrange_report_v4.json"),
        "humanize": os.path.join(AUDIO, "title_theme_v4", "humanize_medium.json"),
        "spice": os.path.join(AUDIO, "title_theme_v4", "spice_medium.json"),
        "devices_from": "spice",
    },
)

DRUM_TRACKS = ("noise", "dpcm")
MELODY_TRACK = "vrc6 pulse a"
AXES = ("hook", "drums", "tension", "human")
EAR_BASELINE = {"hook": 7, "drums": 5, "tension": 6, "human": 4}
EAR_BASELINE_SOURCE = ("data/ear_ledger.csv, rows 2026-10-22T14:34:29Z (v4 medium) and "
                       "2026-10-22T23:17:13Z (v5 round 1), both 7/5/6/4/7/6")
NOISE_FLOOR = {
    "hook_points": 5,
    "drum_blocks": 4,
    "drum_fill_bars": 4,
    "drum_change_rate": 0.15,
    "device_per_eight": 0.50,
    "verified_devices": 3,
    "distinct_velocities": 8,
    "vibrato_notes": 4,
    "short_note_fraction": 0.03,
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def read_tracks(path):
    song = hook_score.read_smf(path)
    tracks = {}
    for track in song["tracks"]:
        name = (track.get("name") or "").strip()
        if name:
            tracks[name] = list(track.get("notes") or [])
    return song, tracks


def midi_grid(song):
    tempo_us = song.get("tempo_us") or 500000
    beats_per_bar = (song.get("time_sig") or (4, 4))[0]
    ticks_per_beat = song["division"]
    return {"bpm": round(60.0e6 / tempo_us, 3), "beats_per_bar": beats_per_bar,
            "ticks_per_beat": ticks_per_beat, "bar_ticks": ticks_per_beat * beats_per_bar,
            "sixteenth_ticks": ticks_per_beat / 4.0}


def bar_of(tick, grid):
    return int(tick // grid["bar_ticks"]) + 1


def slot_of(tick, grid):
    inside = tick - (bar_of(tick, grid) - 1) * grid["bar_ticks"]
    return round(inside / grid["sixteenth_ticks"], 3)


def quantised_slot(tick, grid, step=0.5):
    """The sixteenth slot, snapped to half a slot: the humanizer moves onsets by up to 0.75
    frames, which is about a seventh of a sixteenth, so the grid position survives the snap
    while the jitter does not."""
    return round(slot_of(tick, grid) / step) * step


def drum_bars(tracks, grid):
    bars = {}
    for name in DRUM_TRACKS:
        for start, _end, pitch, velocity in tracks.get(name, []):
            bars.setdefault(bar_of(start, grid), []).append(
                (name, quantised_slot(start, grid), pitch, velocity))
    out = {}
    for bar, hits in bars.items():
        out[bar] = {
            "pattern": tuple(sorted((channel, slot, pitch) for channel, slot, pitch, _ in hits)),
            "hits": len(hits),
            "velocities": [velocity for *_, velocity in hits],
            "hits_last_beat": sum(1 for _c, slot, _p, _v in hits
                                  if slot >= grid["beats_per_bar"] - 1),
        }
    return out


def drum_indicators(bars, grid):
    numbers = sorted(bars)
    patterns = [bars[number]["pattern"] for number in numbers]
    changes = sum(1 for index in range(1, len(patterns)) if patterns[index] != patterns[index - 1])
    # Aligned four bar blocks counted from the build's own first drum bar, which is the
    # correction v5 made to round 1: a block is bars 1 to 4 of a section, not of the file.
    blocks = set()
    for index in range(0, len(patterns) - 3, 4):
        blocks.add(tuple(patterns[index:index + 4]))
    fills = sum(1 for number in numbers if bars[number]["hits_last_beat"] >= 3)
    span_medians = []
    for span in sorted(set((number - numbers[0]) // 8 for number in numbers)):
        values = []
        for number in numbers:
            if (number - numbers[0]) // 8 == span:
                values.extend(bars[number]["velocities"])
        values.sort()
        span_medians.append(values[len(values) // 2])
    hits = [bars[number]["hits"] for number in numbers]
    return {
        "first_drum_bar": numbers[0] if numbers else None,
        "bars_with_drums": len(numbers),
        "distinct_bar_patterns": len(set(patterns)),
        "distinct_aligned_four_bar_blocks": len(blocks),
        "bar_to_bar_change_rate": round(changes / float(len(numbers) - 1), 3),
        "fill_bars": fills,
        "hits_total": sum(hits),
        "hits_per_bar_min": min(hits),
        "hits_per_bar_max": max(hits),
        "section_velocity_medians": span_medians,
        "section_velocity_span": (max(span_medians) - min(span_medians)) if span_medians else 0,
    }


def melody_signature(tracks, grid=None):
    """The lead voice as (bar, snapped slot, pitch): the melody without the humanizer's jitter."""
    if grid is None:
        return [(start, pitch, end - start) for start, end, pitch, _v in tracks.get(MELODY_TRACK, [])]
    return [(bar_of(start, grid), quantised_slot(start, grid), pitch)
            for start, _end, pitch, _v in tracks.get(MELODY_TRACK, [])]


def device_table(candidate):
    """The arranger's own dissonance report: what it placed and what it refused."""
    if candidate["devices_from"] == "arrange":
        devices = load_json(candidate["arrange"]).get("dissonance") or {}
    else:
        devices = load_json(candidate["spice"]).get("dissonance") or {}
    moments = devices.get("moments") or []
    return {
        "applied": devices.get("applied_count", sum(1 for m in moments if m.get("applied"))),
        "dropped": devices.get("dropped_count", sum(1 for m in moments if not m.get("applied"))),
        "per_eight_bars": devices.get("devices_per_8_bars"),
        "risk_3": devices.get("risk_3_count", sum(1 for m in moments if m.get("risk") == 3)),
        "risk_3_spacing_ok": devices.get("risk_3_spacing_ok"),
        "min_spacing_ok": devices.get("min_spacing_ok"),
        "moments": moments,
    }


def verify_devices(devices, tracks, grid):
    """Is each placed device's altered note really in the rendered MIDI, in its own bar?"""
    found = 0
    checked = 0
    missing = []
    for moment in devices["moments"]:
        if not moment.get("applied"):
            continue
        voice = (moment.get("voice") or "").strip()
        pitch_after = moment.get("pitch_after")
        bar = moment.get("bar")
        if voice not in tracks or pitch_after is None or bar is None:
            continue
        checked += 1
        bar_start = (bar - 1) * grid["bar_ticks"]
        bar_end = bar * grid["bar_ticks"]
        hit = [note for note in tracks[voice]
               if note[2] == pitch_after and bar_start <= note[0] < bar_end]
        if hit:
            found += 1
        else:
            missing.append({"bar": bar, "voice": voice, "pitch_after": pitch_after})
    return {"checked": checked, "found_in_midi": found, "missing": missing,
            "rate": round(found / float(checked), 3) if checked else None}


def human_indicators(tracks, grid, humanize_report):
    onsets = []
    velocities = []
    lengths = []
    for name, notes in tracks.items():
        if name == "meta":
            continue
        for start, end, _pitch, velocity in notes:
            onsets.append(start)
            velocities.append(velocity)
            lengths.append(end - start)
    step = grid["sixteenth_ticks"]
    off_grid = [tick for tick in onsets if abs(tick / step - round(tick / step)) > 0.02]
    values = sorted(lengths)
    median = values[len(values) // 2] if values else 0
    short = sum(1 for length in lengths if length < median * 0.85) if median else 0
    return {
        "onsets": len(onsets),
        "off_grid_fraction": round(len(off_grid) / float(len(onsets)), 3) if onsets else 0.0,
        "max_off_grid_ticks": round(max((abs(tick / step - round(tick / step)) * step
                                        for tick in onsets), default=0.0), 1),
        "distinct_velocities": len(set(velocities)),
        "short_note_fraction": round(short / float(len(lengths)), 3) if lengths else 0.0,
        "notes": len(onsets),
        "humanizer": {
            "notes_changed": humanize_report.get("notes_changed"),
            "notes_in": humanize_report.get("notes_in"),
            "changed_fraction": humanize_report.get("changed_fraction"),
            "onset_shifts": humanize_report.get("onset_shifts"),
            "onset_frames": humanize_report.get("onset_frames"),
            "vibrato_notes": humanize_report.get("vibrato_notes"),
            "fills": humanize_report.get("fills"),
            "breaths": humanize_report.get("breaths"),
            "envelope_points": humanize_report.get("envelope_points"),
        },
    }


def run_hook_score(midi_path, out_path):
    done = subprocess.run([sys.executable, os.path.join(TOOLS, "hook_score.py"), midi_path,
                           "--json", out_path], capture_output=True, text=True, timeout=300)
    if done.returncode != 0:
        return {"error": (done.stderr or done.stdout or "").strip()[:400]}
    report = load_json(out_path)
    return {"total": report.get("score"), "of": 100, "motif": report.get("motif"),
            "weakest": report.get("weakest")}


def decide_axes(rows):
    first, second = rows[0], rows[1]
    one, two = first["name"], second["name"]
    out = {}

    same_melody = first["melody_signature"] == second["melody_signature"]
    hook_delta = (first["hook"].get("total") or 0) - (second["hook"].get("total") or 0)
    if same_melody:
        out["hook"] = {"winner": None, "margin": 0,
                       "why": ("the lead voice is the same %d note sequence in both builds, so "
                               "the %+d point hook score difference is the humanizer moving "
                               "velocities and lengths, not the melody"
                               % (len(first["melody_signature"]), hook_delta))}
    elif abs(hook_delta) >= NOISE_FLOOR["hook_points"]:
        out["hook"] = {"winner": one if hook_delta > 0 else two, "margin": abs(hook_delta),
                       "why": "hook score differs by %d of 100" % abs(hook_delta)}
    else:
        out["hook"] = {"winner": None, "margin": abs(hook_delta),
                       "why": "hook score differs by %d of 100, inside the %d point noise floor"
                              % (abs(hook_delta), NOISE_FLOOR["hook_points"])}

    d1, d2 = first["drums"], second["drums"]
    votes = []
    if abs(d1["distinct_aligned_four_bar_blocks"] - d2["distinct_aligned_four_bar_blocks"]) >= NOISE_FLOOR["drum_blocks"]:
        votes.append(one if d1["distinct_aligned_four_bar_blocks"] > d2["distinct_aligned_four_bar_blocks"] else two)
    if abs(d1["fill_bars"] - d2["fill_bars"]) >= NOISE_FLOOR["drum_fill_bars"]:
        votes.append(one if d1["fill_bars"] > d2["fill_bars"] else two)
    if abs(d1["bar_to_bar_change_rate"] - d2["bar_to_bar_change_rate"]) >= NOISE_FLOOR["drum_change_rate"]:
        votes.append(one if d1["bar_to_bar_change_rate"] > d2["bar_to_bar_change_rate"] else two)
    if votes:
        out["drums"] = {
            "winner": max(set(votes), key=votes.count), "margin": len(votes),
            "why": ("%d of 3 named drum indicators separate the two: aligned four bar blocks "
                    "%d vs %d, filled bars %d vs %d, change rate %.2f vs %.2f"
                    % (len(votes), d1["distinct_aligned_four_bar_blocks"],
                       d2["distinct_aligned_four_bar_blocks"], d1["fill_bars"], d2["fill_bars"],
                       d1["bar_to_bar_change_rate"], d2["bar_to_bar_change_rate"]))}
    else:
        out["drums"] = {"winner": None, "margin": 0,
                        "why": "no drum indicator clears its noise floor"}

    t1, t2 = first["tension"]["devices"], second["tension"]["devices"]
    v1, v2 = first["tension"]["verified"], second["tension"]["verified"]
    votes = []
    if t1["per_eight_bars"] is not None and t2["per_eight_bars"] is not None:
        if abs(t1["per_eight_bars"] - t2["per_eight_bars"]) >= NOISE_FLOOR["device_per_eight"]:
            votes.append(one if t1["per_eight_bars"] > t2["per_eight_bars"] else two)
    if abs(v1["found_in_midi"] - v2["found_in_midi"]) >= NOISE_FLOOR["verified_devices"]:
        votes.append(one if v1["found_in_midi"] > v2["found_in_midi"] else two)
    if votes:
        out["tension"] = {
            "winner": max(set(votes), key=votes.count), "margin": len(votes),
            "why": ("devices per 8 bars %s vs %s, verified in the MIDI %d vs %d"
                    % (t1["per_eight_bars"], t2["per_eight_bars"],
                       v1["found_in_midi"], v2["found_in_midi"]))}
    else:
        out["tension"] = {
            "winner": None, "margin": 0,
            "why": ("both sit in the 1 to 2 devices per 8 bar band (%s vs %s) and both place "
                    "their devices in the MIDI (%d vs %d verified)"
                    % (t1["per_eight_bars"], t2["per_eight_bars"],
                       v1["found_in_midi"], v2["found_in_midi"]))}

    h1, h2 = first["human"], second["human"]
    votes = []
    if abs(h1["distinct_velocities"] - h2["distinct_velocities"]) >= NOISE_FLOOR["distinct_velocities"]:
        votes.append(one if h1["distinct_velocities"] > h2["distinct_velocities"] else two)
    vib1 = h1["humanizer"]["vibrato_notes"] or 0
    vib2 = h2["humanizer"]["vibrato_notes"] or 0
    if abs(vib1 - vib2) >= NOISE_FLOOR["vibrato_notes"]:
        votes.append(one if vib1 > vib2 else two)
    if abs(h1["short_note_fraction"] - h2["short_note_fraction"]) >= NOISE_FLOOR["short_note_fraction"]:
        votes.append(one if h1["short_note_fraction"] > h2["short_note_fraction"] else two)
    if votes:
        out["human"] = {
            "winner": max(set(votes), key=votes.count), "margin": len(votes),
            "why": ("%d of 3 named human indicators separate the two: distinct velocities %d vs "
                    "%d, vibrato notes %d vs %d, short note fraction %.2f vs %.2f"
                    % (len(votes), h1["distinct_velocities"], h2["distinct_velocities"],
                       vib1, vib2, h1["short_note_fraction"], h2["short_note_fraction"]))}
    else:
        out["human"] = {
            "winner": None, "margin": 0,
            "why": ("no human indicator clears its noise floor: distinct velocities %d vs %d, "
                    "vibrato %d vs %d, short note fraction %.2f vs %.2f"
                    % (h1["distinct_velocities"], h2["distinct_velocities"], vib1, vib2,
                       h1["short_note_fraction"], h2["short_note_fraction"]))}
    return out


def main():
    rows = []
    for candidate in CANDIDATES:
        song, tracks = read_tracks(candidate["midi"])
        grid = midi_grid(song)
        loop = load_json(candidate["loop"])
        humanize = load_json(candidate["humanize"])
        devices = device_table(candidate)
        rows.append({
            "name": candidate["name"],
            "label": candidate["label"],
            "source_midi": candidate["midi"],
            "ogg": candidate["ogg"],
            "bpm": grid["bpm"],
            "beats_per_bar": grid["beats_per_bar"],
            "bars": max(bar_of(start, grid) for notes in tracks.values() for start, *_ in notes),
            "duration_seconds": loop.get("duration_seconds"),
            "loop_seconds": loop.get("loop_seconds"),
            "peak_dbfs": loop.get("peak_dbfs"),
            "rms_dbfs": loop.get("rms_dbfs"),
            "loop_seam_sample_difference": loop.get("loop_seam_sample_difference"),
            "note_counts": {name: len(notes) for name, notes in tracks.items()},
            "melody_notes": len(melody_signature(tracks, grid)),
            "melody_signature": melody_signature(tracks, grid),
            "hook": run_hook_score(candidate["midi"],
                                   os.path.join(HERE, "hook_%s.json" % candidate["name"])),
            "drums": drum_indicators(drum_bars(tracks, grid), grid),
            "tension": {"devices": devices, "verified": verify_devices(devices, tracks, grid)},
            "human": human_indicators(tracks, grid, humanize),
            "ear_baseline": dict(EAR_BASELINE),
        })

    axes = decide_axes(rows)
    wins = {row["name"]: [axis for axis in AXES if axes[axis]["winner"] == row["name"]]
            for row in rows}
    totals = {name: len(wins[name]) for name in wins}
    order = sorted(totals, key=lambda name: (-totals[name], 0 if name == "v5" else 1))
    winner, loser = order[0], order[1]

    for row in rows:
        row.pop("melody_signature", None)

    report = {
        "generated_by": "assets/audio/pp_01_title/measure_candidates.py",
        "axes": list(AXES),
        "ear_baseline": EAR_BASELINE,
        "ear_baseline_source": EAR_BASELINE_SOURCE,
        "ear_note": ("the ear scored v4 medium 7/5/6/4/7/6 in the sweep and v5 round 1 the same, "
                     "so the ear does not separate these two builds; the margin below counts "
                     "axes a measurement separates, not ear points"),
        "noise_floor": NOISE_FLOOR,
        "candidates": {row["name"]: row for row in rows},
        "axes_decided": axes,
        "axes_won": wins,
        "axes_won_count": totals,
        "winner": winner,
        "margin": totals[winner] - totals[loser],
    }
    out = os.path.join(HERE, "measure_candidates.json")
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")

    for row in rows:
        d, t, h = row["drums"], row["tension"], row["human"]
        print("%-10s %s" % (row["name"], row["label"]))
        print("  hook     %s/100, %d melody notes"
              % (row["hook"].get("total"), row["melody_notes"]))
        print("  drums    %d aligned four bar blocks, %d filled bars, change rate %.2f, "
              "velocity span %d" % (d["distinct_aligned_four_bar_blocks"], d["fill_bars"],
                                    d["bar_to_bar_change_rate"], d["section_velocity_span"]))
        print("  tension  %s devices per 8 bars, %s risk 3, %d of %d verified in the MIDI"
              % (t["devices"]["per_eight_bars"], t["devices"]["risk_3"],
                 t["verified"]["found_in_midi"], t["verified"]["checked"]))
        print("  human    %d distinct velocities, %s vibrato, %s onsets shifted, short notes %.2f"
              % (h["distinct_velocities"], h["humanizer"]["vibrato_notes"],
                 h["humanizer"]["onset_shifts"], h["short_note_fraction"]))
        print("  file     %s s, seam %s samples, peak %s dBFS"
              % (row["duration_seconds"], row["loop_seam_sample_difference"], row["peak_dbfs"]))
    print("")
    for axis in AXES:
        decision = axes[axis]
        print("%-8s %-8s %s" % (axis, decision["winner"] or "tie", decision["why"]))
    print("")
    print("winner: %s by %d of 4 axes (%s)"
          % (winner, report["margin"], ", ".join(wins[winner]) or "no axis"))
    print("report: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
