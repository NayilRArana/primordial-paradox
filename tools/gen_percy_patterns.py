"""(2026-11-30 godly pass: Percy rebuilt again with big sprites, telegraph fx and mercy band groups; see build_percy.)
Rebuild Percy's three patterns and add Morgan's stamp grid (card POLISH PATTERNS 2, 2026-11-30).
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
TRI, TSU, BOLT, BLADE = "spr_pp_bul_trident_spin", "spr_pp_bul_tsunami", "spr_pp_bul_bolt_spin", "spr_pp_bul_blade_spin"


def hz(sprite, at, origin, speed, angle, size=16, band=None, **kw):
    """A hazard group with its own sprite and, optionally, the mercy band it first appears at."""
    f = fr(at, origin, speed, angle, size=size, **kw)
    f["sprite"] = sprite
    if band:
        f["min_band"] = band
    return f


def fx(at, kind, dur, band=None, **kw):
    d = {"at": at, "kind": kind, "dur": dur}
    d.update(kw)
    if band:
        d["min_band"] = band
    return d


def lane(at, y, h, band=None):
    return fx(at, "lane", 30, band, y=y, h=h)


def column(at, x, w=16, band=None):
    return fx(at, "column", 30, band, x=x, w=w)


def ring(at, r0, r1, dur=30):
    return fx(at, "ring", dur, x=CX, y=CY, w=r0, h=r1)


def bolt_hz(at, x, band=None):
    """A lightning bolt: two stacked 16 px segments falling together (a 32 px jagged bolt), announced by a column."""
    return [hz(BOLT, at, pt(x, Y1 - 16), 3.6, 90, life=45, band=band), hz(BOLT, at, pt(x, Y1 - 32), 3.6, 90, life=45, band=band)]


def strike(at, x, band=None):
    """Column telegraph 30 steps ahead, then white flash and shake as the bolt lands."""
    return [column(at - 30, x, 16, band), fx(at, "flash", 6, band), fx(at, "shake", 10, band)]


def thrust_hz(at, y, speed=3.0, count=2, side="R", band=None):
    if side == "R":
        return hz(TRI, at, pt(X2 + 8, y), speed, 180, count=count, delay=12, life=80, band=band)
    return hz(TRI, at, pt(X1 - 24, y), speed, 0, count=count, delay=12, life=80, band=band)


def tiles(at, ys, speed, side="R"):
    out = []
    for y in ys:
        if side == "R":
            out.append(hz(TSU, at, pt(X2 + 8, y), speed, 180, size=32, life=140))
        else:
            out.append(hz(TSU, at, pt(X1 - 40, y), speed, 0, size=32, life=140))
    return out


def pat_fx(pid, name, shape, length, conc, frames, fxs):
    p = pat(pid, name, shape, length, conc, frames)
    p["fx"] = sorted(fxs, key=lambda e: e["at"])
    return p


def build_percy():
    out = []
    # Phase 1, TIDE BREAKER (calm teal): trident thrusts down lit lanes, two tidal walls whose gap rises and falls, and
    # a volley of spinning crescent blades that drift in slowly and then accelerate (the slow entry is their telegraph).
    f = [thrust_hz(50, 86), thrust_hz(120, 146), thrust_hz(120, 116, count=1, band=1), thrust_hz(190, 106, side="L"),
         thrust_hz(190, 146, side="L", count=1, band=2)]
    f += tiles(270, (70, 138), 1.5) + tiles(370, (106, 138), 1.5)
    f += [hz(BLADE, 520, pt(X2 + 8, y), 1.0, 180, accel=0.03, life=95, delay=0, band=(2 if y == 146 else None))
          for y in (74, 110, 146)]
    x = [fx(0, "name", 70, text="TIDE BREAKER", alt=["BREAKER RISES", "THE DEEP CALLS"]), fx(0, "tint", 1, power=0),
         fx(10, "raise", 30), fx(20, "lane", 30, y=86, h=16), fx(50, "plant", 14, power=1),
         lane(90, 146, 16), lane(90, 116, 16, 1), fx(120, "plant", 14, power=1),
         lane(160, 106, 16), lane(160, 146, 16, 2), fx(190, "plant", 14, power=1),
         lane(240, 70, 32), lane(240, 138, 32), fx(270, "shake", 14, power=1), fx(270, "plant", 12, power=1),
         lane(340, 106, 64), fx(370, "shake", 14, power=1), fx(370, "plant", 12, power=1),
         fx(490, "raise", 30), fx(520, "flash", 6, band=1), fx(520, "shake", 10, band=1)]
    out.append(pat_fx("percy_rain", "Tide Breaker", "rain", 620, 4, f, x))

    # Phase 2, THE TIDE TURNS (storm, rain outside the box, darker field): crossing currents of 32 px water, lightning
    # columns, a whirlpool (a drawn ring that tightens, then two double helix arms of spinning crescents), and
    # crescents that cross diagonally.
    f = tiles(50, (70,), 1.8) + tiles(50, (138,), 1.8, side="L") + tiles(150, (70,), 1.8, side="L") + tiles(150, (138,), 1.8)
    for at, x_, b in ((260, 100, None), (310, 160, None), (350, 52, 1)):
        f += bolt_hz(at, x_, b)
    f += [hz(BLADE, 440, pt(84, 112), 2.2, 270, curve=3, accel=-0.012, life=120),
          hz(BLADE, 448, pt(160, 112), 2.2, 90, curve=3, accel=-0.012, life=120),
          hz(BLADE, 560, pt(160, 112), 2.2, 270, curve=-3, accel=-0.012, life=100, band=1),
          hz(BLADE, 568, pt(84, 112), 2.2, 90, curve=-3, accel=-0.012, life=100, band=1),
          hz(BLADE, 650, pt(X2 + 8, Y1), 1.0, 135, accel=0.03, life=100, count=2, delay=12),
          hz(BLADE, 700, pt(X1 - 24, Y2 - 16), 1.0, 315, accel=0.03, life=100, count=2, delay=12, band=2)]
    x = [fx(0, "name", 70, text="THE TIDE TURNS", alt=["STORM ANSWERS", "LEVIATHAN WRATH"]), fx(0, "tint", 1, power=1),
         fx(10, "raise", 30), lane(20, 70, 32), lane(20, 138, 32), fx(50, "shake", 14, power=1),
         lane(120, 70, 32), lane(120, 138, 32), fx(150, "shake", 14, power=1)]
    x += strike(260, 100) + strike(310, 160) + strike(350, 52, 1)
    x += [ring(400, 44, 22, 40), fx(440, "shake", 8, power=1), ring(530, 44, 22, 30), fx(560, "plant", 10, power=1)]
    x += [fx(620, "raise", 30), fx(650, "flash", 6, band=1), fx(650, "shake", 10, band=1)]
    out.append(pat_fx("percy_wall", "The Tide Turns", "wall", 740, 4, f, x))

    # Phase 3, THE WHOLE SEA (near black, lightning): a triple strike, rotating spokes of spinning tridents, a closing
    # circle of crescents, and the great waves: two 32 px walls leave two gaps, then shift; the top band adds a third.
    f = []
    for at, x_, b in ((60, 76, None), (90, 148, None), (120, 112, None), (170, 44, 1)):
        f += bolt_hz(at, x_, b)
    f += [hz(TRI, 260, "centre", 1.5, 45, count=4, spread=270, curve=2, life=75),
          hz(TRI, 350, "centre", 1.5, 20, count=4, spread=270, curve=-2, life=75)]
    for i in range(4):
        th = math.radians(-90 + 90 * i)
        f.append(hz(BLADE, 470 + 7 * i, pt(round(CX + 46 * math.cos(th)) - 8, round(CY + 46 * math.sin(th)) - 8),
                    1.4, (math.degrees(th) + 180) % 360, curve=1, life=60))
    f += tiles(560, (70, 120), 2.2) + tiles(650, (86, 136), 2.2)
    for h in tiles(740, (70, 102), 2.2):
        h["min_band"] = 2
        f.append(h)
    x = [fx(0, "name", 70, text="THE WHOLE SEA", alt=["THE DEEP CALLS", "ABYSSAL CROWN"]), fx(0, "tint", 2, power=2),
         fx(0, "raise", 30)]
    x += strike(60, 76) + strike(90, 148) + strike(120, 112) + strike(170, 44, 1)
    x += [ring(230, 10, 46, 30), fx(260, "shake", 8, power=1), ring(320, 46, 10, 30), fx(350, "shake", 8, power=1),
          ring(440, 50, 22, 30), fx(470, "shake", 10, power=2)]
    x += [lane(530, 70, 32), lane(530, 120, 32), fx(560, "flash", 8), fx(560, "shake", 16, power=2), fx(560, "plant", 14, power=2),
          lane(620, 86, 32), lane(620, 136, 32), fx(650, "shake", 16, power=2), fx(650, "plant", 14, power=2),
          lane(710, 70, 64, 2), fx(740, "flash", 8, 2), fx(740, "shake", 16, 2, power=2)]
    out.append(pat_fx("percy_fan", "The Whole Sea", "fan", 790, 4, f, x))
    return out


def build():
    out = build_percy()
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
