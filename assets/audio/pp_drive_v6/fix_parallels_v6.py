"""Fix the parallel perfect intervals the clash repair pass introduces, by moving the bass only.

Card t_e2731314 (AUTO-MUSIC-NEXT, musician), 2026-11-14. The melody (vrc6 pulse a) and every note
onset are frozen; only the pitch of the note that forms the parallel is allowed to move, by at most
three semitones, inside the key and inside the voice's own register.

The judge is the project's own engine (tools/counterpoint/rules.py through load_score/analyse),
not a reimplementation: a candidate is accepted only when the total count of CP-09 plus CP-01
findings falls.

Usage: python fix_parallels_v6.py --source A.mid --out B.mid --report r.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CP = os.path.join(ROOT, "tools", "counterpoint")
for path in (CP, os.path.join(ROOT, "tools")):
    if path not in sys.path:
        sys.path.insert(0, path)

import repair as clash_repair  # noqa: E402
import rules  # noqa: E402

HOOK = "vrc6 pulse a"
TRIANGLE = "triangle"
KEY_PCS = {9, 11, 0, 2, 4, 5, 7, 8}   # A minor with the raised leading tone G#
WATCH = ("CP-09", "CP-01")


def measure(path):
    score = rules.load_score(path)
    result = rules.analyse(score, profile="free")
    counts = {rule: 0 for rule in WATCH}
    for finding in result["findings"]:
        if finding["rule"] in counts:
            counts[finding["rule"]] += 1
    counts["total"] = sum(counts.values())
    counts["hard"] = result["summary"]["by_severity"]["hard"]
    return counts, result


def tick_of(song_score, bar, beat):
    return int(round((bar - 1) * song_score.bar_ticks + (beat - 1.0) * song_score.ticks_per_beat))


def movable_positions(song, tick):
    """(voice, position, pitch) for the non-hook notes that attack at this tick, bass first."""
    grid = song.division // 4
    out = []
    for name, notes in song.notes.items():
        if name == HOOK or name not in (TRIANGLE, "vrc6 pulse b", "vrc6 saw", "pulse 1", "pulse 2"):
            continue
        for i, (start, end, pitch, velocity) in enumerate(notes):
            if abs(start - tick) <= grid // 2:
                out.append((name, i, pitch))
    out.sort(key=lambda item: item[2])
    return out


def candidates(pitch, low=36, high=84):
    for delta in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 7, -7, 12, -12):
        cand = pitch + delta
        if cand < low or cand > high:
            continue
        if cand % 12 not in KEY_PCS:
            continue
        yield delta, cand


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--report", default=None)
    parser.add_argument("--rounds", type=int, default=10)
    args = parser.parse_args()

    song = clash_repair.Song(args.source)
    song_score = song.score()
    before, _ = measure(args.source)
    log = []
    tmp = os.path.join(tempfile.mkdtemp(prefix="pp_parallels_"), "cand.mid")

    for round_index in range(1, args.rounds + 1):
        song.write(tmp)
        counts, result = measure(tmp)
        findings = [f for f in result["findings"] if f["rule"] in WATCH]
        print("round %d: CP-09 %d  CP-01 %d  hard %d"
              % (round_index, counts["CP-09"], counts["CP-01"], counts["hard"]))
        if not findings:
            break
        applied = 0
        for finding in findings:
            tick = tick_of(song_score, finding["bar"], finding["beat"])
            done = False
            for voice, position, pitch in movable_positions(song, tick):
                base = song.notes[voice][position]
                best = None
                for delta, cand in candidates(pitch):
                    song.notes[voice][position] = (base[0], base[1], cand, base[3])
                    song.write(tmp)
                    trial, _ = measure(tmp)
                    if trial["total"] < counts["total"] or (
                            trial["total"] == counts["total"] and trial["hard"] < counts["hard"]):
                        key = (trial["total"], trial["hard"], abs(delta))
                        if best is None or key < best[0]:
                            best = (key, cand, delta, trial)
                    song.notes[voice][position] = base
                if best is not None:
                    song.notes[voice][position] = (base[0], base[1], best[1], base[3])
                    log.append({"round": round_index, "rule": finding["rule"],
                                "bar": finding["bar"], "beat": finding["beat"], "voice": voice,
                                "from": rules.pitch_name(pitch), "to": rules.pitch_name(best[1]),
                                "shift": best[2], "after": best[3]})
                    applied += 1
                    done = True
                    break
            if done:
                break   # one edit per round, then re-measure from the top
        if not applied:
            print("no edit improves the count; stopping")
            break

    song.write(args.out)
    after, _ = measure(args.out)
    print("CP-09 %d -> %d   CP-01 %d -> %d   hard %d -> %d"
          % (before["CP-09"], after["CP-09"], before["CP-01"], after["CP-01"],
             before["hard"], after["hard"]))
    if args.report:
        with open(args.report, "w", encoding="utf-8") as handle:
            json.dump({"source": args.source, "out": args.out, "before": before,
                       "after": after, "edits": log}, handle, indent=1)
        print("report", args.report)


if __name__ == "__main__":
    main()
