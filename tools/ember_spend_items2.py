"""Item description pass: 5 candidates, 3 judge votes (current text included, shuffled), proposals file only.

A person reads the unanimous winners before anything is applied. Limit: 58 characters, plain ASCII, no dashes.
"""
import concurrent.futures
import json
import os
import random
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["PP_TRACE_PURPOSE"] = "item description draft and judge 2026-12-01"
import meta_client as m  # noqa: E402

MODEL = "muse-ember-1.0"
LIM = 58
BAD = re.compile("[\u2013\u2014]|--| - ")


def ask(p):
    return m.chat([{"role": "user", "content": p}], model=MODEL)


def ok(s):
    return 8 <= len(s) <= LIM and all(32 <= ord(c) < 127 for c in s) and not BAD.search(s)


def one(it):
    ctx = ("Comic NES JRPG in modern Southampton, England, deadpan British humour, light and safe. Item: %s. "
           "Kind: %s. What it does: %s. Current menu description: %s. Voice examples from other items: "
           "'Carbs on carbs. The student way.' / 'Two sugars. No discussion.' / 'Made in Scotland from girders.' "
           % (it.get("name"), it.get("kind"), " ".join(it.get("use_lines") or []) or it.get("attack_line", ""),
              it["description"]))
    r = ask(ctx + "Write 5 alternative menu descriptions, each at most %d characters, plain ASCII, no dashes, "
            "as a plain numbered list 1 to 5 and nothing else. Keep it true to what the item does." % LIM)
    cands = []
    for x in r.splitlines():
        mo = re.match(r"^\d+[.)]\s*(.+)$", x.strip())
        if mo and ok(mo.group(1).strip()) and mo.group(1).strip() != it["description"]:
            cands.append(mo.group(1).strip())
    if not cands:
        return {"id": it["id"], "old": it["description"], "new": None}
    opts = [it["description"]] + cands
    votes = Counter()
    for j in range(3):
        order = list(range(len(opts)))
        random.Random("%s%d" % (it["id"], j)).shuffle(order)
        body = "\n".join("%d. %s" % (i + 1, opts[o]) for i, o in enumerate(order))
        rr = ask("Pick the funniest, most characterful menu description for item '%s' in a comic Southampton JRPG "
                 "(dry, short, true to the item, never cut off mid word). Reply with a final line exactly like "
                 "'BEST: 2'.\n%s" % (it.get("name"), body))
        mo = re.search(r"BEST:\s*(\d+)", rr)
        if mo and 0 < int(mo.group(1)) <= len(opts):
            votes[order[int(mo.group(1)) - 1]] += 1
    top, n = votes.most_common(1)[0] if votes else (0, 0)
    return {"id": it["id"], "old": it["description"], "new": opts[top] if (top != 0 and n >= 2) else None,
            "votes": n, "candidates": cands}


def main():
    items = [i for i in json.load(open(os.path.join(ROOT, "data", "items.json"), encoding="utf-8"))["items"]
             if "description" in i]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        res = list(pool.map(one, items))
    with open(os.path.join(ROOT, "knowledge", "ember_spend_items2.json"), "w", encoding="utf-8", newline="\n") as h:
        json.dump(res, h, indent=2)
    for r in res:
        if r.get("new"):
            print(r["id"], "|", r["old"], "=>", r["new"], r["votes"])
    print("winners", sum(1 for r in res if r.get("new")), "of", len(res))


if __name__ == "__main__":
    main()
