"""Overworld character art loop: score candidate sheets (3 votes, median) and propose 4 colour palettes.

    python tools/ember_char_loop.py --character ZANDER --candidates a.png b.png c.png [--facts "text"] [--out F.md]

For each candidate image: ember_score (sprite rubric, 3 votes, median) with the character as context. Then one
plain text call asks Ember for 3 four colour palettes (NES palette hex index such as $16, one outline plus three fills)
that fit the character, given the best candidate's critique. Output markdown for the art agent; a person applies it.
Calls are logged to knowledge/ember_usage.jsonl with the purpose "char loop <name>".
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ember_score as S  # noqa: E402
import meta_client as m  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--character", required=True)
    ap.add_argument("--candidates", nargs="+", required=True)
    ap.add_argument("--facts", default="a 16x16 overworld walking sprite, four colours: one outline and three fills, NES palette")
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    purpose = "char loop %s" % a.character
    ctx = "overworld sprite of %s, %s" % (a.character, a.facts)
    results = [S.score_image(p, "sprite", 3, ctx, purpose) for p in a.candidates]
    results.sort(key=lambda r: -(r["overall"] or 0))
    best = results[0]
    os.environ["PP_TRACE_PURPOSE"] = purpose
    pal = m.chat([{"role": "user", "content":
                   "A comic NES JRPG set in modern Southampton, England. Character: %s (%s). The best candidate was "
                   "critiqued like this: %s. Propose 3 alternative four colour palettes (one dark outline plus three "
                   "fills) using NES palette indexes written like $16, each with one line on why it reads on a grey "
                   "pavement and a brick wall. Plain numbered list, no markdown, no dashes."
                   % (a.character, a.facts, " ".join(best["fixes"]))}], model=S.MODEL)
    lines = ["# Character loop: %s" % a.character, ""]
    for r in results:
        lines.append("## %s overall %s" % (r["image"], r["overall"]))
        lines.append("scores (median of %d): %s" % (r["votes"], ", ".join("%s %s" % kv for kv in r["median"].items())))
        lines += ["- " + f for f in r["fixes"]]
        lines.append("")
    lines += ["## Palette proposals (model output)", "", pal, ""]
    text = "\n".join(lines)
    if a.out:
        open(a.out, "w", encoding="utf-8", newline="\n").write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
