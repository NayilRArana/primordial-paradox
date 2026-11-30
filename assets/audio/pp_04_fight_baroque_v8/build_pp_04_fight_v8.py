"""build_pp_04_fight_v8.py: re-render take D's plain score so what scores is what plays.

Card AUTO-MUSIC-NEXT (t_50cbadb5), musician lane, 2026-11-13. Writes a NEW folder
assets/audio/pp_04_fight_baroque_v8/. v1 to v7 are untouched: this script only reads
pp_04_fight_baroque_v7/pp_04_fight_baroque_v7.mid (the arranged score) and writes the
stream that folder never wrote, from that score rather than from the humanized pass.

Usage: python assets/audio/pp_04_fight_baroque_v8/build_pp_04_fight_v8.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TOOLS = os.path.join(REPO, "tools")
SLUG = "pp_04_fight_baroque_v8"
SRC = os.path.join(REPO, "assets", "audio", "pp_04_fight_baroque_v7",
                   "pp_04_fight_baroque_v7.mid")

PYTHON = os.path.join(REPO, ".venv", "Scripts", "python.exe")
if not os.path.exists(PYTHON):
    PYTHON = sys.executable

midi = os.path.join(HERE, SLUG + ".mid")
wav = os.path.join(HERE, SLUG + ".wav")
out_wav = os.path.join(HERE, SLUG + "_master.wav")
ogg = os.path.join(HERE, SLUG + ".ogg")
mp3 = os.path.join(HERE, SLUG + ".mp3")
TARGET_LUFS, CEILING_DBTP = -14.0, -1.0


def run(cmd):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)


def loudness(path):
    out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
               "-filter_complex", "ebur128=peak=true", "-f", "null", "-"]).stderr
    tail = out[out.rfind("Summary:"):]
    lufs = dbtp = None
    for line in tail.splitlines():
        line = line.strip()
        if line.startswith("I:") and lufs is None:
            lufs = float(line.split()[1])
        if line.startswith("Peak:") and dbtp is None:
            dbtp = float(line.split()[1])
    return {"integrated_lufs": lufs, "true_peak_dbtp": dbtp}


def master(src_wav):
    probe = run(["ffmpeg", "-hide_banner", "-nostats", "-i", src_wav,
                 "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
                 "-f", "null", "-"]).stderr
    blob = probe[probe.rfind("{"):probe.rfind("}") + 1]
    first = json.loads(blob)
    filt = ("loudnorm=I=-14:TP=-1:LRA=11:measured_I=%s:measured_TP=%s:"
            "measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true:print_format=json"
            % (first["input_i"], first["input_tp"], first["input_lra"],
               first["input_thresh"], first["target_offset"]))
    run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", src_wav, "-af", filt,
         "-ar", "48000", out_wav])
    run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", out_wav,
         "-c:a", "libvorbis", "-q:a", "6", ogg])
    run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", out_wav,
         "-c:a", "libmp3lame", "-q:a", "2", mp3])


def main():
    shutil.copyfile(SRC, midi)
    render = run([PYTHON, os.path.join(TOOLS, "render_chip.py"), midi, wav,
                  "--loop-bars", "16",
                  "--hook-report", os.path.join(HERE, "hook_report.json"),
                  "--loop-json", os.path.join(HERE, SLUG + "_loop.json")])
    print(render.stdout[-1500:], render.stderr[-1500:])
    if render.returncode or not os.path.exists(wav):
        return 1
    before = loudness(wav)
    master(wav)
    delivered = loudness(ogg)
    report = {
        "source_score": os.path.relpath(SRC, REPO),
        "rendered_from": os.path.basename(midi),
        "humanize": False,
        "render_stdout": render.stdout.strip().splitlines()[-6:],
        "loudness_before": before,
        "delivered_ogg": delivered,
        "target": {"integrated_lufs": TARGET_LUFS, "ceiling_dbtp": CEILING_DBTP},
        "files": [os.path.basename(p) for p in (midi, wav, out_wav, ogg, mp3)],
    }
    with open(os.path.join(HERE, "build_report.json"), "w", encoding="utf-8",
              newline="\n") as handle:
        json.dump(report, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print("delivered %.2f LUFS / %.2f dBTP" %
          (delivered["integrated_lufs"], delivered["true_peak_dbtp"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
