"""Ember drafts the two marked boss patterns again under the ENGINE rules, then they are wired as data.

Engine rules found in tools/check_data.py and data/schemas/patterns.schema.json: max_concurrent 1 to 4 (more than 4
bullets alive at once is refused), size 8, 16 or 32, speed ceiling 4.0, spawn exclusion 24 px, 900 step cap. The
earlier tables peaked at 36 to 112 bullets alive, which the validator would reject, so Ember redesigns for at most
4 alive at once (long slow giants, short lives, spaced waves). `python tools/ember_spend_bosswire.py draft` writes
knowledge/boss_patterns_wired.json; `apply` appends them to data/patterns/all.json after a backup.
"""
import json
import os
import re
import shutil
import sys

os.environ["PP_META_REASONING"] = "medium"
os.environ["PP_TRACE_PURPOSE"] = "boss pattern wiring 2026-12-01"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import meta_client as m  # noqa: E402
import boss_feasibility as bf  # noqa: E402
import concurrent.futures

MODEL = "muse-ember-1.0"
FORMAT = (
    "Reply with ONLY spawn rows, one per line, 11 numbers separated by spaces, no words, no markdown:\n"
    "at count spread origin_x origin_y speed angle accel life size delay\n"
    "at = start frame (0 to 520); count = bullets in the group (1 to 4); spread = degrees fanned across the group; "
    "origin_x, origin_y = spawn point in pixels; speed 0.8 to 3.4; angle degrees (0 right, 90 down, 180 left, 270 up); "
    "accel per frame (0 or small); life = frames alive (30 to 140); size = 16 or 32 only; delay = frames between members "
    "of a group (0 to 40).\n"
    "HARD RULES: never more than 4 bullets alive at the same moment, counting every group (a bullet is alive from its "
    "spawn frame for `life` frames or until it leaves the arena, so wait for earlier bullets to die before the next "
    "group); arena is x 48 to 208 and y 70 to 170; spawn at or just outside an arena edge, never within 24 pixels of "
    "the centre (128,120); the player soul is a 4 pixel box moving 2 pixels per frame from the centre and every wave must "
    "leave a gap at least 20 pixels wide. 16 to 30 rows, pattern about 360 to 520 frames. Example valid rows:\n"
    "40 1 0 216 106 3.0 180 0 90 32 0\n150 1 0 40 146 3.0 0 0 90 32 0\n260 2 20 128 60 2.2 90 0 80 16 30\n")
JOBS = {
    "morgan_cutlass_lanes": ("CUTLASS LANES", "Captain Morgan's cutlasses (size 32 blades) sweep horizontally across the arena "
        "from alternating sides, one or two at a time, each lane leaving the opposite band open; speeds rise through three "
        "stages; a final pair of 16 pixel rum bottles drops straight down", "spr_pp_bul_blade_spin"),
    "kronos_hourglass": ("HOURGLASS", "Kronos' sand: slow 32 pixel falling stones drop from the top in a funnel (left, "
        "right, then centre-left and centre-right), pause, then speed up with positive accel; the gap alternates sides; "
        "keep it at most 4 bullets alive", "spr_pp_bul_tsunami"),
}


def parse_rows(text):
    rows = []
    for ln in text.splitlines():
        nums = re.findall(r"-?\d+(?:\.\d+)?", ln)
        if len(nums) == 11:
            rows.append([float(n) for n in nums])
    return rows


def evaluate(pid, name, rows, sprite):
    pat = bf.table_to_pattern(pid, name, rows)
    for f in pat["frames"]:
        f["size"] = 32 if f["size"] >= 24 else 16
        f["sprite"] = sprite
        f["count"] = max(1, min(4, f["count"]))
    pat["max_concurrent"] = 4
    pat["length"] = max(60, min(900, pat["length"]))
    res = bf.check(pat)
    peaks = [res["band%d" % b]["peak"] for b in (0, 1, 2)]
    return pat, res, peaks


def solve(item):
    pid, (name, brief, sprite) = item
    fb, best = "", None
    log = []
    for i in range(8):
        text = m.chat([{"role": "user", "content": "Design the bullet pattern '%s' for a comic NES JRPG boss fight. %s. %s\n%s" % (
            name, brief, ("Previous attempt feedback: " + fb + ".") if fb else "", FORMAT)}], model=MODEL)
        rows = parse_rows(text)
        if len(rows) < 8:
            fb = "fewer than 8 valid rows"
            log.append(fb)
            continue
        try:
            pat, res, peaks = evaluate(pid, name, rows, sprite)
        except Exception as exc:  # noqa: BLE001
            fb = "simulation error %s" % exc
            log.append(fb)
            continue
        ok = res["ok"] and max(peaks) <= 4
        log.append("attempt %d ok %s peaks %s reach %s" % (i + 1, ok, peaks, res["dodge_2.0"]["min_free_pct"]))
        if ok:
            if best is None or res["dodge_2.0"]["min_free_pct"] < best[1]["dodge_2.0"]["min_free_pct"]:
                best = (pat, res, peaks)
            if i >= 1 and len(pat["frames"]) >= 14:
                break
            fb = "valid; now make it denser with more waves and a harder middle section while staying at most 4 alive"
            continue
        fb = []
        if max(peaks) > 4:
            fb.append("up to %d bullets alive at once (limit 4): shorten life, reduce count, space waves" % max(peaks))
        for b in ("band0", "band1", "band2"):
            if res[b]["exclusion_violations"]:
                fb.append("spawn within 24 px of the centre at %s" % b)
            if not res[b]["finished"]:
                fb.append("does not finish at %s" % b)
        if not res["dodge_2.0"]["survivable"]:
            fb.append("soul trapped at frame %s" % res["dodge_2.0"]["dead_at_frame"])
        fb = "; ".join(fb) or "unknown failure"
    return pid, best, log


def draft():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        res = list(pool.map(solve, JOBS.items()))
    out = {}
    for pid, best, log in res:
        print(pid, log)
        if best:
            out[pid] = {"pattern": best[0], "check": best[1], "peaks": best[2]}
    json.dump(out, open(os.path.join(ROOT, "knowledge", "boss_patterns_wired.json"), "w", encoding="utf-8", newline="\n"), indent=2)
    print("drafted", list(out))


def apply():
    path = os.path.join(ROOT, "data", "patterns", "all.json")
    bak = path + ".bak-20261201-ember"
    if not os.path.exists(bak):
        shutil.copy(path, bak)
    data = json.load(open(path, encoding="utf-8"))
    props = json.load(open(os.path.join(ROOT, "knowledge", "boss_patterns_wired.json"), encoding="utf-8"))
    have = {p["id"] for p in data["patterns"]}
    for pid, v in props.items():
        if pid not in have:
            data["patterns"].append(v["pattern"])
    open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(data, indent=2) + "\n")
    print("applied", list(props))


if __name__ == "__main__":
    {"draft": draft, "apply": apply}[sys.argv[1]]()
