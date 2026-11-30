"""Before and after Ember scores for the 4 colour character art pass (2026-12-01).

Before = the .bak-20261201-charart3 copy of each overworld sheet, after = the current sheet. Each is upscaled 6x on a
mid grey backdrop (transparent pixels would otherwise be invisible) into the scratch folder and scored with
tools/ember_score.py (sprite rubric, 5 votes, median). Writes knowledge/EMBER-ART-SCORES-2026-12-01.md.
"""
import concurrent.futures
import json
import os
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ember_score as S  # noqa: E402

CH = os.path.join(ROOT, "game", "sprites_src", "chars")
NAMES = ["hadrian_ow_v2", "konrad_ow_v2", "percy_ow_v2", "sailor_ow_v2", "uriel_ow_v2", "zander_ow_v2", "zeus_ow_walk8"]
TMP = tempfile.mkdtemp(prefix="ember_art_")


def prep(src, name):
    im = Image.open(src).convert("RGBA")
    big = im.resize((im.width * 6, im.height * 6), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (96, 96, 96, 255))
    bg.alpha_composite(big)
    out = os.path.join(TMP, name + ".png")
    bg.convert("RGB").save(out)
    return out, im.size


def job(name):
    after_src = os.path.join(CH, name + ".png")
    before_src = after_src + ".bak-20261201-charart3"
    res = {"name": name}
    ctx = ("overworld walking sheet of the character %s, frames in a row (down, up, side walk cycle), shown 6x on grey; "
           "NES rule: head tiles and body tiles each use their own 3 colour sprite palette" % name.split("_")[0])
    for tag, src in (("before", before_src), ("after", after_src)):
        path, size = prep(src, name + "_" + tag)
        res[tag] = S.score_image(path, "sprite", 5, ctx, "art scores before after 2026-12-01")
        res["size"] = size
    return res


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(job, NAMES))
    json.dump(rows, open(os.path.join(ROOT, "knowledge", "ember_art_scores_20261201.json"), "w", encoding="utf-8", newline="\n"), indent=2)
    out = ["# Ember art scores, before and after the 4 colour character pass (2026-12-01)", "",
           "Source of the change: knowledge/CHAR-ART-4COLOUR-2026-12-01.md. Before = `*.bak-20261201-charart3`, after = current "
           "`game/sprites_src/chars/*.png`; 6x upscaled on grey, 5 votes, median, `tools/ember_score.py` sprite rubric. "
           "Scores are the model's, 1 to 10; spread is max minus min across votes. Not applied to anything.", "",
           "| sheet | before overall | after overall | change |", "| --- | --- | --- | --- |"]
    for r in rows:
        b, a = r["before"]["overall"], r["after"]["overall"]
        out.append("| %s | %s | %s | %s |" % (r["name"], b, a, round((a or 0) - (b or 0), 2) if a is not None and b is not None else "n/a"))
    valid = [r for r in rows if r["before"]["overall"] is not None and r["after"]["overall"] is not None]
    if valid:
        mb = sum(r["before"]["overall"] for r in valid) / len(valid)
        ma = sum(r["after"]["overall"] for r in valid) / len(valid)
        out += ["", "Mean over %d sheets: before %.2f, after %.2f." % (len(valid), mb, ma)]
    for r in rows:
        out += ["", "## " + r["name"], ""]
        for tag in ("before", "after"):
            x = r[tag]
            out.append("%s: %s" % (tag, ", ".join("%s %s" % kv for kv in x["median"].items())))
        out.append("Fixes still asked for on the after sheet:")
        out += ["- " + f for f in r["after"]["fixes"]]
    out += ["", "Environment and map art: no new map renders had landed when this ran; run `python tools/ember_score.py IMG --rubric environment --votes 5` "
            "on them when they do."]
    text = "\n".join(out).replace("\u2014", ";").replace("\u2013", ",") + "\n"
    open(os.path.join(ROOT, "knowledge", "EMBER-ART-SCORES-2026-12-01.md"), "w", encoding="utf-8", newline="\n").write(text)
    print(text[:900])


if __name__ == "__main__":
    main()
