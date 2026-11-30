"""Deep passes at high reasoning: 5 vote sheet scoring, intro and credits critique, README pitch drafts."""
import concurrent.futures
import glob
import json
import os
import sys

os.environ["PP_META_REASONING"] = "high"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ember_score as S  # noqa: E402
import meta_client as m  # noqa: E402

MODEL = "muse-ember-1.0"
K = os.path.join(ROOT, "knowledge")


def ask(p, purpose):
    os.environ["PP_TRACE_PURPOSE"] = purpose
    return m.chat([{"role": "user", "content": p}], model=MODEL)


def deep_sheets():
    jobs = []
    for f in sorted(glob.glob(os.path.join(ROOT, "out", "sprites_gen", "ped_*_sheet.png"))):
        name = os.path.basename(f).replace("ped_", "").replace("_sheet.png", "").replace("_", " ")
        jobs.append((f, "three candidate NES battle sprites A, B, C of a Southampton pedestrian: %s. Say which letter "
                     "each fix applies to." % name))
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        res = list(pool.map(lambda j: S.score_image(j[0], "sprite", 5, j[1], "deep sheet scoring 2026-12-01"), jobs))
    json.dump(res, open(os.path.join(K, "ember_spend_deep_sheets.json"), "w", encoding="utf-8", newline="\n"), indent=2)
    out = ["# Ember deep sheet scoring, 2026-12-01", "",
           "5 independent passes at high reasoning, median scores, fixes that two or more passes agreed on. Model "
           "output, unreviewed.", ""]
    for r in sorted(res, key=lambda r: (r["overall"] or 0)):
        out.append("## %s overall %s" % (os.path.basename(r["image"]), r["overall"]))
        out.append("scores: " + ", ".join("%s %s (spread %s)" % (k, v, r["spread"].get(k)) for k, v in r["median"].items()))
        out += ["- " + f for f in r["fixes"]]
        out.append("")
    open(os.path.join(K, "EMBER-VISION-DEEP-2026-12-01.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    return len(res)


def intro_credits():
    intro = json.load(open(os.path.join(ROOT, "data", "intro_text.json"), encoding="utf-8"))["beats"]
    cred = json.load(open(os.path.join(ROOT, "data", "credits.json"), encoding="utf-8"))["roll"]["sections"]
    body = "INTRO BEATS (32 columns, capitals):\n" + "\n".join(" / ".join(b) for b in intro)
    body += "\n\nCREDITS ROWS (30 columns):\n" + "\n".join(
        "%s: %s" % (s["id"], " | ".join(r.get("text", "") for r in s["rows"])) for s in cred)
    outs = []
    for lens in ("tone and comic timing", "clarity for a judge who has never seen the game",
                 "consistency of voice with an all caps alien voice used for possessed bosses"):
        outs.append((lens, ask("A comic NES JRPG about Greek gods reincarnated in modern Southampton, England. Critique "
                               "its intro and credits text for %s. Plain text numbered list of 6 concrete suggestions, "
                               "each quoting the line it changes and giving replacement text within the column "
                               "limits, ranked by value; no markdown, no dashes.\n%s" % (lens, body),
                               "intro and credits critique 2026-12-01")))
    syn = ask("Merge these three critiques of the intro and credits into one ranked list of the 8 best, clearest "
              "changes (quote old line, new line). Plain text, no dashes.\n\n" +
              "\n\n".join("[%s]\n%s" % o for o in outs), "intro and credits critique 2026-12-01")
    open(os.path.join(K, "EMBER-INTRO-CREDITS-CRITIQUE-2026-12-01.md"), "w", encoding="utf-8", newline="\n").write(
        "# Intro and credits critique, 2026-12-01 (Muse Ember, high reasoning, nothing applied)\n\n"
        "Intro beats are pinned by tests and caps, credits by data checks; a person decides.\n\n## Merged\n\n" + syn + "\n\n" +
        "\n\n".join("## Raw: %s\n\n%s" % o for o in outs) + "\n")


def pitch():
    facts = open(os.path.join(K, "EMBER-TRACE-SUMMARY.md"), encoding="utf-8").read()
    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()[:7000]
    txt = ask("Write a README-ready section titled 'How Muse Ember was used' for a Meta hackathon submission of the "
              "game described below. Use ONLY these verifiable facts, quote the numbers exactly, state limits honestly "
              "(replayed answers, failing tests, remaining balance read from the dashboard), and name concrete jobs: "
              "dialogue drafting and judged selection with human review, sprite and screenshot vision critique, boss "
              "pattern tables checked by the data validator's simulation, a shared scoring CLI tools/ember_score.py. "
              "Plain text paragraphs and a short bullet list, no dashes, under 350 words.\n\nTRACE FACTS:\n" + facts +
              "\n\nREADME EXCERPT:\n" + readme, "README pitch draft 2026-12-01")
    open(os.path.join(K, "EMBER-README-SECTION-DRAFT-2026-12-01.md"), "w", encoding="utf-8", newline="\n").write(
        "# README section draft, 2026-12-01 (Muse Ember draft, check every number before use)\n\n" + txt + "\n")


if __name__ == "__main__":
    print("sheets", deep_sheets())
    intro_credits()
    pitch()
    print("done")
