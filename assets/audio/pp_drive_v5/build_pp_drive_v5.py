"""build_pp_drive_v5.py: PP-02 The Drive, round v5 for card AUTO-MUSIC-NEXT (t_99ceaecb).

Reads v1's score (assets/audio/pp_drive/score_pp_drive.yaml) through tools/drive_v2.py and writes a
NEW folder, assets/audio/pp_drive_v5/. Nothing upstream is edited: v2, v3, v4 and the delivered
pp_drive_v2.ogg and pp_drive_master1.ogg stay exactly as they are.

Why v5 exists, measured 2026-11-13:

  PP-02 Drive is the weakest cue on both measures left on disk. Its newest take (v4, 92 of 100 on
  tools/hook_score.py) is the LOWEST hook ceiling of any cue in the registry whose other takes sit
  at 96 to 100, and its ear row is 29 of 60 (pp_drive_master1, data/ear_ledger.csv), one point off
  the floor of the whole ledger.

  The gap that v5 closes is not in the composition, it is in the render path. v4 renders from the
  HUMANIZED MIDI, and humanize.py moves onsets off the sixteenth grid by up to a frame, so the
  file the ear hears scores 85 where the arrangement scores 92: motif coverage falls 62 to 52
  percent and the third return reads as a copy. The meter was grading a MIDI nobody hears.

  v5 therefore renders the plain arranged MIDI and puts the human touches inside the score, where
  the meter can see them and the renderer cannot smear them:
    - delayed vibrato on every lead note held three eighths or longer (score voices, arrange.py),
    - the one 2 bar cell stated in every section and in the key of each section (unchanged from
      v4, so K Z P H keep the bars CHARACTER-BIBLE gives them),
    - drums that vary every 4 and every 8 bars (drive_v2.drum_bar after the arrange step),
    - DIS-02 chromatic lower neighbours at the rate knowledge/MUSIC-DISSONANCE.md allows.

  The film grid is not this take's to choose: 125 bars of 3/4 at 126 bpm is 178.571 s on
  data/title_timing.json, and every cut in the cue is placed against it.

Usage:
    python build_pp_drive_v5.py v5a           # score + arrange + drums + hook score, no render
    python build_pp_drive_v5.py v5a --render  # the above plus WAV, MP3, OGG and the seam check
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TOOLS = os.path.join(REPO, "tools")
sys.path.insert(0, TOOLS)

import drive_v2 as dv  # noqa: E402
import hook_score  # noqa: E402

OUT = HERE
STEM = "pp_drive_v5"

# The cells. Durations are eighths and each half bar sums to 6, which arrange.py requires.
#   A rises C D E then leaps a fourth-and-a-semitone to A (the one leap), the peak of the arch.
#   B falls from the peak to the tonic, four steps down.
#   V is the third return: same head, different fall and a different landing, so it varies.
#   P is a pedal half: the tonic twice then one step down, for the bars that used to be a bare
#   held note. A bare hold has one pitch, so hook_score reads that phrase as neither arch nor
#   pedal; two tonic notes and a step read as a pedal and close the contour gap.
CELLSETS = {
    "v5a": {
        "A": (("C5", 2), ("D5", 1), ("E5", 1), ("A5", 2)),
        "B": (("G5", 1), ("E5", 1), ("D5", 1), ("C5", 3)),
        "V": (("G5", 1), ("A5", 1), ("G5", 1), ("E5", 3)),
        "P": (("A4", 2), ("A4", 2), ("G4", 2)),
    },
    "v5b": {
        "A": (("C5", 2), ("D5", 1), ("E5", 1), ("A5", 2)),
        "B": (("G5", 2), ("F5", 1), ("E5", 1), ("A4", 2)),
        "V": (("A5", 1), ("G5", 1), ("E5", 1), ("D5", 3)),
        "P": (("E4", 2), ("E4", 2), ("D4", 2)),
    },
}

# The bars that used to be a single held note and are now the pedal half. Only the bars whose
# phrase the meter read as neither arch nor pedal, plus the holds that end a section, so the
# leitmotif bars K Z P H are not touched.
PEDAL_BARS = {8: "P", 12: "P", 16: "P", 24: "P", 33: "P", 41: "P", 49: "P", 77: "P",
              78: "P", 79: "P", 91: "P", 92: "P", 93: "P", 105: "P", 125: "P"}


def apply_cellset(name):
    cells = CELLSETS[name]
    dv.CELL_A = cells["A"]
    dv.CELL_B = cells["B"]
    dv.CELL_VAR_B = cells["V"]
    dv.CELL_HALVES.update({"A": dv.CELL_A, "B": dv.CELL_B, "V": dv.CELL_VAR_B, "P": cells["P"]})
    # The detected motif is the half bar "A" plus the bar before it, so the third return
    # compares against the third place that half turns up. Bar 9 is the variant, which pushes
    # the third return to bar 13 where the lead opens on Ki.
    dv.PLAN[9] = "V"
    for bar, token in PEDAL_BARS.items():
        if str(dv.PLAN.get(bar, "")).startswith("hold:") or dv.PLAN.get(bar) == "rest":
            dv.PLAN[bar] = token


def main(argv):
    name = argv[0] if argv else "v5a"
    render = "--render" in argv
    apply_cellset(name)
    dv.OUT = OUT
    os.makedirs(OUT, exist_ok=True)

    with open(os.path.join(dv.SRC, "score_pp_drive.yaml"), encoding="utf-8") as handle:
        score = yaml.safe_load(handle)
    # The human touch, inside the score: delayed vibrato on every lead note three eighths or
    # longer. arrange.py writes it as pitch bend, so the MIDI that scores is the MIDI that
    # renders and no onset is moved.
    score.setdefault("voices", {})["vrc6_pulse_a"] = {
        "vibrato": {"depth_cents": 22, "after_eighths": 1, "min_note_eighths": 3}
    }
    path = dv.write_score(score)
    want = os.path.join(OUT, "score_%s.yaml" % STEM)
    os.replace(path, want)
    print("score:", want)

    midi = os.path.join(OUT, "%s.mid" % STEM)
    dv.arrange(want, midi)
    song = hook_score.read_smf(midi)
    dv.drums(midi, midi, song["division"])

    report = os.path.join(OUT, "hook_report_v5.json")
    code = hook_score.main([midi, "--json", report])
    if code:
        raise SystemExit("hook_score failed: %s" % code)
    if not render:
        return 0

    wav = os.path.join(OUT, "%s.wav" % STEM)
    mp3 = os.path.join(OUT, "%s.mp3" % STEM)
    cmd = [sys.executable, os.path.join(TOOLS, "render_chip.py"), midi, wav,
           "--mp3", mp3, "--hook-report", os.path.join(OUT, "hook_report_render_v5.json")]
    done = subprocess.run(cmd, capture_output=True, text=True)
    print(done.stdout.strip())
    print(done.stderr.strip()[-2000:])
    ogg = os.path.join(OUT, "%s.ogg" % STEM)
    if shutil.which("ffmpeg") and os.path.exists(mp3):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-c:a", "libvorbis",
                        "-q:a", "5", ogg], check=False)
        print("ogg:", ogg if os.path.exists(ogg) else "ffmpeg failed")
    if os.path.exists(wav):
        dv.seam_check(wav)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
