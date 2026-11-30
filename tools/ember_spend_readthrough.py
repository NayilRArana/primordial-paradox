"""Full read-through of data/dialogue/all.json for tone, one pass in chunks, proposals only.

Ember acts as editor: per chunk it lists lines it would change as `ID | LINE NUMBER | NEW TEXT | WHY`
in plain text. A proposal survives only if it passes the box limits (28 columns, starts '* ' when the old line
did, ASCII, no dashes, same line count) and 3 judge votes prefer it to the current line in context.
All caps alien speech (speaker percy or morgan, or any line that is all capitals) is excluded from the input.
Writes knowledge/ember_spend_readthrough.json; a person reads before apply.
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
os.environ["PP_TRACE_PURPOSE"] = "dialogue tone read-through 2026-12-01"
import meta_client as m  # noqa: E402

MODEL = "muse-ember-1.0"
BAD = re.compile("[\u2013\u2014]|--")
CTX = ("Game: comic NES JRPG, modern Southampton, Greek gods reincarnated as English people, deadpan British "
       "humour. Boxes are 3 lines of at most 28 characters. ")


def ask(p):
    return m.chat([{"role": "user", "content": p}], model=MODEL)


def is_caps(row):
    ls = [l for l in row.get("lines", [])]
    if row.get("speaker") in ("percy", "morgan"):
        return True
    return any(len(re.findall(r"[A-Za-z]", l)) > 6 and l == l.upper() for l in ls)


def pages(row):
    if "lines" in row:
        return [row["lines"]]
    return [p.get("lines", []) for p in row.get("pages", [])]


def fmt(row):
    return "[%s] %s" % (row["id"], " // ".join(" / ".join(p) for p in pages(row)))


def chunk_job(args):
    rows = args
    text = "\n".join(fmt(r) for r in rows)
    r = ask(CTX + "You are the line editor. Below are dialogue rows as [id] line / line / line (pages separated by //). "
            "Find lines that are flat, off tone, repetitive across rows, or clumsy, and propose a better "
            "replacement for AT MOST 6 of them, only clear wins. Reply as plain lines in exactly this form: "
            "ID | LINE NUMBER (1 based, counting across pages) | NEW TEXT (starts with '* ', at most 28 "
            "characters, ASCII, no dashes) | WHY. Nothing else. Example: ship_rail_note | 2 | * A sailor blocks "
            "the hatch. | clearer.\n" + text)
    out = []
    byid = {x["id"]: x for x in rows}
    for ln in r.splitlines():
        parts = [p.strip() for p in ln.split("|")]
        if len(parts) < 4 or parts[0] not in byid or not parts[1].isdigit():
            continue
        row = byid[parts[0]]
        flat = [l for p in pages(row) for l in p]
        n = int(parts[1]) - 1
        new = parts[2]
        if not (0 <= n < len(flat)) or len(new) > 28 or BAD.search(new) or not all(32 <= ord(c) < 127 for c in new):
            continue
        if flat[n].startswith("* ") and not new.startswith("* "):
            continue
        out.append({"id": parts[0], "line": n, "old": flat[n], "new": new, "why": parts[3][:100], "context": fmt(row)})
    return out


def judge(p):
    opts = [p["old"], p["new"]]
    votes = 0
    for j in range(3):
        order = [0, 1]
        random.Random("%s%d" % (p["id"], j)).shuffle(order)
        rr = ask(CTX + "Row: %s\nWhich version of line %d is better (funnier, in tone, not cut off)? 1. %s 2. %s "
                 "Reply with a final line exactly like 'BEST: 1'." % (p["context"], p["line"] + 1,
                                                                     opts[order[0]], opts[order[1]]))
        mo = re.search(r"BEST:\s*([12])", rr)
        if mo and order[int(mo.group(1)) - 1] == 1:
            votes += 1
    p["votes"] = votes
    return p


def main():
    d = json.load(open(os.path.join(ROOT, "data", "dialogue", "all.json"), encoding="utf-8"))["dialogue"]
    rows = [r for r in d if not is_caps(r)]
    # ped and police rows already had a pass; read them in the chunks too but they are a minority of edits
    chunks = [rows[i:i + 25] for i in range(0, len(rows), 25)]
    print("rows", len(rows), "chunks", len(chunks))
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        props = [p for res in pool.map(chunk_job, chunks) for p in res]
        props = list(pool.map(judge, props))
    with open(os.path.join(ROOT, "knowledge", "ember_spend_readthrough.json"), "w", encoding="utf-8", newline="\n") as h:
        json.dump(props, h, indent=2)
    for p in props:
        if p["votes"] == 3:
            print(p["id"], p["line"] + 1, "|", p["old"], "=>", p["new"], "|", p["why"])
    print("proposals", len(props), "unanimous", sum(1 for p in props if p["votes"] == 3))


if __name__ == "__main__":
    main()
