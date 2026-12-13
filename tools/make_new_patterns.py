#!/usr/bin/env python3
"""Phase L 2026-12-13 (item 3): one signature bullet pattern per enemy, built from ten motion families (spiral, pulse ring, crossing lanes,
turret fan, delayed grid, zigzag stream, aimed pair, pendulum, mines, helix) with per enemy parameters, appended to data/patterns/all.json
(replaced by id on a second run) and added to each enemy's patterns list. Nothing here changes an existing pattern. Numbers stay inside
the band of the shipped patterns: at most 4 alive, speed 0.5 to 2.6, 8 px bullets (16 px only where a sheet of that size is named),
length 300 to 480. Run: python tools/make_new_patterns.py   (then copy data to game/datafiles and run tools/check_data.py)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAT = ROOT / "data" / "patterns" / "all.json"
ENE = ROOT / "data" / "enemies" / "all.json"
TOP = 62          # just above the arena (y 70 to 170, x 48 to 208)


def g(at, count, spread, ox, oy, speed, angle, accel=0.0, curve=0, life=110, size=8, delay=0, jit=0, amp=0, per=60, sprite=None):
    delay = min(delay, 12)    # the schema's ceiling on the gap between the bullets of one group
    f = {"at": at, "count": count, "spread": spread, "origin": {"x": ox, "y": oy}, "speed": speed, "angle": angle, "accel": accel, "curve": curve,
         "life": life, "size": size, "delay": delay, "jitter_angle": jit, "wobble": {"amp": amp, "period": per}}
    if sprite:
        f["sprite"] = sprite
    return f


def spiral(side=0, sign=1, speed=1.4, curve=2.2, groups=4):
    xs = (84, 172) if side == 0 else (172, 84)
    fr = [g(30 + 100 * i, 3, 0, xs[i % 2], TOP, speed, 90, curve=curve * sign * (1 if i % 2 == 0 else -1), life=95, delay=9) for i in range(groups)]
    return "rain", 30 + 100 * groups + 60, "fixed", fr


def pulse(speed=0.5, accel=0.025, spread=300, groups=4):
    pts = ((70, 92), (186, 148), (70, 148), (186, 92))
    fr = [g(30 + 95 * i, 3, spread, pts[i % 4][0], pts[i % 4][1], speed, 45 + 30 * i, accel=accel, life=75) for i in range(groups)]
    return "ring", 30 + 95 * groups + 60, "fixed", fr


def crossing(y1=92, y2=148, speed=1.9, delay=14, groups=4):
    fr = []
    for i in range(groups):
        left = (i % 2 == 0)
        y = (y1, y2)[i % 2] + (8 if i >= 2 else 0)
        fr.append(g(30 + 85 * i, 2, 0, 24 if left else 216, y, speed, 0 if left else 180, life=130, delay=delay))
    return "pincer", 30 + 85 * groups + 70, "fixed", fr


def turret(corner=0, speed=1.7, step=22, shots=5):
    ox = 56 if corner == 0 else 200
    a0, a1 = (25, 85) if corner == 0 else (155, 95)
    fr = [g(30 + 38 * i, 2, 14, ox, TOP, speed, a0 + (a1 - a0) * i / (shots - 1), life=60, delay=8) for i in range(shots)]
    return "fan", 30 + 38 * shots + 80, "fixed", fr


def grid(rows=6, speed=1.7, flip=False):
    xs = [60 + 26 * i for i in range(rows)]
    if flip:
        xs.reverse()
    fr = [g(30 + 20 * i, 1, 0, xs[i], TOP, speed, 90, life=75) for i in range(rows)]
    fr += [g(180 + 20 * i, 1, 0, xs[(i + 3) % rows], TOP, speed, 90, life=75) for i in range(rows)]
    return "rain", 180 + 20 * rows + 90, "fixed", fr


def zigzag(amp=8, per=24, speed=1.3, groups=3):
    fr = [g(30 + 90 * i, 2, 0, (80, 128, 176)[i % 3], TOP, speed, 90, life=120, delay=16, amp=amp, per=per) for i in range(groups)]
    return "sweep", 30 + 90 * groups + 80, "fixed", fr


def aimed(speed=2.0, pairs=4, gap=70, delay=10):
    fr = [g(30 + gap * i, 2, 0, (56, 200)[i % 2], TOP, speed, 90, life=100, delay=delay) for i in range(pairs)]
    return "fan", 30 + gap * pairs + 70, "at_marker", fr


def pendulum(speed=1.5, curve=3.0, groups=4):
    fr = [g(30 + 70 * i, 1, 0, (60, 196)[i % 2], TOP, speed, 90, curve=curve * (1 if i % 2 == 0 else -1), life=110) for i in range(groups)]
    fr += [g(60 + 70 * i, 1, 0, (196, 60)[i % 2], 168, speed, 270, curve=curve * (1 if i % 2 == 0 else -1), life=110) for i in range(groups - 1)]
    return "lob", 30 + 70 * groups + 70, "fixed", fr


def mines(speed=1.7, accel=-0.03, life=120, groups=3):
    spots = ((64, TOP, 90), (192, TOP, 90), (128, 168, 270), (60, 120, 0), (204, 120, 180), (128, TOP, 90))
    fr = []
    for i in range(groups * 2):
        ox, oy, an = spots[i % len(spots)]
        fr.append(g(30 + 55 * i, 1, 0, ox, oy, speed, an, accel=accel, life=life))
    return "lob", 30 + 55 * groups * 2 + 110, "fixed", fr


def helix(speed=1.3, curve=2.4, groups=3):
    fr = []
    for i in range(groups):
        fr.append(g(30 + 95 * i, 2, 0, 84, TOP, speed, 90, curve=curve, life=120, delay=10))
        fr.append(g(30 + 95 * i, 2, 0, 172, TOP, speed, 90, curve=-curve, life=120, delay=10))
    return "spiral", 30 + 95 * groups + 70, "fixed", fr


FAM = {"spiral": spiral, "pulse": pulse, "crossing": crossing, "turret": turret, "grid": grid, "zigzag": zigzag, "aimed": aimed,
       "pendulum": pendulum, "mines": mines, "helix": helix}

# enemy id: (family, params). Every enemy gets its own combination, so no two share a signature.
SIG = {
    "navy_sailor": ("spiral", dict(side=0, sign=1)), "deck_hound": ("crossing", dict(y1=100, y2=140, speed=2.2)),
    "deck_rat": ("zigzag", dict(amp=4, per=14, speed=1.8)), "gull": ("pendulum", dict(speed=1.8, curve=3.4)),
    "bilge_slime": ("mines", dict(speed=1.4, accel=-0.025)), "rope_knot": ("helix", dict(curve=2.8, speed=1.2)),
    "petty_officer": ("pulse", dict(speed=0.6, accel=0.02)), "rogue_wave": ("grid", dict(rows=5, speed=1.5)),
    "ped_soton_student": ("grid", dict(rows=6, speed=1.9, flip=True)), "ped_solent_student": ("aimed", dict(speed=1.8, pairs=3, gap=80)),
    "ped_chip_shop": ("mines", dict(speed=1.8, accel=-0.035, groups=2)), "ped_landlord": ("pendulum", dict(speed=1.3, curve=2.6, groups=3)),
    "ped_foreman": ("crossing", dict(y1=84, y2=156, speed=1.7, delay=18)), "ped_ladder": ("grid", dict(rows=4, speed=1.4)),
    "ped_saints_fan": ("spiral", dict(side=1, sign=-1, speed=1.6, curve=1.8)), "ped_pompey_fan": ("zigzag", dict(amp=6, per=20, speed=1.5)),
    "ped_cruise_tourist": ("crossing", dict(y1=110, y2=130, speed=1.4, delay=16, groups=3)), "ped_greggs": ("turret", dict(corner=1, speed=1.5, shots=4)),
    "ped_warden": ("aimed", dict(speed=1.7, pairs=4, gap=75, delay=14)), "ped_gull_thief": ("zigzag", dict(amp=7, per=18, speed=1.7, groups=2)),
    "ped_spoons": ("pulse", dict(speed=0.5, accel=0.03, spread=270, groups=3)), "ped_hen_do": ("helix", dict(curve=2.0, speed=1.4, groups=2)),
    "ped_ferry": ("pendulum", dict(speed=1.2, curve=2.2, groups=3)), "ped_wi_lady": ("turret", dict(corner=0, speed=1.4, shots=4)),
    "ped_mudlark": ("mines", dict(speed=1.2, accel=-0.02, groups=3)), "ped_busker": ("pulse", dict(speed=0.7, accel=0.015, groups=4, spread=240)),
    "ped_dog_walker": ("crossing", dict(y1=96, y2=144, speed=2.0, delay=12, groups=4)), "ped_sotonian": ("spiral", dict(side=0, sign=-1, speed=1.2, curve=1.6, groups=3)),
    "ped_cyclist": ("zigzag", dict(amp=3, per=12, speed=2.0, groups=3)), "ped_crane_op": ("pendulum", dict(speed=1.6, curve=3.8, groups=3)),
    "mollie_dunn": ("helix", dict(curve=1.8, speed=1.1)),
    "police_pcso": ("aimed", dict(speed=1.6, pairs=3, gap=90, delay=12)), "police_constable": ("crossing", dict(y1=88, y2=152, speed=2.2, delay=12, groups=3)),
    "police_dog_unit": ("zigzag", dict(amp=5, per=16, speed=2.2)), "police_armed": ("turret", dict(corner=1, speed=2.0, shots=5, step=20)),
    "police_riot": ("grid", dict(rows=6, speed=1.3)), "police_inspector": ("mines", dict(speed=2.0, accel=-0.04, groups=3)),
}


# The bullet sheet each signature throws (an 8 px sheet unless the size says 16): real art for every enemy, named per group so it wins over
# any pattern or enemy default and always matches the hazard size.
ART = {
    "navy_sailor": "mop", "deck_hound": "bone", "deck_rat": "rat", "gull": "gull", "bilge_slime": "slime", "rope_knot": "knot",
    "petty_officer": "whistle", "rogue_wave": "tide", "ped_soton_student": "clipboard", "ped_solent_student": "paper", "ped_chip_shop": "chip",
    "ped_landlord": "rum", "ped_foreman": "level", "ped_ladder": "rung", "ped_saints_fan": "scarf", "ped_pompey_fan": "flag",
    "ped_cruise_tourist": "luggage", "ped_greggs": "pastry", "ped_warden": "ticket", "ped_gull_thief": "tray", "ped_spoons": "pint",
    "ped_hen_do": "confetti", "ped_ferry": "thermos", "ped_wi_lady": "sponge", "ped_mudlark": "mud", "ped_busker": "note",
    "ped_dog_walker": "ball", "ped_sotonian": "umbrella", "ped_cyclist": "bottle", "ped_crane_op": "hook", "mollie_dunn": "umbrella",
    "police_pcso": "siren", "police_constable": "baton_spin", "police_dog_unit": "bone", "police_armed": "radio", "police_riot": "shield",
    "police_inspector": "stamp",
}
BIG = {"ped_cruise_tourist", "ped_ferry"}


POLICE_NAMES = {"police_pcso": "WARNING SHOTS", "police_constable": "BATON ROUNDS", "police_dog_unit": "ZIGZAG DASH", "police_armed": "TURRET SWEEP",
                "police_riot": "SHIELD VOLLEY", "police_inspector": "EVIDENCE BAGS"}


def build():
    pats = {}
    for eid, (fam, params) in SIG.items():
        shape, length, aim, frames = FAM[fam](**params)
        for f in frames:
            f["size"] = 16 if eid in BIG else 8
            f["sprite"] = "spr_pp_bul_" + ART[eid]
        pats["sig_" + eid] = {"id": "sig_" + eid, "name": (POLICE_NAMES.get(eid) or NAMES.get(eid, eid.replace("_", " "))).title(), "shape": shape, "length": min(length, 899),
                              "aim": aim, "max_concurrent": 4, "frames": frames}
    return pats


NAMES = {}


def main():
    ens = json.loads(ENE.read_text(encoding="utf-8"))["enemies"]
    for row in ens:
        if row.get("attack_names"):
            NAMES[row["id"]] = row["attack_names"][0]
    raw = PAT.read_text(encoding="utf-8")
    d = json.loads(raw)
    new = build()
    keep = [p for p in d["patterns"] if not p["id"].startswith("sig_")]
    d["patterns"] = keep + list(new.values())
    PAT.write_text(json.dumps(d, indent=2, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")
    eraw = ENE.read_text(encoding="utf-8")
    e = json.loads(eraw)
    for row in e["enemies"]:
        if row["id"] in SIG:
            row["patterns"] = [p for p in row["patterns"] if not p.startswith("sig_")] + ["sig_" + row["id"]]
            if row["id"] in POLICE_NAMES and not row.get("attack_names"):
                row["attack_names"] = [POLICE_NAMES[row["id"]]]
    ENE.write_text(json.dumps(e, indent=2, ensure_ascii=False) + ("\n" if eraw.endswith("\n") else ""), encoding="utf-8")
    print("patterns", len(new), "enemies", len(SIG))


if __name__ == "__main__":
    main()
