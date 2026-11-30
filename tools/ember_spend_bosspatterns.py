"""Ember drafts boss bullet patterns as spawn tables; boss_feasibility.py checks them; the best two are marked.

Output: knowledge/BOSS-PATTERNS-FEASIBILITY-2026-12-01.md and knowledge/boss_patterns_proposed.json (pattern dicts in
the data/patterns/all.json format, NOT merged into data/). Reasoning effort medium for these numeric drafts.
"""
import concurrent.futures
import json
import os
import re
import sys

os.environ["PP_META_REASONING"] = "medium"
os.environ["PP_TRACE_PURPOSE"] = "boss pattern tables and feasibility 2026-12-01"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import meta_client as m  # noqa: E402
import boss_feasibility as bf  # noqa: E402

MODEL = "muse-ember-1.0"
FORMAT = (
    "Reply with ONLY spawn rows, one per line, 11 numbers separated by spaces, no words, no markdown:\n"
    "at count spread origin_x origin_y speed angle accel life size delay\n"
    "Meaning: at = frame the group starts (0 to 600); count = bullets in the group (1 to 12); spread = degrees "
    "fanned across the group (0 for one direction); origin_x, origin_y = spawn point in pixels; speed 0.8 to 3.6 "
    "px per frame; angle in degrees (0 right, 90 down, 180 left, 270 up); accel per frame (0 or small like -0.03); "
    "life = frames the bullet lives (30 to 300); size = 8 or 16 pixels; delay = frames between members of a "
    "group (0 to 12).\n"
    "Arena is x 48 to 208 and y 70 to 170 pixels (160 by 100). Bullets should spawn just outside the arena edge "
    "or at its edge, never within 24 pixels of the centre (128,120). The player soul is a 4 pixel box moving 2 "
    "pixels per frame from the centre, so every wave must leave a reachable gap at least 14 pixels wide. "
    "Pattern length about 360 to 560 frames, 14 to 40 rows. Example (columns of stamps falling, valid):\n"
    "30 1 0 72 58 2.4 90 -0.04 70 8 0\n36 1 0 100 58 2.2 90 -0.04 70 8 0\n42 1 0 156 58 2.4 90 -0.04 70 8 0\n"
    "50 1 0 216 106 3.8 180 0 70 8 0\n")
DESIGNS = {
    "morgan": [
        ("morgan_stamp_rain", "STAMP RAIN", "Captain Morgan, a possessed petty officer: bureaucratic stamps and "
         "ink drops fall in columns that shift each wave; three waves, each leaves a different gap; later waves "
         "add stamps from the side at 16 pixel size"),
        ("morgan_cutlass_lanes", "CUTLASS LANES", "Morgan's cutlasses slide across the arena in horizontal lanes "
         "from alternating sides, three lanes at a time, with one lane always open; speed rises each lane"),
        ("morgan_rum_ring", "RUM RING", "Morgan flings rum bottles that burst into rings of 8 bullets after a "
         "short flight; rings are staggered so the centre is safe but the edges are not"),
    ],
    "konrad": [
        ("kronos_sickle_arc", "SICKLE ARC", "Kronos swings a sickle: crescents of 6 bullets sweep from the left and "
         "right edges in alternating arcs with a moving gap, speed slowing then surging via accel"),
        ("kronos_hourglass", "HOURGLASS", "Time sand: columns of small bullets fall fast then slow (negative accel) "
         "in a funnel shape that narrows toward the middle then widens"),
        ("kronos_generations", "GENERATIONS", "Waves of 16 pixel bullets cross from alternating sides, each "
         "generation a little faster, gaps drifting up and down; the last wave is a mirrored pair"),
    ],
}


def parse_rows(text):
    rows = []
    for ln in text.splitlines():
        nums = re.findall(r"-?\d+(?:\.\d+)?", ln)
        if len(nums) == 11:
            rows.append([float(n) for n in nums])
    return rows


def attempt(pid, name, brief, feedback=""):
    ask = ("Design the bullet pattern '%s' for a comic NES JRPG boss fight. %s. %s%s\n%s"
           % (name, brief, ("Previous attempt feedback: " + feedback + ". ") if feedback else "", "", FORMAT))
    text = m.chat([{"role": "user", "content": ask}], model=MODEL)
    rows = parse_rows(text)
    if len(rows) < 8:
        return None, "fewer than 8 valid rows", text
    pat = bf.table_to_pattern(pid, name, rows)
    try:
        res = bf.check(pat)
    except Exception as exc:  # noqa: BLE001
        return pat, "simulation error %s" % exc, text
    return (pat, res), None, text


def feedback_of(res):
    parts = []
    for b in ("band0", "band1", "band2"):
        r = res[b]
        if r["exclusion_violations"]:
            parts.append("%d spawns inside the 24 px exclusion at %s" % (r["exclusion_violations"], b))
        if not r["finished"]:
            parts.append("does not finish at %s" % b)
    d = res["dodge_2.0"]
    if not d["survivable"]:
        parts.append("the soul is trapped at frame %s; open wider gaps" % d["dead_at_frame"])
    elif d["tight_frames"] > 0:
        parts.append("%d tight frames; widen gaps" % d["tight_frames"])
    return "; ".join(parts) or "none"


def solve(job):
    boss, pid, name, brief = job
    tried = []
    fb = ""
    for i in range(6):
        out, err, text = attempt(pid, name, brief, fb)
        if err or out is None:
            fb = err or "unparseable"
            tried.append({"attempt": i + 1, "error": fb})
            continue
        pat, res = out
        tried.append({"attempt": i + 1, "ok": res["ok"], "min_reach_pct": res["dodge_2.0"]["min_free_pct"],
                      "tight": res["dodge_2.0"]["tight_frames"], "peak": res["band2"]["peak"],
                      "spawns": res["band0"]["spawns"], "result": res, "pattern": pat})
        if res["ok"] and res["dodge_2.0"]["min_free_pct"] <= 60:
            break
        if res["ok"]:
            fb = ("too easy for a boss: the soul can reach %s percent of the arena at the tightest moment. Double the "
                  "bullet count, add faster waves and narrow gaps to about 16 pixels so the soul must keep moving, "
                  "aiming for under 55 percent, while keeping every wave survivable" % res["dodge_2.0"]["min_free_pct"])
        else:
            fb = feedback_of(res)
    good = [t for t in tried if t.get("ok")]
    best = None
    if good:
        best = min(good, key=lambda t: abs(t["min_reach_pct"] - 45) - 0.01 * t["spawns"])
    return {"boss": boss, "id": pid, "name": name, "attempts": tried, "best": best}


def main():
    jobs = [(b, pid, n, br) for b, lst in DESIGNS.items() for pid, n, br in lst]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        res = list(pool.map(solve, jobs))
    ranked = sorted([r for r in res if r["best"]],
                    key=lambda r: (abs(r["best"]["min_reach_pct"] - 45), -r["best"]["spawns"]))
    chosen = []
    seen = set()
    for r in ranked:                         # best two overall, at most one per boss first
        if r["boss"] not in seen:
            chosen.append(r["id"])
            seen.add(r["boss"])
    props = {r["id"]: r["best"]["pattern"] for r in res if r["best"]}
    with open(os.path.join(ROOT, "knowledge", "boss_patterns_proposed.json"), "w", encoding="utf-8", newline="\n") as h:
        json.dump(props, h, indent=2)
    out = ["# Boss pattern feasibility, 2026-12-01", "",
           "Ember drafted each pattern as a spawn table; `tools/boss_feasibility.py` ran `check_data.simulate` at mercy "
           "bands 0 to 2 (exclusion radius 24, 900 step cap, speed ceiling) and a reachability dodge test (soul 4x4 at "
           "2.0 and 1.5 px per frame from the arena centre; ASSUMED speed, engine constant not found). Up to 4 repair "
           "rounds with the failure fed back. Patterns that pass are in `knowledge/boss_patterns_proposed.json` in the "
           "`data/patterns/all.json` format; nothing was merged into data/ or GML.", "",
           "MARKED FOR IMPLEMENTATION (best two, one per boss, scored by closeness of minimum reachable area to a "
           "fair-but-hard 45 percent then bullet count): " + ", ".join(chosen), "",
           "| pattern | boss | attempts | passed | min reachable % | tight frames | spawns | peak (band 2) |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in res:
        b = r["best"]
        out.append("| %s%s | %s | %d | %s | %s | %s | %s | %s |" % (
            r["id"], " (MARKED)" if r["id"] in chosen else "", r["boss"], len(r["attempts"]),
            "yes" if b else "no", b["min_reach_pct"] if b else "-", b["tight"] if b else "-",
            b["spawns"] if b else "-", b["peak"] if b else "-"))
    out.append("")
    out.append("Existing patterns for comparison (same test): min reachable area 73 to 99 percent, 0 tight frames.")
    with open(os.path.join(ROOT, "knowledge", "BOSS-PATTERNS-FEASIBILITY-2026-12-01.md"), "w", encoding="utf-8", newline="\n") as h:
        h.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
