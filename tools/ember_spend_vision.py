"""Batch (a) of the 2026-12-01 Ember spend: vision critique of pedestrian sheets and screenshots.

Plain text numbered lists (JSON requests fail on Ember). Writes knowledge/ember_spend_vision.json and
knowledge/EMBER-VISION-CRITIQUE-2026-12-01.md, appends to knowledge/polish_ember_log_spend.md.
Hard stop: aborts when `ember_trace` says all Meta spend passed STOP_USD.
"""
import concurrent.futures
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["PP_TRACE_PURPOSE"] = "vision critique 2026-12-01"
import meta_client as m  # noqa: E402
import ember_trace  # noqa: E402

MODEL = "muse-ember-1.0"
LOG = os.path.join(ROOT, "knowledge", "polish_ember_log_spend.md")
RAW = os.path.join(ROOT, "knowledge", "ember_spend_vision.json")
OUT = os.path.join(ROOT, "knowledge", "EMBER-VISION-CRITIQUE-2026-12-01.md")
STOP_USD = 9.0

SHEET_PROMPT = (
    "You are a veteran NES pixel artist reviewing enemy battle sprites for a comic JRPG set in "
    "modern Southampton, England. The image shows three candidate battle sprites for a pedestrian "
    "character called '%s', labelled A, B and C, on a dark blue backdrop. The game runs at 256x240 "
    "with four colours per sprite. Reply as a plain text numbered list of exactly 6 lines, no "
    "markdown, no JSON. Line 1: BEST: letter, then one short reason. Lines 2 to 6: a concrete fix "
    "for the best candidate (pixels, colours, outline, silhouette, a missing prop, anatomy, "
    "readability at small size). Tone examples of the style of fix wanted: "
    "1. BEST: C, the tote bag reads as a bag. "
    "2. Darken the outline on the left arm; it vanishes into the blue backdrop. "
    "3. Remove the stray grey pixels above the head; they read as noise. "
    "4. Give the hood a two pixel highlight so the head separates from the torso. "
    "5. Make the feet wider so the sprite stands on the ground line.")

SHOT_PROMPT = (
    "You are a veteran NES game designer reviewing one screenshot (%s) from an 8-bit JRPG called "
    "Primordial Paradox, set in modern Southampton with Greek gods reincarnated as English people. "
    "Reply as a plain text numbered list of exactly 5 lines, no markdown, no JSON. Line 1: what the "
    "screen shows in one sentence. Lines 2 to 5: concrete, fixable problems or polish ideas "
    "(readability, text box clipping, palette clashes, empty space, UI alignment, sprite scale). "
    "Tone examples: "
    "1. A battle screen with a sailor enemy and a bullet box. "
    "2. The enemy name overlaps the HP bar by two pixels; move the name up one row. "
    "3. The soul heart is the same red as the bullets; give bullets a pale outline. "
    "4. Large empty strip above the enemy; raise the sprite or add a wave line. "
    "5. The command menu text is cramped; add one pixel of spacing between rows.")


def pretty(name):
    return name.replace("ped_", "").replace("_sheet.png", "").replace("_", " ")


def spend_ok():
    total = ember_trace.competition_ember_usd()
    return total < STOP_USD, total


def targets():
    jobs = []
    for f in sorted(glob.glob(os.path.join(ROOT, "out", "sprites_gen", "ped_*_sheet.png"))):
        jobs.append(("sheet", f, SHEET_PROMPT % pretty(os.path.basename(f))))
    seen = set()
    shots = sorted(glob.glob("D:/Temp/ped_*.png"))
    shots += ["D:/Temp/calm_sheet.png", "D:/Temp/probe_sheet.png"]
    extra = sorted(glob.glob("D:/Temp/calm_*.png"))[1::6] + sorted(glob.glob("D:/Temp/probe_*.png"))[::12]
    for f in shots + extra:
        if not os.path.isfile(f):
            continue
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        jobs.append(("shot", f, SHOT_PROMPT % os.path.basename(f)))
    return jobs


def run_one(job):
    kind, path, prompt = job
    try:
        text = m.vision(prompt, path, model=MODEL)
        return {"kind": kind, "file": path.replace("\\", "/"), "prompt": prompt, "reply": text}
    except Exception as exc:  # noqa: BLE001
        return {"kind": kind, "file": path.replace("\\", "/"), "prompt": prompt,
                "error": m.redact(str(exc))[:200]}


def main():
    ok, total = spend_ok()
    if not ok:
        print("stop: spend %.4f passed %.1f" % (total, STOP_USD))
        return 1
    jobs = targets()
    print("jobs", len(jobs))
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for r in pool.map(run_one, jobs):
            results.append(r)
    with open(RAW, "w", encoding="utf-8", newline="\n") as h:
        json.dump(results, h, indent=2)
    lines = ["# Ember vision critique, 2026-12-01", "",
             "Model muse-ember-1.0 vision, plain text lists. Raw replies in knowledge/ember_spend_vision.json.", ""]
    log = ["", "# Spend batch (a): vision critique 2026-12-01", ""]
    for r in results:
        name = os.path.basename(r["file"])
        lines.append("## %s (%s)" % (name, r["kind"]))
        lines.append("")
        lines.append(r.get("reply") or ("ERROR " + r.get("error", "")))
        lines.append("")
        log.append("## vision %s" % name)
        log.append("Prompt: %s" % r["prompt"][:160].replace("\n", " "))
        log.append("Reply: %s" % (r.get("reply") or "ERROR").replace("\n", " | ")[:600])
        log.append("")
    with open(OUT, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(lines))
    with open(LOG, "a", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(log))
    errs = sum(1 for r in results if "error" in r)
    print("done", len(results), "errors", errs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
