"""Design critique of the whole game loop against the hackathon criteria: 5 independent Ember passes, then a merge ranked by
how many passes raised each fix. Output knowledge/EMBER-DESIGN-CRITIQUE-2026-12-01.md."""
import concurrent.futures
import os
import sys

os.environ["PP_META_REASONING"] = "medium"
os.environ["PP_TRACE_PURPOSE"] = "design critique 5 votes 2026-12-01"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import meta_client as m  # noqa: E402
import ember_spend_docs as D  # noqa: E402

README = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()[:6500]
RUBRIC = ("Judging criteria: Impact 30 points, Use of Meta AI tooling 25 (Muse Ember is required; a prompt and token trace "
          "with amount spent), Technical depth 20, Demo 25. Constraints from the owner: the dealer and comic substance items "
          "STAY; Percy and Morgan speak in all caps alien voice; 10 USD Ember cap.")
LENSES = ["a first time player's 10 minute loop (explore, fight, talk, spare or kill, shop)",
          "the moral choice and its consequences (kill tiers, fear, calm quay, police heat)",
          "how convincingly Muse Ember is BUILT ON rather than bolted on, and what more real build work Ember could do",
          "the 3 minute demo and the first 60 seconds hook",
          "engineering credibility: tests, validators, honesty about failures, reproducibility"]


def one(lens):
    return m.chat([{"role": "user", "content": D.FACTS + "\n" + RUBRIC + "\nREADME excerpt:\n" + README +
                    "\n\nCritique the whole game design against the criteria with the focus: " + lens +
                    ". Reply as a plain numbered list of exactly 8 fixes ordered by points gained per hour, each one line: "
                    "FIX | criterion lifted | rough hours | risk if skipped. Concrete and specific to this game; no markdown, "
                    "no dashes."}], model="muse-ember-1.0")


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        votes = list(pool.map(one, LENSES))
    merged = m.chat([{"role": "user", "content": "Five independent critiques of a game follow. Merge them into ONE prioritised fix "
                      "list of 12 items, ranked by how many critiques raised the item and by value per hour; for each give "
                      "the vote count (x of 5), criterion lifted, hours, and the first concrete step. Plain text, no markdown, "
                      "no dashes.\n\n" + "\n\n".join("[critique %d: %s]\n%s" % (i + 1, l, v) for i, (l, v) in enumerate(zip(LENSES, votes)))}],
                    model="muse-ember-1.0")
    out = "# Design critique against the judging criteria, 2026-12-01 (Muse Ember, 5 passes, unreviewed model output)\n\n"
    out += "## Merged prioritised fix list\n\n" + merged + "\n\n"
    for l, v in zip(LENSES, votes):
        out += "## Pass: %s\n\n%s\n\n" % (l, v)
    open(os.path.join(ROOT, "knowledge", "EMBER-DESIGN-CRITIQUE-2026-12-01.md"), "w", encoding="utf-8", newline="\n").write(out)
    print("done")


if __name__ == "__main__":
    main()
