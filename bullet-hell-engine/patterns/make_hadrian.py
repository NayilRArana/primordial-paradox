"""Generate patterns/hadrian.json (REBUILD 1.9, wave 2 W2, promoted W2P).

Hadrian's three attacks, made by hand in code. The bhe.recipe
loader compiles actor, vanish, the bident weapon and unseen
(frame and act) directly, so those values live in the real fields.
Hand coordinates are the art sheet hands from the feet: the sheet
hand pixel minus the sheet foot point (32, 78). Each pose frame
is its index on the spr_pp_hadrian_edge sheet.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Sheet hands from enemies/art/spr_pp_hadrian_edge.json, as offsets
# from its foot point (32, 78). Sheet order is stand0, stand1,
# ready, leap, strike, cast.
EDGE_POSES = {
    "stand0": {"hand": {"x": 14, "y": -28}, "frames": [0]},
    "stand1": {"hand": {"x": 14, "y": -27}, "frames": [1]},
    "ready": {"hand": {"x": 10, "y": -26}, "frames": [2]},
    "leap": {"hand": {"x": 22, "y": -60}, "frames": [3]},
    "strike": {"hand": {"x": 28, "y": -50}, "frames": [4]},
    "cast": {"hand": {"x": 20, "y": -70}, "frames": [5]},
}
UNSEEN = {"seen": 12, "hidden": 30}


def frame(at, origin, angle=0, speed=1.5, count=1, spread=0, size=8, life=200,
          delay=0, accel=0.0, curve=0.0, jitter=0, sprite=None, warn=None, moves=None,
          unseen=None):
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
    if unseen is not None:
        out["unseen"] = unseen
    return out


def pt(x, y):
    return {"x": x, "y": y}


def packets():
    frames = []
    gap_ys = [88, 116, 144, 116]
    for comb in range(7):
        at = 10 + comb * 95
        speed = round(1.2 + comb * 0.08, 2)
        offset = 14 if comb % 2 else 0
        teeth = []
        y = 74 + offset
        while y <= 162:
            teeth.append(y)
            y += 28
        gap_y = gap_ys[comb % len(gap_ys)]
        gap = min(range(len(teeth)), key=lambda i: abs(teeth[i] - gap_y))
        sides = []
        if comb == 6:
            sides = [(40, 0, "spr_pp_bul_packet"), (216, 180, "spr_pp_bul_cable")]
        elif comb % 2 == 0:
            sides = [(40, 0, "spr_pp_bul_packet")]
        else:
            sides = [(216, 180, "spr_pp_bul_cable")]
        for x, angle, sprite in sides:
            for i, ty in enumerate(teeth):
                if i == gap:
                    continue
                extra = {"warn": 12} if comb >= 2 else {}
                frames.append(frame(at, pt(x, ty), angle=angle, speed=speed, size=16,
                                    life=260, sprite=sprite,
                                    unseen=dict(UNSEEN) if comb >= 2 else None, **extra))
    frames.sort(key=lambda f: f["at"])
    # Former fx note: from the third comb the teeth carry warn 12
    # and the unseen cycle seen 12 hidden 30. Combs have a tooth
    # every 28 px, sides alternate, the open place moves by half a
    # tooth and then along the comb, and the last two combs cross
    # together.
    return {
        "id": "m3_hadrian_packets", "name": "Packet Loss", "shape": "wall",
        "length": 700, "aim": "fixed", "max_concurrent": 16,
        "frames": frames,
    }


def helm():
    frames = []
    shade = "spr_pp_bul_shade"
    bident = "spr_pp_bul_bident_dir"
    # Opening shade pairs: stand, aim, dive. Steps are after 8 then
    # 42 (was 20 then 30) so no step lands while hidden on the seen
    # 12 hidden 30 cycle; the dive is still at 50 ticks.
    for at, xs in ((10, (64, 168)), (70, (96, 160)), (130, (64, 168))):
        for x in xs:
            frames.append(frame(at, pt(x, 62), angle=90, speed=0, size=16, life=260, warn=20,
                                sprite=shade, unseen=dict(UNSEEN),
                                moves=[{"after": 8, "aim": True}, {"after": 42, "speed": 1.8}]))
    # Unseen thrusts: the line shows for 52, 48, 44 then 42 ticks, then the thrust crosses.
    thrusts = [
        (210, pt(40, 120), 0, 52),
        (300, pt(216, 120), 180, 48),
        (380, pt(128, 58), 90, 44),
        (460, pt(40, 120), 0, 42),
    ]
    for at, origin, angle, line in thrusts:
        frames.append(frame(at, origin, angle=angle, speed=0, size=8, life=160, warn=line,
                            sprite=bident, unseen=dict(UNSEEN),
                            moves=[{"after": line, "speed": 3.0}]))
    # Seen again: three pairs of shades from the top edge, steps
    # retimed as the opening pairs above.
    for at in (570, 630, 690):
        for x in (96, 134):
            frames.append(frame(at, pt(x, 58), angle=90, speed=0, size=16, life=260, warn=20,
                                sprite=shade, unseen=dict(UNSEEN),
                                moves=[{"after": 8, "aim": True}, {"after": 42, "speed": 1.7}]))
    frames.sort(key=lambda f: f["at"])
    # Former fx note: the helm thrusts are standing bident shots that
    # cross at speed 3.0 after their line ticks, and the returned
    # Hadrian throws shade pairs as standing shots that aim then dive.
    # Fx act afters were absolute ticks (0, 210, 300, 380, 460, 540);
    # loader acts take gaps since the last act, so they stand here
    # as 0, 210, 90, 80, 80, 80 and the notes move to this comment:
    # thrust from the left after a 52 tick line, from the right after
    # 48, from above after 44, from the left after 42, then seen
    # again for three pairs of shades.
    return {
        "id": "m3_hadrian_helm", "name": "The Helm", "shape": "fan",
        "length": 800, "aim": "fixed", "max_concurrent": 12,
        "actor": {
            "at": pt(128, 170), "face": "right", "pose": "cast",
            "foot": pt(32, 78), "poses": EDGE_POSES,
            "weapon": "bident", "length": 76,
            "sprite": "spr_pp_hadrian_edge",
            "vanish": "spr_pp_hadrian_vanish",
            "acts": [
                {"after": 0, "pose": "cast", "unseen": True},
                {"after": 210, "unseen": True},
                {"after": 90, "unseen": True},
                {"after": 80, "unseen": True},
                {"after": 80, "unseen": True},
                {"after": 80, "unseen": False},
            ],
        },
        "frames": frames,
    }


def witnesses():
    frames = []
    shade = "spr_pp_bul_shade"
    pair_edges = [
        (pt(82, 58), pt(120, 58), 90),
        (pt(40, 92), pt(40, 130), 0),
        (pt(136, 178), pt(174, 178), 270),
        (pt(216, 101), pt(216, 139), 180),
    ]
    for i in range(7):
        at = 10 + i * 80
        a, b, angle = pair_edges[i % len(pair_edges)]
        for origin in (a, b):
            frames.append(frame(at, origin, angle=angle, speed=0, size=16, life=300, warn=20,
                                sprite=shade, unseen=dict(UNSEEN),
                                moves=[{"after": 42, "speed": 1.9}]))
    frames.sort(key=lambda f: f["at"])
    # Former fx note: pairs stand with warn 20, show their line for
    # 42 ticks, then cross at speed 1.9 out of unseen sight. Pairs
    # stand 38 px apart at the edge.
    return {
        "id": "m3_hadrian_witnesses", "name": "No Witnesses", "shape": "lob",
        "length": 660, "aim": "fixed", "max_concurrent": 8,
        "frames": frames,
    }


PATTERNS = [packets(), helm(), witnesses()]


def main():
    data = {"format": 1, "kind": "patterns", "patterns": PATTERNS}
    (HERE / "hadrian.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
