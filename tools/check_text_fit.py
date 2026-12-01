#!/usr/bin/env python3
"""check_text_fit.py: every string in data/ against the box that draws it (card NPCSPR, 2026-12-01).

Rules live in data/ui_text_limits.json (the single source of truth). A box is a column count at 8 px per glyph. A string
fails when it is wider than its box, needs more rows than the box has, or uses a glyph the font sheet does not have.
Usage: python tools/check_text_fit.py [--json] ; exit 1 when any offender exists. Imported by tests/test_text_fit.py and
by tools/qa_gate.py (audit stage)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def wrap_rows(text, cols):
    """Greedy word wrap, the same rule as pp_font_wrap in game/scripts/pp_font/pp_font.gml."""
    rows, row = [], ""
    for word in text.split():
        while len(word) > cols:
            if row:
                rows.append(row)
                row = ""
            rows.append(word[:cols])
            word = word[cols:]
        if not row:
            row = word
        elif len(row) + 1 + len(word) <= cols:
            row += " " + word
        else:
            rows.append(row)
            row = word
    rows.append(row)
    return rows


def expand(text, ph):
    for k, v in ph.items():
        text = text.replace(k, v)
    return text


def walk(node, parts):
    """Yield (where, string) for a path like a[].b.*[] ; '*' means every key of a dict."""
    if not parts:
        if isinstance(node, str):
            yield "", node
        elif isinstance(node, list):
            for i, v in enumerate(node):
                for w, s in walk(v, []):
                    yield "[%d]%s" % (i, w), s
        return
    head, rest = parts[0], parts[1:]
    if head == "[]":
        if isinstance(node, list):
            for i, v in enumerate(node):
                for w, s in walk(v, rest):
                    yield "[%d]%s" % (i, w), s
    elif head == "*":
        if isinstance(node, dict):
            for k, v in node.items():
                for w, s in walk(v, rest):
                    yield ".%s%s" % (k, w), s
    elif isinstance(node, dict) and head in node:
        for w, s in walk(node[head], rest):
            yield "." + head + w, s


def split_path(path):
    return [p for p in re.findall(r"\*|\[\]|[A-Za-z_0-9]+", path)]


def check():
    rules = load("data/ui_text_limits.json")
    glyphs = set(load("data/ui_layouts.json")["font"]["glyphs"])
    ph = rules["placeholders"]
    out, count = [], 0
    for src in rules["sources"]:
        box = rules["boxes"][src["box"]]
        cols, lines, wrap = box["cols"], box["lines"], box["wrap"]
        data = load(src["file"])
        parts = split_path(src["path"])
        for where, s in walk(data, parts):
            count += 1
            t = expand(s, ph)
            ref = "%s %s%s" % (src["file"], src["path"].split("[")[0], where)
            if wrap:
                n = len(wrap_rows(t, cols))
                if n > lines:
                    out.append((src["box"], ref, s, "%d rows, box has %d x %d cols" % (n, lines, cols)))
            elif len(t) > cols:
                out.append((src["box"], ref, s, "%d glyphs, box has %d" % (len(t), cols)))
            bad = sorted({c for c in t if c not in glyphs})
            if bad:
                out.append((src["box"], ref, s, "glyphs not in the font: %s" % "".join(bad)))
    return out, count


def main():
    out, count = check()
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1))
    else:
        for box, ref, s, why in out:
            print("TEXTFIT %s | %s | %s | %r" % (box, ref, why, s[:70]))
        print("check_text_fit: %d strings checked, %d offender(s)" % (count, len(out)))
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
