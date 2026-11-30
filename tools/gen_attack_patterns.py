"""Upsert the eight lane PATTERNS attack recipes into data/patterns/all.json (card POLISH PATTERNS, 2026-11-28).
Numbers are in the range of the first seven patterns (speed 1.2 to 2.4, size 8 except the wave crest, at most 4 live).
Arena in frame coordinates: x 48..208, y 70..170 (160 x 100). Origins given as {x, y} are the hazard's top left.
Usage: python tools/gen_attack_patterns.py   (then python tools/sync_data.py)"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = ROOT / "data" / "patterns" / "all.json"
X1, X2, Y1, Y2 = 48, 208, 70, 170


def fr(at, origin, speed, angle, count=1, spread=0, delay=0, accel=0.0, curve=0, life=100, size=8, jitter=0,
       amp=0, period=60):
    return {"at": at, "count": count, "spread": spread, "origin": origin, "speed": speed, "angle": angle,
            "accel": accel, "curve": curve, "life": life, "size": size, "delay": delay, "jitter_angle": jitter,
            "wobble": {"amp": amp, "period": period}}


def pt(x, y):
    return {"x": x, "y": y}


def pat(pid, name, shape, length, conc, frames, aim="fixed"):
    return {"id": pid, "name": name, "shape": shape, "length": length, "aim": aim, "max_concurrent": conc,
            "frames": sorted(frames, key=lambda f: f["at"])}


def build():
    out = []

    # Deck rat: rats scurry along the floor from both sides on three lanes; the top third of the box is always clear.
    # The wobble is the scurry (a quick small bob), the lanes are the floor, the middle and the upper rail.
    rats = []
    for at, side, y in ((30, "R", 156), (100, "L", 140), (170, "R", 124), (240, "L", 156), (310, "R", 140)):
        if side == "R":
            rats.append(fr(at, pt(X2 + 8, y), 2.0, 180, count=2, delay=12, life=100, amp=1.5, period=10))
        else:
            rats.append(fr(at, pt(X1 - 16, y), 2.0, 0, count=2, delay=12, life=100, amp=1.5, period=10))
    out.append(pat("deck_rat_scurry", "Floor Scurry", "pincer", 400, 4, rats))

    # Gull: a diving gull swoops in a wide arc (curve) and sheds two feathers that flutter down. Gulls start from
    # fixed points on opposite sides so the arc is readable; the dip stays in the upper two thirds.
    gull = []
    for at, x, curve in ((30, 168, 2.0), (150, 70, -2.0), (270, 168, 2.0)):
        gull.append(fr(at, pt(x, Y1 - 8), 2.4, 90, curve=curve, life=110))
        gull.append(fr(at + 22, pt(x - 24 if curve > 0 else x + 24, Y1 - 8), 1.2, 90, count=2, spread=40, delay=12,
                       life=110, amp=5, period=36))
    out.append(pat("gull_dive", "Gull Dive", "sweep", 420, 4, gull))

    # Rogue wave: four 16 px crests make a wall from the right with a 36 px gap that moves top, bottom, middle.
    wave = []
    for at, ys in ((30, (70, 86, 102, 118)), (220, (106, 122, 138, 154)), (410, (70, 86, 138, 154))):
        for y in ys:
            wave.append(fr(at, pt(X2 + 6, y), 1.5, 180, life=130, size=16))
    out.append(pat("wave_crest", "Crest Wall", "wall", 560, 4, wave))

    # Rope knot: loops that tighten; each rope enters from an edge, curls and spirals in as it slows.
    # A rope enters from a side edge heading up, curls (curve 2.5 degrees a step, radius about 46 px) and tightens
    # because it slows (accel -0.006), so the loop closes in on its own centre. Left ropes curl clockwise, right ropes
    # counterclockwise, so each loop centre sits inside the box (x about 89 and 159).
    knot = []
    for at, yl, yr in ((30, 130, 104), (190, 108, 134), (350, 122, 110)):
        knot.append(fr(at, pt(X1 - 14, yl), 2.0, 270, accel=-0.006, curve=2.5, life=150))
        knot.append(fr(at + 24, pt(X2 + 6, yr), 2.0, 270, accel=-0.006, curve=-2.5, life=150))
    out.append(pat("rope_knot_tighten", "Tightening Knot", "spiral", 520, 4, knot))

    # Bilge slime: globs lob in, decelerate and splat; each leaves a puddle that lingers (speed 0, life runs on).
    slime = []
    for at, x, speed in ((30, 90, 1.6), (65, 160, 2.0), (100, 120, 2.4), (135, 70, 1.8), (170, 140, 1.5),
                         (205, 100, 2.2), (240, 175, 2.4), (275, 80, 2.0)):
        slime.append(fr(at, pt(x, Y1 - 8), speed, 90, accel=-0.03, life=120))
    out.append(pat("slime_splat", "Bilge Splat", "lob", 420, 4, slime))

    # Whistle: a ring of four whistle blasts bursts from a point and expands, turning a little as it grows.
    ring = []
    for at, origin in ((30, pt(88, 100)), (100, pt(168, 100)), (170, pt(88, 140)), (240, pt(168, 140))):
        ring.append(fr(at, origin, 1.0, 45, count=4, spread=270, accel=0.015, curve=1, life=64))
    out.append(pat("whistle_rings", "Whistle Rings", "ring", 330, 4, ring))

    # Rum bottle: a bottle is lobbed in an arc from the right and shatters in three shards where it lands.
    # The shard point is the bottle's own landing point (tools/gen_attack_patterns.py computes it from the arc).
    bottle = []
    for at, y0 in ((30, 150), (150, 120), (270, 150)):
        life = 56
        bx, by = arc_end(X2 + 8, y0, 2.4, 225, -2.4, life)
        bottle.append(fr(at, pt(X2 + 8, y0), 2.4, 225, curve=-2.4, life=life))
        bx = min(max(bx, X1 + 8), X2 - 16)
        by = min(max(by, Y1 + 8), Y2 - 16)
        bottle.append(fr(at + life, pt(bx, by), 1.4, 270, count=3, spread=100, life=60, amp=0.5, period=20))
    out.append(pat("rum_bottle_lob", "Rum Lob", "lob", 400, 4, bottle))

    # Cutlass: a three crescent slash sweeps in a quarter circle from a corner, then another from the other side.
    cut = []
    for at, origin, angle, curve in ((30, pt(X2 - 10, Y1 - 8), 180, -1.7), (120, pt(X1 + 2, Y1 - 8), 0, 1.7),
                                     (210, pt(X2 - 10, Y1 - 8), 180, -1.7), (300, pt(X1 + 2, Y1 - 8), 0, 1.7)):
        cut.append(fr(at, origin, 2.4, angle, count=4, spread=36, delay=3, curve=curve, life=85))
    out.append(pat("cutlass_sweep", "Cutlass Sweep", "sweep", 420, 4, cut))
    return out


def arc_end(x, y, speed, angle, curve, steps):
    """Where a hazard with this launch ends (the engine's own maths: screen angle mirrored once, curve negated)."""
    import math
    d = (360 - angle % 360) % 360
    c = -curve
    for _ in range(steps):
        d += c
        x += speed * math.cos(math.radians(d))
        y -= speed * math.sin(math.radians(d))
    return round(x), round(y)


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    rows = {p["id"]: p for p in data["patterns"]}
    for p in build():
        rows[p["id"]] = p
    data["patterns"] = list(rows.values())
    PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("patterns now:", len(data["patterns"]))


if __name__ == "__main__":
    main()
