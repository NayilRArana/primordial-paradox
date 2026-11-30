"""Rebuild Percy's three patterns and add Morgan's stamp grid (card POLISH PATTERNS 2, 2026-11-30).
Each Percy pattern is a short sequence of stages that mixes two primitives, and the ids stay (percy_rain, percy_wall,
percy_fan) because the phase rows and the pool order are pinned by tests. Pool order means phase 3 draws from all three.
Rules kept: at most 4 hazards alive (check_data peak), speed 0.25 to 4.0, no spawn near the marker (engine), aim fixed.
Telegraphs live in the data, since the engine only flashes 12 steps: a GLINT is a slow 8 px hazard parked at the lane
edge for 30 steps (the minimum life), then the fast thrust leaves the same lane; a LIGHTNING glint sits at the top rim
of its column the same way. A glint is a real hazard but sits on the rim, so it never blocks the safe path.
Usage: python tools/gen_percy_patterns.py   (then python tools/sync_data.py)"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_attack_patterns import fr, pt, pat, X1, X2, Y1, Y2, PATH  # noqa: E402

CX, CY = (X1 + X2) // 2, (Y1 + Y2) // 2


def glint(at, x, y):
    """Parked 8 px marker hazard: speed 0.25 for the 30 step minimum life."""
    return fr(at, pt(x, y), 0.25, 0, life=30)


def thrust(at, y, speed=3.0, count=2, side="R", gap=10):
    """Telegraphed trident thrust: a glint at the lane edge, then count prongs 30 steps later from the same lane."""
    if side == "R":
        return [glint(at, X2 - 22, y), fr(at + 30, pt(X2 + 8, y), speed, 180, count=count, delay=gap, life=80)]
    return [glint(at, X1 + 14, y), fr(at + 30, pt(X1 - 16, y), speed, 0, count=count, delay=gap, life=80)]


def bolt(at, x, speed=3.6):
    """Lightning: a glint on the top rim, then the bolt falls down the same column and fades after 38 steps."""
    return [glint(at, x, Y1 + 2), fr(at + 30, pt(x, Y1 - 8), speed, 90, life=38)]


def crest(at, y, side="R", speed=2.0):
    x, a = (X2 + 6, 180) if side == "R" else (X1 - 22, 0)
    return fr(at, pt(x, y), speed, a, life=120, size=16)


def build():
    out = []

    # Phase 1, calm possessed: tide rain, then trident thrusts down telegraphed lanes, then two wave snakes
    # (wobbling 8 px) that sweep across, the last one under falling rain.
    f = [fr(30, "top", 1.7, 90, count=2, spread=24, life=80, jitter=10)]
    f += thrust(120, 84) + thrust(215, 148, count=2) + thrust(310, 114, side="L")
    f += [fr(410, pt(X1 - 16, 96), 2.0, 0, count=2, delay=12, life=100, amp=8, period=40),
          fr(520, "top", 1.8, 90, count=2, spread=30, life=80, jitter=10),
          fr(520, pt(X2 + 8, 142), 1.9, 180, count=2, delay=12, life=100, amp=8, period=40)]
    out.append(pat("percy_rain", "Calm Tide", "rain", 640, 4, f))

    # Phase 2, the tide turned: rising crest pass (gap low), receding pass (gap high), crossing currents that swap
    # lanes, and a whirlpool: two bullets slow as they circle, so the loop shrinks and pulls inward.
    f = []
    for at, ys in ((30, (78, 94, 110)), (190, (114, 130, 146))):
        f += [crest(at, y, speed=1.8) for y in ys]
    f += [fr(350, pt(X2 + 8, 82), 1.9, 180, count=2, delay=12, life=100),
          fr(350, pt(X1 - 16, 142), 1.9, 0, count=2, delay=12, life=100),
          fr(460, pt(X2 + 8, 142), 1.9, 180, count=2, delay=12, life=100),
          fr(460, pt(X1 - 16, 82), 1.9, 0, count=2, delay=12, life=100)]
    # Whirlpool: arms start on the left and right of the centre heading up and down, turn 3 degrees a step and slow
    # (accel -0.012), so each loop is smaller than the last and both pull in to the middle; the second pass turns the
    # other way. The outer ring (about 40 px from the centre) stays clear until the loops have shrunk.
    f += [fr(580, pt(88, 116), 2.2, 270, curve=3, accel=-0.012, life=120),
          fr(588, pt(164, 116), 2.2, 90, curve=3, accel=-0.012, life=120)]
    f += [fr(690, pt(164, 116), 2.2, 270, curve=-3, accel=-0.012, life=100),
          fr(698, pt(88, 116), 2.2, 90, curve=-3, accel=-0.012, life=100)]
    out.append(pat("percy_wall", "Turning Tide", "wall", 760, 4, f))

    # Phase 3, the whole sea: lightning columns, rotating spokes, a closing circle that closes one gap at a time, and
    # a final tsunami: three 16 px crests leave two 26 px gaps, then the same wall shifted.
    f = []
    for at, xs in ((30, (96,)), (75, (172,)), (120, (60,)), (165, (134,))):
        for x in xs:
            f += bolt(at, x)
    f += [fr(260, "centre", 1.7, 45, count=4, spread=270, curve=2, life=70),
          fr(340, "centre", 1.7, 20, count=4, spread=270, curve=-2, life=70)]
    for at in (430,):
        for i in range(4):
            th = math.radians(-90 + 90 * i)
            f.append(fr(at + 7 * i, pt(round(CX + 46 * math.cos(th)) - 8, round(CY + 46 * math.sin(th)) - 8),
                        1.4, (math.degrees(th) + 180) % 360, curve=1, life=60, size=16))
    f += [crest(560, 70, speed=2.3), crest(560, 112, speed=2.3), crest(560, 154, speed=2.3)]
    f += [crest(690, 82, speed=2.3), crest(690, 124, speed=2.3)]
    out.append(pat("percy_fan", "Whole Sea", "wall", 780, 4, f))

    # Morgan: stamp grid. Four stamps thump down in columns and slow to a stop (accel -0.04), pressing a lingering
    # mark; the lane between the middle pair is 40 px wide and the next grid shifts it left, then right.
    f = []
    for at, xs in ((30, (72, 100, 156, 184)), (150, (72, 88, 128, 156)), (270, (100, 128, 184, 200))):
        for i, x in enumerate(xs):
            f.append(fr(at + 6 * i, pt(x, Y1 - 12), 2.4 - 0.2 * (i % 2), 90, accel=-0.04, life=70))
    out.append(pat("officer_stamp_grid", "Stamp Grid", "rain", 380, 4, f))
    return out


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
