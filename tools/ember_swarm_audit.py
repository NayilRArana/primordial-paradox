#!/usr/bin/env python3
"""ember_swarm_audit.py: a swarm of cheap Muse Ember calls hunts bugs, a second swarm verifies them (2026-12-01).

Pass 1 (find): the codebase is cut into chunks (GML function by function, each data file by rows,
flag life cycles, the Python tools that generate data) and every chunk goes to Muse Ember as a plain
text question that wants a numbered list in one fixed line format. A thread pool of 12 to 16 workers
runs them; 429 and 5xx are retried with jittered backoff (meta_client also retries).
Pass 2 (verify): every finding is checked mechanically (the cited file exists, the line is inside it,
the cited symbol occurs near that line) and then by two more Ember calls on the real code region: a
refuter that tries to prove the claim false, and a scenario writer that must name the concrete
failing input. A finding is CONFIRMED only when both say REAL and the mechanical check holds.

Usage:
  python tools/ember_swarm_audit.py chunks              # count the chunks, no calls
  python tools/ember_swarm_audit.py pass1 [--limit N]   # find; resumable (knowledge/swarm_audit/pass1.jsonl)
  python tools/ember_swarm_audit.py pass2 [--limit N]   # verify; resumable (pass2.jsonl)
  python tools/ember_swarm_audit.py report              # knowledge/swarm_audit/confirmed.json and a summary
Environment: MODEL_API_KEY (read by meta_client, never printed). PP_TRACE_PURPOSE is forced to "swarm"
so every call is traced in knowledge/ember_usage.jsonl. SWARM_BUDGET_USD (default 3.6) stops new calls.
Calls run in PP_AI_MODE=live: nothing is written to data/ai_cache.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import random
import re
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.environ["PP_TRACE_PURPOSE"] = "swarm"
os.environ["PP_AI_MODE"] = "live"
os.environ.setdefault("PP_META_REASONING", "low")
os.environ.setdefault("PP_META_MAX_RETRIES", "5")

OUT = os.path.join(ROOT, "knowledge", "swarm_audit")
USAGE = os.path.join(ROOT, "knowledge", "ember_usage.jsonl")
WORKERS = int(os.environ.get("SWARM_WORKERS", "14"))
BUDGET = float(os.environ.get("SWARM_BUDGET_USD", "3.6"))
EM, EN = chr(0x2014), chr(0x2013)

FORMAT_RULES = """You are a strict code auditor. Find CONCRETE bugs only: a crash, a wrong result, a state that can never be reached, a value that is never set or never read, a reference to something that does not exist. Do not report style, naming, missing comments, or things that are merely unusual. Do not report a bug you cannot point at.
Answer as a plain numbered list, at most 8 items, one line per item, in exactly this format:
N. [H|M|L] FILE:LINE | symbol or id | one sentence saying what goes wrong and when
H = crash or data loss or a blocked story path, M = wrong behaviour a player can see, L = minor. LINE is the absolute line number printed at the start of the code line (or an id for data).
Examples of the format:
1. [H] game/scripts/pp_map/pp_map.gml:42 | _row.width | reads width on a struct that only has w, so it crashes when the map loads
2. [M] game/scripts/pp_shop/pp_shop.gml:310 | _i <= array_length(_inv) | off by one: the loop reads one past the end and shows an empty row
3. [H] data/encounters/all.json:quay_gull | flags_on_kill | sets quest_done but no scene or code ever reads quest_done, so the door never opens
4. [L] tools/gen_x.py:88 | open(path) | file is opened and never closed, leaks on error
If you find nothing real, answer exactly: NONE
"""

_lock = threading.Lock()
_spent = {"usd": 0.0, "checked": 0.0}


# ---------------------------------------------------------------- spend

def spent_usd():
    """Sum of swarm-purpose lines in the usage log, re-read at most every 3 seconds."""
    with _lock:
        now = time.time()
        if now - _spent["checked"] < 3:
            return _spent["usd"]
        _spent["checked"] = now
    total = 0.0
    try:
        with open(USAGE, "r", encoding="utf-8") as fh:
            for line in fh:
                if '"purpose": "swarm"' in line:
                    try:
                        total += float(json.loads(line).get("usd") or 0)
                    except ValueError:
                        pass
    except OSError:
        pass
    with _lock:
        _spent["usd"] = total
    return total


# ---------------------------------------------------------------- ember

def ask(prompt, tries=6):
    import meta_client
    last = None
    for attempt in range(tries):
        if spent_usd() >= BUDGET:
            raise RuntimeError("budget reached")
        try:
            return meta_client.chat([{"role": "user", "content": prompt}]).replace(EM, ", ").replace(EN, "-")
        except Exception as exc:  # noqa: BLE001 - one chunk failing must not stop the swarm
            last = exc
            text = str(exc)
            if "budget" in text:
                raise
            time.sleep(min(60, (2 ** attempt) + random.uniform(0, 2)))
    raise RuntimeError("gave up: %s" % str(last)[:200])


# ---------------------------------------------------------------- chunks

def read_lines(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
        return fh.read().split("\n")


def numbered(lines, start):
    return "\n".join("%d: %s" % (start + i, ln) for i, ln in enumerate(lines))


def glossary():
    """Key names of every data row type, so a read of a missing field is visible to the model."""
    def keys(rel, key):
        try:
            with open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as fh:
                rows = json.load(fh).get(key, [])
        except (OSError, ValueError):
            return []
        seen = []
        for r in rows:
            if isinstance(r, dict):
                for k in r:
                    if k not in seen:
                        seen.append(k)
        return seen
    parts = []
    for label, rel, key in (("enemy", "data/enemies/all.json", "enemies"), ("encounter", "data/encounters/all.json", "encounters"),
                            ("map (data row)", "data/maps/all.json", "maps"), ("scene", "data/scenes/all.json", "scenes"),
                            ("item", "data/items.json", "items"), ("power", "data/powers.json", "powers"),
                            ("pattern", "data/patterns/all.json", "patterns"), ("dialogue", "data/dialogue/all.json", "dialogue")):
        parts.append("%s fields: %s" % (label, ", ".join(keys(rel, key))))
    parts.append("The runtime map struct built by pp_map_load has its own short names (w, h, legend, ...) different from the data row (width, height, tile_legend).")
    return "\n".join(parts)


GLOSS = None


def function_index():
    idx = {}
    base = os.path.join(ROOT, "game", "scripts")
    for dirpath, _d, files in os.walk(base):
        for f in files:
            if f.endswith(".gml"):
                p = os.path.join(dirpath, f)
                for ln in read_lines(p):
                    m = re.match(r"function\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)", ln)
                    if m:
                        idx[m.group(1)] = m.group(2).strip()
    return idx


FUNCS = {}


def gml_chunks(merge=140, split=230, step=185, size=200, tag=""):
    out = []
    files = []
    for top in ("scripts", "objects"):
        for dirpath, _d, fs in os.walk(os.path.join(ROOT, "game", top)):
            for f in fs:
                if f.endswith(".gml"):
                    files.append(os.path.join(dirpath, f))
    for p in sorted(files):
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        lines = read_lines(p)
        starts = [i for i, ln in enumerate(lines) if re.match(r"function\s", ln)]
        bounds = []
        if not starts:
            bounds = [(0, len(lines))]
        else:
            if starts[0] > 0:
                bounds.append((0, starts[0]))
            for a, b in zip(starts, starts[1:] + [len(lines)]):
                bounds.append((a, b))
        # merge tiny pieces, split big ones with a 15 line overlap
        pieces, cur = [], None
        for a, b in bounds:
            if cur and (cur[1] - cur[0]) + (b - a) <= merge and cur[1] == a:
                cur = (cur[0], b)
            else:
                if cur:
                    pieces.append(cur)
                cur = (a, b)
        if cur:
            pieces.append(cur)
        final = []
        for a, b in pieces:
            while b - a > split:
                final.append((a, a + size))
                a = a + step
            final.append((a, b))
        for a, b in final:
            body = lines[a:b]
            if len([x for x in body if x.strip()]) < 3:
                continue
            out.append({"id": "gml%s:%s:%d" % (tag, rel, a + 1), "kind": "gml", "file": rel, "start": a + 1,
                        "text": numbered(body, a + 1)})
    return out


def data_chunks():
    out = []

    def load(rel):
        with open(os.path.join(ROOT, rel), "r", encoding="utf-8-sig") as fh:
            return json.load(fh)

    def dump(x, cap=9000):
        s = json.dumps(x, ensure_ascii=False, indent=None)
        return s if len(s) <= cap else s[:cap] + " ...[truncated]"

    def batches(rows, n):
        for i in range(0, len(rows), n):
            yield rows[i:i + n]

    pats = {p["id"]: p for p in load("data/patterns/all.json")["patterns"]}
    for rows in batches(load("data/enemies/all.json")["enemies"], 3):
        ctx = {p: pats.get(p) for r in rows for p in (r.get("patterns") or []) if p in pats}
        out.append({"id": "data:enemies:" + rows[0]["id"], "kind": "data", "file": "data/enemies/all.json",
                    "text": "ENEMIES (hp, attack, spare rules, phases, rewards) and the patterns they use:\n"
                            + dump(rows) + "\nPATTERNS:\n" + dump(ctx, 6000)
                            + "\nRules: phases hp_at_or_below should descend; spare_hp_percent is 0..100; attack min <= max; "
                              "every enemy needs at least one pattern; patterns frames 'at' must be < length."})
    for rows in batches(load("data/patterns/all.json")["patterns"], 3):
        out.append({"id": "data:patterns:" + rows[0]["id"], "kind": "data", "file": "data/patterns/all.json",
                    "text": "BULLET PATTERNS. length is in steps; each frame fires at step 'at'; life is steps a bullet lives; "
                            "speed in px/step on a 256x240 screen with an arena near the centre.\n" + dump(rows, 9000)})
    for rows in batches(load("data/encounters/all.json")["encounters"], 2):
        out.append({"id": "data:encounters:" + rows[0]["id"], "kind": "data", "file": "data/encounters/all.json",
                    "text": "ENCOUNTERS. flags_on_kill and flags_on_spare are set when the fight ends; epilogue_scene plays after.\n"
                            + dump(rows, 9000)})
    for rows in batches(load("data/dialogue/all.json")["dialogue"], 25):
        out.append({"id": "data:dialogue:" + rows[0]["id"], "kind": "data", "file": "data/dialogue/all.json",
                    "text": "DIALOGUE entries. A text box is 28 columns wide and 3 lines per page. An entry has 'lines' or 'pages'. "
                            "Report lines wider than 28 characters, more than 3 lines in a page, unknown {placeholders}, "
                            "a speaker that looks wrong for the words, or contradictory facts between entries in this batch.\n"
                            + dump(rows, 12000)})
    for rows in batches(load("data/scenes/all.json")["scenes"], 2):
        out.append({"id": "data:scenes:" + rows[0]["id"], "kind": "data", "file": "data/scenes/all.json",
                    "text": "CUTSCENES. Commands run in order; branch jumps to another scene when the flag is set; "
                            "setflag writes a flag; spawn must come before move/face/destroy of that actor.\n" + dump(rows, 9000)})
    for m in load("data/maps/all.json")["maps"]:
        slim = dict(m)
        big = int(m.get("width", 0)) * int(m.get("height", 0)) > 1400
        if big:
            slim.pop("tiles", None)
            slim.pop("collision", None)
        out.append({"id": "data:map:" + m["id"], "kind": "data", "file": "data/maps/all.json",
                    "text": "MAP. collision: 0 walkable, 1 blocked, 2 story blocked. A trigger or spawn standing on a blocked cell "
                            "cannot be reached. Triggers: kind map goes to another map's spawn; once means fire one time; "
                            "condition is a flag expression.\n" + dump(slim, 12000)})
    items = load("data/items.json")["items"]
    for rows in batches(items, 6):
        out.append({"id": "data:items:" + rows[0]["id"], "kind": "data", "file": "data/items.json",
                    "text": "ITEMS. Weapons need damage_min <= damage_max and a description; consumables need heal or an effect "
                            "and use_lines; max_carry >= 1; every item needs a name and a description or use_lines.\n" + dump(rows, 9000)})
    out.append({"id": "data:powers+shop", "kind": "data", "file": "data/powers.json",
                "text": "POWERS, SHOP, PARTY.\n" + dump(load("data/powers.json")["powers"], 6000) + "\n"
                        + dump(load("data/shop.json"), 5000) + "\n" + dump(load("data/characters/party.json"), 3000)})
    out.extend(flag_chunks())
    return out


def flag_chunks():
    """Flag life cycle: every place a flag is written or read, in data and in GML."""
    with open(os.path.join(ROOT, "data", "flags.json"), "r", encoding="utf-8-sig") as fh:
        flags = json.load(fh).get("flags", [])
    sources = []
    for rel in ("data/encounters/all.json", "data/scenes/all.json", "data/maps/all.json", "data/items.json",
                "data/powers.json", "data/enemies/all.json", "data/dialogue/all.json"):
        sources.append((rel, read_lines(os.path.join(ROOT, rel))))
    base = os.path.join(ROOT, "game", "scripts")
    for dirpath, _d, fs in os.walk(base):
        for f in fs:
            if f.endswith(".gml"):
                p = os.path.join(dirpath, f)
                sources.append((os.path.relpath(p, ROOT).replace("\\", "/"), read_lines(p)))
    out = []
    for i in range(0, len(flags), 10):
        group = flags[i:i + 10]
        parts = []
        for fl in group:
            hits = []
            for rel, lines in sources:
                for n, ln in enumerate(lines, 1):
                    if '"%s"' % fl in ln:
                        hits.append("  %s:%d: %s" % (rel, n, ln.strip()[:150]))
                        if len(hits) >= 14:
                            break
                if len(hits) >= 14:
                    break
            parts.append("FLAG %s\n%s" % (fl, "\n".join(hits) if hits else "  (no occurrence anywhere)"))
        out.append({"id": "flags:%s" % group[0], "kind": "flags", "file": "data/flags.json",
                    "text": "STATE FLAGS and every line that mentions each one (data rows and GML). Find flags that are set but never "
                            "read, read but never set, set on one branch only so another path stays locked, or that an encounter or "
                            "trigger sets that can re-trigger the encounter because a 'once' or a guard flag is missing.\n"
                            + "\n".join(parts)})
    return out


def tool_chunks(cap=110):
    out = []
    tdir = os.path.join(ROOT, "tools")
    cands = []
    for f in sorted(os.listdir(tdir)):
        if not f.endswith(".py") or f.startswith("_") or f == "ember_swarm_audit.py" or f == "audit_xref.py":
            continue
        p = os.path.join(tdir, f)
        try:
            text = open(p, "r", encoding="utf-8-sig", errors="replace").read()
        except OSError:
            continue
        if ("json.dump" in text or "write_text" in text) and re.search(r"data[/\\\"']", text) and \
                re.match(r"(gen_|make_|apply_|bake_|police|patch_|build_data|fix_|add_|sync_data)", f):
            cands.append((p, text))
    for p, text in cands:
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        lines = text.split("\n")
        starts = [i for i, ln in enumerate(lines) if re.match(r"def\s", ln)]
        bounds = [(0, starts[0])] if starts and starts[0] > 3 else []
        for a, b in zip(starts, starts[1:] + [len(lines)]):
            bounds.append((a, b))
        if not bounds:
            bounds = [(0, len(lines))]
        cur = None
        pieces = []
        for a, b in bounds:
            if cur and (cur[1] - cur[0]) + (b - a) <= 160 and cur[1] == a:
                cur = (cur[0], b)
            else:
                if cur:
                    pieces.append(cur)
                cur = (a, b)
        if cur:
            pieces.append(cur)
        for a, b in pieces:
            while b - a > 230:
                out.append((rel, a, a + 200))
                a += 185
            out.append((rel, a, b))
    chunks = []
    for rel, a, b in out:
        lines = read_lines(os.path.join(ROOT, rel))
        body = lines[a:b]
        if len([x for x in body if x.strip()]) < 4:
            continue
        chunks.append({"id": "py:%s:%d" % (rel, a + 1), "kind": "py", "file": rel, "start": a + 1,
                       "text": numbered(body, a + 1)})
    random.Random(7).shuffle(chunks)
    return chunks[:cap]


def called_signatures(text):
    seen, out = set(), []
    for name in re.findall(r"\b(pp_[a-z0-9_]+)\s*\(", text):
        if name in seen:
            continue
        seen.add(name)
        if name in FUNCS:
            out.append("function %s(%s)" % (name, FUNCS[name]))
    return "\n".join(out[:40])


def build_prompt(ch):
    global GLOSS
    if ch["kind"] == "gml":
        sigs = called_signatures(ch["text"])
        return ("%s\nLanguage: GameMaker Language (GML) for an NES style RPG. File %s. Look for: undefined or undeclared variable use, "
                "struct field read that the data does not have, off by one, wrong argument count or order for a project function, "
                "division by zero, array index out of range, a state machine state that is never left or never entered, "
                "a counter never reset, text longer than a 28 column 3 line box, variable_struct_get on a missing key without a guard.\n"
                "DATA FIELD NAMES:\n%s\nSIGNATURES OF PROJECT FUNCTIONS CALLED HERE:\n%s\n\nCODE (absolute line number first):\n%s\n"
                % (FORMAT_RULES, ch["file"], GLOSS, sigs, ch["text"]))
    if ch["kind"] == "py":
        return ("%s\nLanguage: Python tool that generates or edits game data. File %s. Look for: wrong field names against the DATA FIELD NAMES, "
                "keys missing, writes that drop data, mutating while iterating, a path built wrongly, off by one, a hard coded id that is "
                "not in the data.\nDATA FIELD NAMES:\n%s\n\nCODE (absolute line number first):\n%s\n"
                % (FORMAT_RULES, ch["file"], GLOSS, ch["text"]))
    return ("%s\nJSON game data for the file %s. Cite the id of the row as FILE:ID (for example data/enemies/all.json:percy).\n"
            "DATA FIELD NAMES:\n%s\n\n%s\n" % (FORMAT_RULES, ch["file"], GLOSS, ch["text"]))


def all_chunks():
    global GLOSS, FUNCS
    GLOSS = GLOSS or glossary()
    FUNCS = FUNCS or function_index()
    return gml_chunks() + data_chunks() + tool_chunks()


# ---------------------------------------------------------------- parse

LINE_RE = re.compile(r"^\s*(\d+)[.)]\s*\[?([HML])\]?\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*(.+)$")


def parse_findings(text):
    found = []
    for ln in (text or "").split("\n"):
        m = LINE_RE.match(ln)
        if not m:
            continue
        loc = m.group(3).strip().strip("`")
        fm = re.match(r"(.+?):(\d+|[A-Za-z0-9_.\-]+)$", loc)
        found.append({"sev": m.group(2), "loc": loc, "file": fm.group(1) if fm else loc,
                      "at": fm.group(2) if fm else "", "symbol": m.group(4).strip().strip("`"),
                      "reason": m.group(5).strip()})
    return found


# ---------------------------------------------------------------- pass 1

def done_ids(path):
    ids = set()
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            for ln in fh:
                try:
                    ids.add(json.loads(ln)["id"])
                except (ValueError, KeyError):
                    pass
    return ids


def run_pool(items, fn, out_path, limit=None):
    os.makedirs(OUT, exist_ok=True)
    have = done_ids(out_path)
    todo = [i for i in items if i["id"] not in have]
    if limit:
        todo = todo[:limit]
    print("to do: %d (already done %d)" % (len(todo), len(have)), flush=True)
    wlock = threading.Lock()
    stats = {"ok": 0, "fail": 0}

    def work(item):
        try:
            rec = fn(item)
        except Exception as exc:  # noqa: BLE001
            with wlock:
                stats["fail"] += 1
            if "budget" in str(exc):
                return "stop"
            print("FAIL %s: %s" % (item["id"], str(exc)[:120]), flush=True)
            return None
        with wlock:
            with open(out_path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            stats["ok"] += 1
            if stats["ok"] % 25 == 0:
                print("  %d done, %d failed, spent %.3f USD" % (stats["ok"], stats["fail"], spent_usd()), flush=True)
        return "ok"

    with cf.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(work, todo))
    print("finished: %d ok, %d failed, spent %.3f USD%s" % (stats["ok"], stats["fail"], spent_usd(),
                                                              " (BUDGET STOP)" if "stop" in results else ""), flush=True)


def find_one(ch):
    text = ask(build_prompt(ch))
    return {"id": ch["id"], "kind": ch["kind"], "file": ch["file"], "raw": text, "findings": parse_findings(text)}


def pass1b(limit=None):
    """Second find pass: smaller GML chunks (about 60 lines, overlapping), medium reasoning, fresh eyes."""
    global GLOSS, FUNCS
    GLOSS = GLOSS or glossary()
    FUNCS = FUNCS or function_index()
    os.environ["PP_META_REASONING"] = "medium"
    chunks = gml_chunks(merge=60, split=80, step=50, size=70, tag="B")
    run_pool(chunks, find_one, os.path.join(OUT, "pass1b.jsonl"), limit)


def pass1(limit=None):
    chunks = all_chunks()
    run_pool(chunks, find_one, os.path.join(OUT, "pass1.jsonl"), limit)


# ---------------------------------------------------------------- region and mechanical check

def file_lines(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return None
    return read_lines(p)


def locate(f):
    """Return (rel_path, line_number or None, region text, grounded bool, note)."""
    rel = f["file"].strip().replace("\\", "/")
    if not os.path.isfile(os.path.join(ROOT, rel)):
        cand = [os.path.join(dp, n) for dp, _d, ns in os.walk(os.path.join(ROOT, "game", "scripts")) for n in ns if n == os.path.basename(rel)]
        if cand:
            rel = os.path.relpath(cand[0], ROOT).replace("\\", "/")
    lines = file_lines(rel)
    if lines is None:
        return rel, None, "", False, "file does not exist"
    sym = f["symbol"]
    toks = [t for t in re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", sym)]
    at = f["at"]
    if at.isdigit():
        n = int(at)
        if n < 1 or n > len(lines):
            return rel, None, "", False, "line %d is outside the file (%d lines)" % (n, len(lines))
        lo, hi = max(0, n - 41), min(len(lines), n + 40)
        window = "\n".join(lines[lo:hi])
        grounded = (not toks) or any(t in window for t in toks)
        region = numbered(lines[lo:hi], lo + 1)
        return rel, n, region, grounded, "" if grounded else "cited symbol not within 40 lines of the line"
    # an id
    pat = re.compile(r'"id"\s*:\s*"%s"' % re.escape(at)) if at else None
    if pat:
        for i, ln in enumerate(lines):
            if pat.search(ln):
                lo, hi = max(0, i - 3), min(len(lines), i + 60)
                return rel, i + 1, numbered(lines[lo:hi], lo + 1), True, ""
        # maybe the row is one long line: find id anywhere
        for i, ln in enumerate(lines):
            if at in ln:
                lo, hi = max(0, i - 3), min(len(lines), i + 40)
                return rel, i + 1, numbered(lines[lo:hi], lo + 1)[:9000], True, ""
        return rel, None, "", False, "id %r not found in the file" % at
    # no usable location: search the symbol
    for t in toks:
        for i, ln in enumerate(lines):
            if t in ln:
                lo, hi = max(0, i - 25), min(len(lines), i + 25)
                return rel, i + 1, numbered(lines[lo:hi], lo + 1), True, "located by symbol"
    return rel, None, "", False, "no location"


REFUTE = """A code auditor claims there is a bug. Try to prove the claim FALSE by reading the code below carefully. Check whether the code already guards against it, whether the variable or field really has that name in this code, whether the line is reachable, and whether the data really has that shape.
CLAIM: [{sev}] {loc} | {symbol} | {reason}
CODE (absolute line number first):
{region}
{extra}
Answer with exactly this first line: VERDICT: REAL or VERDICT: FALSE or VERDICT: UNSURE
Then one to three short lines of evidence quoting the code. Say REAL only if the code really has the defect."""

SCENARIO = """A code auditor claims there is a bug. Write the concrete failing scenario or say it cannot happen.
CLAIM: [{sev}] {loc} | {symbol} | {reason}
CODE (absolute line number first):
{region}
{extra}
Answer with exactly this first line: VERDICT: REAL or VERDICT: FALSE or VERDICT: UNSURE
Then, if REAL, two lines: INPUT: the exact state or data that triggers it, and RESULT: what visibly or fatally goes wrong. If FALSE, one line saying which line of the code prevents it."""


def verdict(text):
    m = re.search(r"VERDICT:\s*(REAL|FALSE|UNSURE)", text or "", re.I)
    return m.group(1).upper() if m else "UNSURE"


def verify_one(item):
    f = item["finding"]
    rel, n, region, grounded, note = locate(f)
    rec = {"id": item["id"], "chunk": item["chunk"], "finding": f, "resolved_file": rel, "resolved_line": n,
           "grounded": grounded, "ground_note": note}
    if not grounded:
        rec.update({"v1": "SKIP", "v2": "SKIP", "status": "rejected_ungrounded"})
        return rec
    extra = ""
    if rel.startswith("game/scripts"):
        sigs = called_signatures(region)
        extra = "DATA FIELD NAMES:\n%s\nPROJECT FUNCTION SIGNATURES:\n%s" % (GLOSS, sigs)
    args = dict(sev=f["sev"], loc=f["loc"], symbol=f["symbol"], reason=f["reason"], region=region[:14000], extra=extra)
    t1 = ask(REFUTE.format(**args))
    v1 = verdict(t1)
    t2 = ask(SCENARIO.format(**args))
    v2 = verdict(t2)
    rec.update({"v1": v1, "v2": v2, "e1": t1[:500], "e2": t2[:500]})
    if v1 == "REAL" and v2 == "REAL":
        rec["status"] = "confirmed_by_ember"
    elif v1 == "FALSE" and v2 == "FALSE":
        rec["status"] = "rejected"
    else:
        rec["status"] = "disputed"
    return rec


def dedupe(findings):
    seen, out = {}, []
    for chunk_id, f in findings:
        key = (f["file"], f["at"], f["symbol"][:30].lower())
        key2 = (f["file"], f["at"] if not f["at"].isdigit() else str(int(f["at"]) // 4), f["reason"][:40].lower())
        if key in seen or key2 in seen:
            continue
        seen[key] = seen[key2] = True
        out.append((chunk_id, f))
    return out


def pass2(limit=None):
    global GLOSS, FUNCS
    GLOSS = GLOSS or glossary()
    FUNCS = FUNCS or function_index()
    raw = []
    for name in ("pass1.jsonl", "pass1b.jsonl"):
        pth = os.path.join(OUT, name)
        if not os.path.exists(pth):
            continue
        with open(pth, "r", encoding="utf-8") as fh:
            for ln in fh:
                rec = json.loads(ln)
                for f in rec["findings"]:
                    raw.append((rec["id"], f))
    uniq = dedupe(raw)
    print("findings: %d raw, %d after dedupe" % (len(raw), len(uniq)), flush=True)
    items = [{"id": "f%04d" % i, "chunk": c, "finding": f} for i, (c, f) in enumerate(uniq)]
    run_pool(items, verify_one, os.path.join(OUT, "pass2.jsonl"), limit)



# ---------------------------------------------------------------- pass 3: quote grounding

QUOTE = """A code auditor claims there is a bug. Decide from the WHOLE function below, not from one line.
CLAIM: [{sev}] {loc} | {symbol} | {reason}
FUNCTION (absolute line number first):
{region}
Answer in exactly four lines:
DEFECT: copy VERBATIM, character for character, the single code line that contains the defect (without its line number)
GUARD: copy VERBATIM the line that already prevents the problem (a check, a default, an early return, a caller guarantee shown here), or write NO GUARD
CALLERS: one sentence saying whether the bad input can really reach this code from the code shown or is ruled out
VERDICT: REAL or FALSE or UNSURE"""


def norm(t):
    return re.sub(r"\s+", " ", t or "").strip()


def enclosing(rel, n):
    lines = file_lines(rel)
    if lines is None or not n:
        return None, 0
    is_py = rel.endswith(".py")
    pat = re.compile(r"def\s" if is_py else r"function\s")
    a = n - 1
    while a > 0 and not pat.match(lines[a]):
        a -= 1
    b = n
    while b < len(lines) and not pat.match(lines[b]):
        b += 1
    b = min(b, a + 160)
    return numbered(lines[a:b], a + 1), a + 1


def verify3_one(item):
    r = item["rec"]
    f = r["finding"]
    region, start = enclosing(r["resolved_file"], r["resolved_line"])
    out = {"id": r["id"], "finding": f, "resolved_file": r["resolved_file"], "resolved_line": r["resolved_line"],
           "prior": r["status"]}
    if not region:
        out["status3"] = "no_region"
        return out
    text = ask(QUOTE.format(sev=f["sev"], loc=f["loc"], symbol=f["symbol"], reason=f["reason"], region=region[:16000]))
    out["raw3"] = text[:900]
    m = re.search(r"DEFECT:\s*(.+)", text)
    g = re.search(r"GUARD:\s*(.+)", text)
    defect = norm(m.group(1)) if m else ""
    guard = norm(g.group(1)) if g else "NO GUARD"
    body = norm(re.sub(r"(?m)^\d+: ", "", region))
    out["defect_quote_ok"] = bool(defect) and defect.strip("`") in body
    out["guard_text"] = guard[:200]
    out["guard_quote_ok"] = guard.upper().startswith("NO GUARD") is False and guard.strip("`") in body
    v = verdict(text)
    out["v3"] = v
    sym_tokens = [t for t in re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", f["symbol"])]
    out["symbol_in_defect"] = (not sym_tokens) or any(t in defect for t in sym_tokens)
    if not out["defect_quote_ok"]:
        out["status3"] = "rejected_no_verbatim_defect"
    elif out["guard_quote_ok"]:
        out["status3"] = "rejected_guard_exists"
    elif v == "REAL":
        out["status3"] = "grounded_real"
    elif v == "FALSE":
        out["status3"] = "rejected"
    else:
        out["status3"] = "unsure"
    return out


def pass3(limit=None):
    global GLOSS, FUNCS
    GLOSS = GLOSS or glossary()
    FUNCS = FUNCS or function_index()
    items = []
    for r in load_pass2():
        if r["status"] in ("confirmed_by_ember", "disputed") and not r["resolved_file"].endswith(".json"):
            items.append({"id": r["id"], "rec": r})
    run_pool(items, verify3_one, os.path.join(OUT, "pass3.jsonl"), limit)


# ---------------------------------------------------------------- report

def load_pass2():
    recs = []
    p = os.path.join(OUT, "pass2.jsonl")
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as fh:
            for ln in fh:
                try:
                    recs.append(json.loads(ln))
                except ValueError:
                    pass
    return recs


def report():
    recs = load_pass2()
    p1 = []
    for name in ("pass1.jsonl", "pass1b.jsonl"):
        pth = os.path.join(OUT, name)
        if os.path.exists(pth):
            with open(pth, "r", encoding="utf-8") as fh:
                for ln in fh:
                    p1.append(json.loads(ln))
    counts = {}
    for r in recs:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    order = {"H": 0, "M": 1, "L": 2}
    conf = [r for r in recs if r["status"] == "confirmed_by_ember"]
    conf.sort(key=lambda r: (order.get(r["finding"]["sev"], 3), r["resolved_file"], r["resolved_line"] or 0))
    disp = [r for r in recs if r["status"] == "disputed"]
    disp.sort(key=lambda r: (order.get(r["finding"]["sev"], 3), r["resolved_file"], r["resolved_line"] or 0))
    with open(os.path.join(OUT, "confirmed.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"confirmed": conf, "disputed": disp, "counts": counts}, fh, indent=1)
    raw_n = sum(len(x["findings"]) for x in p1)
    print("chunks %d, raw findings %d, verified %d" % (len(p1), raw_n, len(recs)))
    print(json.dumps(counts))
    print("spent %.3f USD" % spent_usd())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["chunks", "pass1", "pass1b", "pass2", "pass3", "report"])
    ap.add_argument("--limit", type=int)
    a = ap.parse_args(argv)
    if a.cmd == "chunks":
        ch = all_chunks()
        kinds = {}
        for c in ch:
            kinds[c["kind"]] = kinds.get(c["kind"], 0) + 1
        print(len(ch), kinds, "avg chars", sum(len(c["text"]) for c in ch) // max(1, len(ch)))
    elif a.cmd == "pass1":
        pass1(a.limit)
    elif a.cmd == "pass1b":
        pass1b(a.limit)
    elif a.cmd == "pass2":
        pass2(a.limit)
    elif a.cmd == "pass3":
        pass3(a.limit)
    else:
        report()
    return 0


if __name__ == "__main__":
    sys.exit(main())
