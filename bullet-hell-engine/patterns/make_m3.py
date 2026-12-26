"""Generate patterns/m3.json (REBUILD 1.9, wave 2 W2, promoted W2P).

The bhe.recipe loader compiles the REBUILD 1.3 fields directly:
mode, lines and shifts at pattern level, fade, unseen and echo at
frame level, and actor at pattern level. The values that stood in
each pattern's fx object now live in those fields. Patterns that
were written in compilable stand-in form keep their frames; the
promoted fields sit beside them.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BALL = "spr_pp_bul_ball"
LINES = [95, 120, 145]


def frame(at, origin, angle=0, speed=1.5, count=1, spread=0, size=8, life=200,
          delay=0, accel=0.0, curve=0.0, jitter=0, sprite=None, warn=None,
          moves=None, min_band=None, fade=None, unseen=None, echo=None):
    out = {
        "at": at, "count": count, "spread": spread, "origin": origin,
        "speed": speed, "angle": angle, "accel": accel, "curve": curve,
        "life": life, "size": size, "delay": delay, "jitter_angle": jitter,
        "wobble": {"amp": 0, "period": 60},
    }
    if sprite is not None:
        out["sprite"] = sprite
    if warn is not None:
        out["warn"] = warn
    if moves is not None:
        out["moves"] = moves
    if min_band is not None:
        out["min_band"] = min_band
    if fade is not None:
        out["fade"] = fade
    if unseen is not None:
        out["unseen"] = unseen
    if echo is not None:
        out["echo"] = echo
    return out


def pt(x, y):
    return {"x": x, "y": y}


def sorted_frames(frames):
    return sorted(frames, key=lambda f: f["at"])


def all_three():
    frames = []
    # Free, 0 to 149: aimed fans from the top corners and the top.
    frames.append(frame(10, pt(56, 74), speed=1.6, count=3, spread=50, life=170, sprite=BALL))
    frames.append(frame(60, pt(200, 74), speed=1.6, count=3, spread=50, life=170, sprite=BALL))
    frames.append(frame(110, pt(128, 62), speed=1.7, count=2, spread=30, life=170, sprite=BALL))
    # Guard from 150 to 389: one shot at a time from alternating sides.
    sides = [(pt(40, 120), 0), (pt(128, 62), 90), (pt(216, 120), 180), (pt(128, 178), 270)]
    for i in range(9):
        origin, angle = sides[i % 4]
        frames.append(frame(150 + i * 28, origin, angle=angle, speed=1.9 + (i % 3) * 0.1,
                            life=150, sprite=BALL))
    # Lines from 390 to 619: shots along the three line heights.
    for i in range(13):
        y = LINES[i % 3]
        frames.append(frame(390 + i * 36, pt(40, y), angle=0, speed=1.7, life=160,
                            sprite=BALL, **({"min_band": 1} if i >= 8 else {})))
        y2 = LINES[(i + 1) % 3]
        frames.append(frame(390 + i * 36 + 18, pt(216, y2), angle=180, speed=1.7, life=160,
                            sprite=BALL))
    # Free again from 620.
    frames.append(frame(620, pt(128, 74), speed=1.5, count=3, spread=60, life=170, sprite=BALL))
    frames.append(frame(680, pt(64, 80), speed=1.6, count=4, spread=80, life=170,
                        sprite=BALL, min_band=2))
    # Former fx note: free fans before 150, one aimed shot at a time
    # from alternating sides from 150 to 389, shots along heights
    # 95, 120 and 145 from 390 to 619, and free fans from 620.
    # Top level lines only come with mode lines, so the fx lines
    # value lives on the shift to lines at 390.
    return {
        "id": "m3_all_three", "name": "All At Once", "shape": "fan",
        "length": 740, "aim": "at_marker", "max_concurrent": 12,
        "mode": "free",
        "shifts": [
            {"at": 150, "mode": "guard"},
            {"at": 390, "mode": "lines", "lines": LINES},
            {"at": 620, "mode": "free"},
        ],
        "frames": sorted_frames(frames),
    }


def atlas_ceiling():
    frames = []
    rock = "spr_pp_bul_rock"
    xs = [68, 96, 124, 152, 180, 204]
    # Ceiling rows with one rotating gap.
    for r, at in enumerate((10, 90, 170, 250)):
        gap = (r * 2) % len(xs)
        for i, x in enumerate(xs):
            if i == gap:
                continue
            frames.append(frame(at, pt(x, 58), angle=90, speed=1.1, size=16, life=260, sprite=rock))
    # Standing ceiling blocks that aim, then drop (guard pressure from above).
    for at, x in ((60, 96), (180, 160), (300, 96), (420, 160)):
        frames.append(frame(at, pt(x, 58), angle=90, speed=0, size=32, life=300, warn=24,
                            sprite=rock,
                            moves=[{"after": 24, "aim": True}, {"after": 36, "speed": 1.4}]))
    # Single side and bottom shots, the turns a shield must answer.
    for at, origin, angle in (
        (130, pt(40, 120), 0), (210, pt(216, 120), 180), (330, pt(128, 178), 270),
        (410, pt(40, 120), 0), (490, pt(216, 120), 180),
    ):
        frames.append(frame(at, origin, angle=angle, speed=1.8, life=170, sprite=BALL))
    # A tighter closing row, then two single drops.
    for i, x in enumerate(xs):
        if i in (2, 3):
            continue
        frames.append(frame(560, pt(x, 58), angle=90, speed=1.3, size=16, life=260, sprite=rock))
    frames.append(frame(620, pt(128, 58), angle=90, speed=1.2, size=16, life=220, sprite=rock))
    frames.append(frame(660, pt(96, 58), angle=90, speed=1.2, size=16, life=220, sprite=rock))
    # Former fx note: ceiling rows from the top with a rotating gap,
    # standing blocks that aim then drop, and single shots from the
    # sides and below for the shield to turn to, in guard mode.
    return {
        "id": "m3_atlas_ceiling", "name": "The Ceiling Holds", "shape": "wall",
        "length": 700, "aim": "fixed", "max_concurrent": 16,
        "mode": "guard",
        "frames": sorted_frames(frames),
    }


def prometheus_chains():
    frames = []
    chain = "spr_pp_bul_chain"
    fire = "spr_pp_bul_fire"
    # Shots along the three lines, alternating sides.
    for i in range(16):
        y = LINES[i % 3]
        frames.append(frame(10 + i * 34, pt(40, y), angle=0, speed=1.6, life=180, sprite=chain))
        y2 = LINES[(i + 2) % 3]
        frames.append(frame(27 + i * 34, pt(216, y2), angle=180, speed=1.6, life=180, sprite=chain))
    # Chain links that hang, aim, dive and break at the far edge.
    for at, x in ((80, 80), (200, 176), (440, 80), (560, 176)):
        frames.append(frame(at, pt(x, 62), angle=90, speed=0, size=16, life=300, warn=20,
                            sprite=chain,
                            moves=[{"after": 20, "aim": True}, {"after": 30, "speed": 2.2},
                                   {"after": "edge", "burst": {"count": 5, "spread": 120, "speed": 1.1,
                                                              "life": 120, "size": 8}}]))
    # Fire bursts from a hanging link, centre and low.
    for at, origin in ((300, pt(128, 90)), (500, pt(128, 150))):
        frames.append(frame(at, origin, angle=90, speed=0, size=16, life=200, warn=20, sprite=fire,
                            moves=[{"after": 30, "burst": {"count": 8, "spread": 360, "speed": 1.4,
                                                           "life": 140, "size": 8, "sprite": fire}}]))
    # Drops crossing the lines between the along line shots.
    for at, x in ((140, 88), (320, 168), (480, 88), (620, 168)):
        frames.append(frame(at, pt(x, 58), angle=90, speed=1.8, life=200, sprite=chain))
    # Former fx note: shots run along heights 95, 120 and 145 from
    # both sides, chain links hang then aim and dive and break at
    # the edge, and fire bursts loose from hanging links.
    return {
        "id": "m3_prometheus_chains", "name": "Chain Fire", "shape": "lob",
        "length": 690, "aim": "fixed", "max_concurrent": 16,
        "mode": "lines", "lines": LINES,
        "frames": sorted_frames(frames),
    }


def konrad_return():
    frames = []
    ball = BALL
    echo_sprite = "spr_pp_bul_echo"
    # Free, 0 to 199: corner fans and one slow curling ring.
    frames.append(frame(10, pt(56, 74), angle=45, speed=1.5, count=3, spread=40, life=180, sprite=ball))
    frames.append(frame(80, pt(200, 74), angle=135, speed=1.5, count=3, spread=40, life=180, sprite=ball))
    frames.append(frame(40, pt(128, 120), angle=0, speed=1.0, count=5, spread=360, curve=1.5,
                        life=240, sprite="spr_pp_bul_shade"))
    frames.append(frame(150, pt(128, 62), angle=90, speed=1.6, count=4, spread=70, life=180, sprite=ball))
    # Guard, 200 to 449: single shots from alternating sides.
    sides = [(pt(40, 120), 0), (pt(128, 62), 90), (pt(216, 120), 180), (pt(128, 178), 270)]
    for i in range(10):
        origin, angle = sides[i % 4]
        frames.append(frame(200 + i * 26, origin, angle=angle, speed=1.7 + (i % 3) * 0.1,
                            life=150, sprite=ball))
    # Slow standing clocks in the guard stretch: aim, then crawl.
    for at, x in ((260, 96), (380, 160)):
        frames.append(frame(at, pt(x, 62), angle=90, speed=0, size=16, life=300, warn=20,
                            sprite="spr_pp_bul_clock",
                            moves=[{"after": 20, "aim": True}, {"after": 36, "speed": 0.9}]))
    # Lines, 450 to 649: shots along the three heights.
    for i in range(7):
        y = LINES[i % 3]
        frames.append(frame(450 + i * 30, pt(40, y), angle=0, speed=1.6, life=170, sprite=ball))
        y2 = LINES[(i + 1) % 3]
        frames.append(frame(450 + i * 30 + 15, pt(216, y2), angle=180, speed=1.6, life=170, sprite=ball))
    # Free again, 650 to 799: fans and a slow ring the other way.
    frames.append(frame(650, pt(56, 74), angle=45, speed=1.5, count=3, spread=50, life=180, sprite=ball))
    frames.append(frame(700, pt(128, 120), angle=0, speed=0.9, count=5, spread=360, curve=-1.5,
                        life=240, sprite="spr_pp_bul_shade"))
    frames.append(frame(740, pt(200, 74), angle=135, speed=1.6, count=3, spread=50, life=180, sprite=ball))
    # Echo snapshots: stationary warn hazards every 45 ticks from 120.
    spots = [pt(96, 100), pt(160, 100), pt(128, 145), pt(80, 135)]
    at = 120
    i = 0
    while at < 760:
        frames.append(frame(at, spots[i % len(spots)], angle=0, speed=0, size=16, life=60, warn=20,
                            sprite=echo_sprite,
                            moves=[{"after": 45, "burst": {"count": 3, "spread": 120, "speed": 0.7,
                                                           "life": 60, "size": 8}}]))
        at += 45
        i += 1
    # Former fx note: free fans, guard singles, shots along heights
    # 95, 120 and 145, then free again, with slow curling rings and
    # standing clocks that crawl. Echo snapshots stood in for the
    # trail; the echo field now carries delay 120, every 45, size 16,
    # warn 20 and life 60 on every frame.
    echo = {"delay": 120, "every": 45, "size": 16, "warn": 20, "life": 60}
    for f in frames:
        f["echo"] = dict(echo)
    return {
        "id": "m3_konrad_return", "name": "The Past Returns", "shape": "fan",
        "length": 800, "aim": "fixed", "max_concurrent": 16,
        "mode": "free",
        "shifts": [
            {"at": 200, "mode": "guard"},
            {"at": 450, "mode": "lines", "lines": LINES},
            {"at": 650, "mode": "free"},
        ],
        "frames": sorted_frames(frames),
    }


def morgan_rum():
    frames = []
    bottle = "spr_pp_bul_bottle"
    rum = "spr_pp_bul_rum"
    fire = "spr_pp_bul_fire"

    def lob(at, origin, angle, curve):
        return frame(at, origin, angle=angle, speed=1.7, curve=curve, size=16, life=300,
                     sprite=bottle,
                     moves=[{"after": "edge", "speed": 0},
                            {"after": 14, "burst": {"count": 6, "spread": 360, "speed": 1.3,
                                                    "life": 100, "size": 8}}])

    frames.append(lob(10, pt(48, 110), 0, 1.2))
    frames.append(lob(80, pt(48, 100), 0, 1.2))
    frames.append(lob(150, pt(48, 120), 0, 1.2))
    frames.append(lob(45, pt(208, 110), 180, -1.2))
    frames.append(lob(115, pt(208, 100), 180, -1.2))
    frames.append(lob(185, pt(208, 120), 180, -1.2))
    # Pour flood from the top, one rotating gap, then from the left.
    xs = [64, 88, 112, 136, 160, 184]
    for r, at in enumerate((240, 300, 360, 420)):
        gap = r % len(xs)
        for i, x in enumerate(xs):
            if i == gap:
                continue
            frames.append(frame(at, pt(x, 54), angle=90, speed=1.0, life=300, sprite=rum))
    ys = [84, 108, 132, 156]
    for r, at in enumerate((270, 330, 390)):
        gap = (r + 1) % len(ys)
        for i, y in enumerate(ys):
            if i == gap:
                continue
            frames.append(frame(at, pt(40, y), angle=0, speed=1.2, life=280, sprite=rum))
    # Fire bursts from standing hazards.
    frames.append(frame(470, pt(128, 90), angle=90, speed=0, size=16, life=200, warn=24, sprite=fire,
                        moves=[{"after": 24, "burst": {"count": 12, "spread": 360, "speed": 1.6,
                                                       "life": 160, "size": 8, "sprite": fire}}]))
    frames.append(frame(560, pt(80, 130), angle=90, speed=0, size=16, life=200, warn=24, sprite=fire,
                        moves=[{"after": 24, "burst": {"count": 8, "spread": 360, "speed": 1.4,
                                                       "life": 140, "size": 8, "sprite": fire}}]))
    frames.append(lob(620, pt(48, 110), 0, 1.2))
    frames.append(lob(660, pt(208, 110), 180, -1.2))
    # Former fx note: lobbed bottles curve to the far edge and burst,
    # the pour is flood rows from the top and the left with a rotating
    # gap, and the fire is standing hazards that burst in a ring.
    # The fx actor string stands become pose acts with gaps to the
    # pour at 240, the drink at 450 and the first fire burst at 470.
    # No art sheet gives Morgan pose hands, so hands are offsets from
    # the feet in the same range as the other actors.
    return {
        "id": "m3_morgan_rum", "name": "Rum Flood", "shape": "lob",
        "length": 730, "aim": "fixed", "max_concurrent": 20,
        "actor": {
            "at": pt(128, 170), "face": "right", "pose": "stand",
            "poses": {
                "stand": {"hand": pt(14, -28), "frames": 1},
                "leap": {"hand": pt(22, -60), "frames": 1},
                "strike": {"hand": pt(28, -50), "frames": 1},
                "pour": {"hand": pt(18, -62), "frames": 1},
                "drink": {"hand": pt(16, -64), "frames": 1},
            },
            "length": 62,
            "sprite": "morgan_pirate_big", "weapon": "bident",
            "acts": [
                {"after": 0, "pose": "stand"},
                {"after": 240, "pose": "pour"},
                {"after": 210, "pose": "drink"},
                {"after": 20, "pose": "strike"},
            ],
        },
        "frames": sorted_frames(frames),
    }


def mika_fades():
    frames = []
    faint = "spr_pp_bul_mika_faint"
    for at, origin in ((10, pt(128, 62)), (70, pt(88, 74)), (130, pt(168, 74))):
        frames.append(frame(at, origin, angle=90, speed=1.2, count=3, spread=60, life=180, sprite=faint))
    for at, origin, angle in ((190, pt(56, 80), 30), (230, pt(200, 80), 150), (270, pt(128, 62), 90)):
        frames.append(frame(at, origin, angle=angle, speed=1.4, size=8, life=170, sprite=faint))
    frames.append(frame(310, pt(96, 74), angle=60, speed=1.0, life=150, sprite=faint))
    frames.append(frame(340, pt(160, 74), angle=120, speed=1.0, life=150, sprite=faint))
    # Former fx note: faint sprite names and thinning gentle fans,
    # and nothing spawns after 340, so the fight ends as she fades
    # and leaves. The fx fade segments become per frame fade on
    # frames at or after each segment at. The fx actor becomes a
    # minimal actor, unseen from an act at 300.
    for f in frames:
        f["fade"] = {"solid": 24, "faint": 36} if f["at"] < 190 else {"solid": 20, "faint": 40}
    return {
        "id": "m3_mika_fades", "name": "Gone Now", "shape": "fan",
        "length": 430, "aim": "fixed", "max_concurrent": 8,
        "actor": {
            "at": pt(128, 170), "face": "right", "pose": "idle",
            "poses": {"idle": {"hand": pt(14, -28), "frames": 1}},
            "length": 48,
            "sprite": "mika_big",
            "acts": [
                {"after": 0, "pose": "idle"},
                {"after": 300, "unseen": True},
            ],
        },
        "frames": sorted_frames(frames),
    }


PATTERNS = [all_three(), atlas_ceiling(), prometheus_chains(), konrad_return(), morgan_rum(), mika_fades()]


def main():
    data = {"format": 1, "kind": "patterns", "patterns": PATTERNS}
    (HERE / "m3.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
