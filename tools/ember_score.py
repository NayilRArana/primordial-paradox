"""One shared Muse Ember image judge for every art lane (2026-12-01).

    python tools/ember_score.py IMG [IMG ...] [--rubric sprite|environment|animation|screenshot]
        [--votes 3] [--context "what the image is meant to be"] [--purpose LABEL] [--out FILE]

Prints JSON: for each image the median score (1 to 10) per criterion over N independent passes, the
mean spread, and the fixes that two or more passes agreed on (else the pass-1 fixes), so the noise of
one pass is cut. Plain text answers are parsed (JSON requests fail on Ember). Every call is logged to
knowledge/ember_usage.jsonl by tools/meta_client.py with PP_TRACE_PURPOSE set to --purpose.

Importable: score_image(path, rubric="sprite", votes=3, context="") returns the same dict.
Reasoning effort defaults to low here (PP_META_REASONING overrides); it bills as output tokens.
"""
import argparse
import concurrent.futures
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ.setdefault("PP_META_REASONING", "low")
import meta_client as m  # noqa: E402

MODEL = "muse-ember-1.0"
FACTS = (
    "Hard facts about this game: the screen is 256x240 pixels at NES scale. Colours must come from the "
    "NES palette (data/nes_palette.json); a sprite uses at most 3 colours plus transparency and one dark "
    "outline colour; a background tile row uses 4 colours per 16x16 attribute cell; the font is 8x8; "
    "battle sprites sit on a dark blue backdrop; the look is deadpan comic JRPG in modern Southampton, "
    "England (grey sky, brick, quay, gulls).")
RUBRICS = {
    "sprite": ["NES_READABILITY", "PALETTE_COHESION", "SILHOUETTE", "OUTLINE", "ANIMATION_POTENTIAL"],
    "environment": ["NES_READABILITY", "PALETTE_COHESION", "TILE_REPETITION", "DEPTH_AND_LAYERING",
                    "WALKABLE_CLARITY"],
    "animation": ["POSE_CLARITY", "FRAME_CONSISTENCY", "PALETTE_COHESION", "OUTLINE", "TIMING_SPACING"],
    "screenshot": ["NES_READABILITY", "PALETTE_COHESION", "UI_ALIGNMENT", "TEXT_CLIPPING", "COMPOSITION"],
}


def prompt_for(rubric, context, nonce):
    crit = RUBRICS[rubric]
    lines = "\n".join("%s: <integer 1 to 10>" % c for c in crit)
    return (
        "You are a strict veteran NES pixel artist and QA lead. %s\n%s\nJudge this image "
        "(pass %d of an independent panel; examine it freshly and do not hedge towards the middle). "
        "Reply in exactly this plain text format and nothing else, no markdown, no dashes:\n%s\n"
        "FIX 1: <a concrete, pixel level or colour specific fix naming the exact part of the image>\n"
        "FIX 2: <another, different, specific fix>\n"
        "FIX 3: <another, different, specific fix>\n"
        "Fixes must name a real part of THIS image (for example the left hand, the roof edge, the third "
        "window) and say what to change in pixels or colours; generic advice such as darken outlines or "
        "widen feet is not acceptable unless you can see that exact defect."
        % (FACTS, ("Context: " + context) if context else "", nonce, lines))


def parse(text, rubric):
    scores = {}
    for c in RUBRICS[rubric]:
        mo = re.search(r"%s\s*[:=]\s*(\d+)" % c, text, re.I)
        if mo:
            scores[c] = max(1, min(10, int(mo.group(1))))
    fixes = [x.strip() for x in re.findall(r"FIX\s*\d\s*[:.]\s*(.+)", text)]
    return scores, fixes


def score_image(path, rubric="sprite", votes=3, context="", purpose=""):
    if purpose:
        os.environ["PP_TRACE_PURPOSE"] = purpose
    else:
        os.environ.setdefault("PP_TRACE_PURPOSE", "ember_score %s" % rubric)

    def one(i):
        try:
            txt = m.vision(prompt_for(rubric, context, i + 1), path, model=MODEL)
            return parse(txt, rubric)
        except Exception as exc:  # noqa: BLE001
            return {}, ["ERROR " + m.redact(str(exc))[:120]]

    with concurrent.futures.ThreadPoolExecutor(max_workers=votes) as pool:
        passes = list(pool.map(one, range(votes)))
    med, spread = {}, {}
    for c in RUBRICS[rubric]:
        vals = [p[0][c] for p in passes if c in p[0]]
        if vals:
            med[c] = statistics.median(vals)
            spread[c] = max(vals) - min(vals)
    overall = round(statistics.mean(med.values()), 2) if med else None
    fixes = [f for p in passes for f in p[1] if not f.startswith("ERROR")]
    # keep fixes that overlap on at least two content words with another pass, else the first pass
    def words(s):
        return set(w for w in re.findall(r"[a-z]{4,}", s.lower()))
    agreed = []
    for i, f in enumerate(fixes):
        if any(j != i and len(words(f) & words(g)) >= 3 for j, g in enumerate(fixes)) and f not in agreed:
            agreed.append(f)
    top = (agreed or fixes)[:3]
    return {"image": path.replace("\\", "/"), "rubric": rubric, "votes": votes, "median": med,
            "spread": spread, "overall": overall, "fixes": top,
            "all_fixes": fixes[:9]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("images", nargs="+")
    ap.add_argument("--rubric", default="sprite", choices=sorted(RUBRICS))
    ap.add_argument("--votes", type=int, default=3)
    ap.add_argument("--context", default="")
    ap.add_argument("--purpose", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    results = []
    for p in a.images:
        results.append(score_image(p, a.rubric, a.votes, a.context, a.purpose))
    text = json.dumps(results if len(results) > 1 else results[0], indent=2)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as h:
            h.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
