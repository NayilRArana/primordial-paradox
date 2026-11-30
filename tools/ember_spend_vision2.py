"""Pass 2 vision critique: ember_score on all ped sheets (sprite rubric) and key screenshots (screenshot rubric)."""
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ember_score as S  # noqa: E402
import concurrent.futures

jobs = []
for f in sorted(glob.glob(os.path.join(ROOT, "out", "sprites_gen", "ped_*_sheet.png"))):
    name = os.path.basename(f).replace("ped_", "").replace("_sheet.png", "").replace("_", " ")
    jobs.append((f, "sprite", "three candidate NES battle sprites A, B, C of a Southampton pedestrian: %s. "
                 "Judge the best one for this character and say which letter each fix applies to." % name))
seen = set()
shots = sorted(glob.glob("D:/Temp/ped_*.png")) + ["D:/Temp/calm_sheet.png", "D:/Temp/probe_sheet.png"]
shots += sorted(glob.glob("D:/Temp/calm_*.png"))[1::6] + sorted(glob.glob("D:/Temp/probe_*.png"))[::12]
for f in shots:
    if os.path.isfile(f):
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        if h not in seen:
            seen.add(h)
            jobs.append((f, "screenshot", "a screenshot (%s) from the game; the contact sheets hold many frames" % os.path.basename(f)))


def run(j):
    return S.score_image(j[0], j[1], 3, j[2], "vision critique v2 2026-12-01")


with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    res = list(pool.map(run, jobs))
with open(os.path.join(ROOT, "knowledge", "ember_spend_vision2.json"), "w", encoding="utf-8", newline="\n") as h:
    json.dump(res, h, indent=2)
out = ["# Ember vision critique v2, 2026-12-01 (ember_score, 3 votes, median)", "",
       "Stronger prompt with palette and grid facts; fixes must name a visible part. Model output, unreviewed. "
       "Raw: knowledge/ember_spend_vision2.json.", ""]
for r in res:
    out.append("## %s (%s) overall %s" % (os.path.basename(r["image"]), r["rubric"], r["overall"]))
    out.append("scores: " + ", ".join("%s %s" % (k, v) for k, v in r["median"].items()))
    for f in r["fixes"]:
        out.append("- " + f)
    out.append("")
with open(os.path.join(ROOT, "knowledge", "EMBER-VISION-CRITIQUE-V2-2026-12-01.md"), "w", encoding="utf-8", newline="\n") as h:
    h.write("\n".join(out))
print("done", len(res))
