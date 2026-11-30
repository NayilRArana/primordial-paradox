"""Targeted extraction from saved competitor READMEs: models table rows, demo/video lines, proof lines."""
import os
import re
import sys

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "readmes")
KEYS = re.compile(r"(muse|sam[\s\-]?3|glimmer|llama|demo|video|youtube|loom|commit|live run|measured|copyright|licen[cs]e)", re.I)

for name in sys.argv[1:]:
    path = os.path.join(DOCS, name.replace("/", "__") + ".md")
    if not os.path.exists(path):
        print("missing", path)
        continue
    txt = open(path, encoding="utf-8", errors="replace").read()
    lines = txt.splitlines()
    print("\n########## %s (%d lines, %d words)" % (name, len(lines), len(txt.split())))
    shown = 0
    for ln in lines:
        s = ln.strip()
        if not s or len(s) < 25:
            continue
        if KEYS.search(s):
            print("  |", s[:230])
            shown += 1
            if shown >= 22:
                break
