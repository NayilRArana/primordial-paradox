#!/usr/bin/env python3
"""audit_gml_calls.py: mechanical GML call check (2026-12-01): every pp_* call names a defined function and
passes a legal number of arguments. Strings and comments are blanked first. Exit 1 on any finding.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def gml_files():
    for dirpath, _d, files in os.walk(os.path.join(ROOT, "game", "scripts")):
        for f in files:
            if f.endswith(".gml"):
                yield os.path.join(dirpath, f)


def blank(text):
    text = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)
    out = []
    for line in text.split("\n"):
        i, res, q = 0, [], None
        while i < len(line):
            c = line[i]
            if q:
                if c == "\\" and i + 1 < len(line):
                    res.append("xx")
                    i += 2
                    continue
                res.append("x" if c != q else "x")
                if c == q:
                    q = None
            elif c in "\"'":
                q = c
                res.append("x")
            elif c == "/" and line[i:i + 2] == "//":
                break
            else:
                res.append(c)
            i += 1
        out.append("".join(res))
    return "\n".join(out)


def split_args(text, start):
    """text[start] is just after '('. Returns (arg count, end index) with nesting respected."""
    depth, n, i, seen = 1, 0, start, False
    while i < len(text) and depth:
        c = text[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                break
        elif c == "," and depth == 1:
            n += 1
        elif not c.isspace():
            seen = True
        i += 1
    return (n + 1 if seen else 0), i


def run():
    defs, texts = {}, {}
    for p in gml_files():
        raw = open(p, "r", encoding="utf-8-sig", errors="replace").read()
        t = blank(raw)
        texts[os.path.relpath(p, ROOT).replace("\\", "/")] = t
        for m in re.finditer(r"(?m)^function\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)", t):
            params = [x.strip() for x in m.group(2).split(",") if x.strip()]
            req = len([x for x in params if "=" not in x])
            defs[m.group(1)] = (req, len(params))
    problems = []
    for name, t in texts.items():
        for m in re.finditer(r"(?<![A-Za-z0-9_.$])(pp_[a-z0-9_]+)\s*\(", t):
            fn = m.group(1)
            line = t.count("\n", 0, m.start()) + 1
            head = t[max(0, t.rfind("\n", 0, m.start())):m.start()]
            if re.search(r"function\s*$", head):
                continue
            if fn not in defs:
                problems.append("%s:%d: call to undefined %s" % (name, line, fn))
                continue
            n, _ = split_args(t, m.end())
            lo, hi = defs[fn]
            if n < lo or n > hi:
                problems.append("%s:%d: %s called with %d argument(s), defined with %d..%d" % (name, line, fn, n, lo, hi))
    return problems, len(defs)


if __name__ == "__main__":
    probs, n = run()
    for p in probs:
        print(p)
    print("audit_gml_calls: %d function(s), %d problem(s)" % (n, len(probs)))
    sys.exit(1 if probs else 0)
