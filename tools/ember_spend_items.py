"""Batch (b2) of the 2026-12-01 Ember spend: dealer greeting and item copy drafts.

Dealer greeting (quay_bloke_idle) gets 5 judged candidates; item description candidates go to a
proposals file only (item rows have their own checks, so a person decides). Plain text lists.
"""
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["PP_TRACE_PURPOSE"] = "dealer and item copy 2026-12-01"
import meta_client as m  # noqa: E402

MODEL = "muse-ember-1.0"


def ask(p):
    return m.chat([{"role": "user", "content": p}], model=MODEL)


def boxes(text, n=3, width=28):
    out = []
    for raw in text.splitlines():
        mo = re.match(r"^\d+[.)]\s*(.+)$", raw.strip())
        if not mo:
            continue
        parts = [p.strip() for p in mo.group(1).split(" / ")]
        parts = [p if p.startswith("* ") else "* " + p for p in parts]
        if len(parts) == n and all(len(p) <= width and all(32 <= ord(c) < 127 for c in p) for p in parts):
            out.append(parts)
    return out


def main():
    ctx = ("A comic NES JRPG set in modern Southampton, England (deadpan British humour). A shady "
           "dealer called the bloke by the bins stands near Town Quay and sells comic safe "
           "'substances' (lager, dodgy brownie, espresso). Current greeting box, three lines of at most "
           "28 characters each, every line starting '* ': Psst. Nice coat, eh? / Rain again, innit? / "
           "Chips smell lovely.")
    prompt = (ctx + " Write 8 alternative greeting boxes. Each alternative is exactly 3 lines, each at most "
              "28 characters including the leading '* ', joined by ' / ' on one numbered row. Plain "
              "numbered list only, no dashes. Tone examples: 1. * Psst. Nice coat, eh? / * Rain again, "
              "innit? / * Chips smell lovely. 2. * Alright mate. Not a cop? / * Good. Neither am I. / "
              "* Browse the bins. 3. * Everything fell off a van. / * Only the lager is cold. / * "
              "Cash, mate. Not cards.")
    cands = []
    for _ in range(2):
        cands += boxes(ask(prompt))
    uniq = []
    for c in cands:
        if c not in uniq:
            uniq.append(c)
    print("dealer candidates", len(uniq))
    votes = Counter()
    for j in range(3):
        shown = uniq[:]
        __import__("random").Random(j).shuffle(shown)
        body = "\n".join("%d. %s" % (i + 1, " / ".join(c)) for i, c in enumerate(shown))
        r = ask("Pick the funniest, most characterful greeting for a shady Southampton quayside dealer "
                "in a comic NES JRPG. Reply with a final line exactly like 'BEST: 3'.\n" + body)
        mo = re.search(r"BEST:\s*(\d+)", r)
        if mo and 0 < int(mo.group(1)) <= len(shown):
            votes[" / ".join(shown[int(mo.group(1)) - 1])] += 1
    print(votes.most_common(3))
    path = os.path.join(ROOT, "knowledge", "ember_spend_dealer.json")
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        json.dump({"candidates": [" / ".join(c) for c in uniq], "votes": votes}, h, indent=2)

    items = json.load(open(os.path.join(ROOT, "data", "items.json"), encoding="utf-8"))["items"]
    props = []
    for it in items:
        if "description" not in it:
            continue
        r = ask("A comic NES JRPG set in Southampton, England, deadpan British humour. Item: %s (%s). "
                "Current description: %s. Write 4 alternative one sentence descriptions, each under %d "
                "characters, as a plain numbered list, no dashes, plain ASCII. Tone examples: 1. Steel, "
                "wood, and thirty years of being the good one. 2. The lightning bolt that ends arguments. "
                "3. An unbreakable blade, grey as old weather."
                % (it.get("name"), it.get("kind"), it["description"], max(60, len(it["description"]) + 10)))
        alts = [re.sub(r"^\d+[.)]\s*", "", x.strip()) for x in r.splitlines() if re.match(r"^\d+[.)]", x.strip())]
        props.append({"id": it["id"], "name": it.get("name"), "current": it["description"], "alternatives": alts})
    path = os.path.join(ROOT, "knowledge", "ITEM-COPY-PROPOSALS-2026-12-01.md")
    lines = ["# Item description proposals, 2026-12-01 (Muse Ember, not applied)", "",
             "Unreviewed model output; pick by hand. Item rows have their own checks (tools/check_data.py).", ""]
    for p in props:
        lines.append("## %s (%s)" % (p["name"], p["id"]))
        lines.append("current: %s" % p["current"])
        for a in p["alternatives"]:
            lines.append("- %s" % a)
        lines.append("")
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(lines))
    with open(os.path.join(ROOT, "knowledge", "polish_ember_log_spend.md"), "a", encoding="utf-8", newline="\n") as h:
        h.write("\n# Spend batch (b2): dealer greeting and item copy 2026-12-01\n%d item rows drafted; "
                "see knowledge/ITEM-COPY-PROPOSALS-2026-12-01.md and ember_spend_dealer.json\n" % len(props))
    print("items", len(props))


if __name__ == "__main__":
    main()
