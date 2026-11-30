"""Robustness check for Percy's patterns at every mercy band (2026-11-30): the fairness sim (zero-hit marker path at
speed 2) on 12 seeds with the hit boxes grown by 0 and 2 px extra, for band 0 (x1.0), band 1 (x1.15) and band 2 (x1.3,
extra groups included), plus peak concurrency and spawn exclusion. Exit 1 when any case is unfair.
Usage: python tools/sim_percy_robust.py [pattern_id ...]"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_data as cd
import sim_attack_fairness as sim

BANDS = ((0, 1.0), (1, 1.15), (2, 1.3))
ids = sys.argv[1:] or ["percy_rain", "percy_wall", "percy_fan", "officer_stamp_grid"]
data = json.loads((sim.ROOT / "data/patterns/all.json").read_text(encoding="utf-8"))
bad = 0
for p in data["patterns"]:
    if p["id"] not in ids:
        continue
    for band, mult in BANDS:
        q = cd.apply_band(p, band, mult)
        r = cd.simulate(q)
        row = []
        for inset in (2, 0, -2):
            sim.INSET = inset
            rs = [sim.analyse(q, s) for s in range(1, 13)]
            ok = all(x["survives"] for x in rs)
            bad += not ok
            row.append("%+d %s %.2f" % (inset, "FAIR" if ok else "UNFAIR", min(x["min_safe"] for x in rs)))
        bad += r["peak"] > p["max_concurrent"] or r["exclusion_violations"] > 0
        print("%-20s band %d x%.2f peak %d excl %d groups %d | %s" % (p["id"], band, mult, r["peak"], r["exclusion_violations"],
                                                                    len(q["frames"]), " | ".join(row)))
sys.exit(1 if bad else 0)
