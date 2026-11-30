"""Police attack patterns for the WANTED / HEAT system (2026-12-01), in the gen_percy_patterns style.
siren_sweep (PCSO), truncheon_sweep (Constable), dog_charge (Dog Unit), laser_lanes and aimed_volley (Armed Response),
shield_wall and spotlight (Riot Squad), inspector_finale (Detective Inspector last phase).
Rules kept: at most 4 hazards alive, speed 0.25 to 4.0, telegraphs (lane or column effect, 30 steps) before every fast
group, a clear path in every stage, min_band groups add pressure at higher mercy bands AND at higher heat (the battle
director raises the band by heat, see pp_police_intensity). Usage: python tools/gen_police_patterns.py ; python -I tools/sync_data.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_attack_patterns import fr, pt, pat, X1, X2, Y1, Y2, PATH  # noqa: E402
from gen_percy_patterns import hz, fx, lane, column, pat_fx  # noqa: E402

WHISTLE, PRONG, RAT, STAMP, BOLT = "spr_pp_bul_whistle", "spr_pp_bul_prong", "spr_pp_bul_rat", "spr_pp_bul_stamp", "spr_pp_bul_bolt_spin"


def build():
    out = []
    # PCSO: a siren sweep. Whistle blasts drip down in alternating columns, left pair then right pair; slow, the top clear.
    f, x = [], [fx(0, "name", 60, text="WHISTLE BLOWS", alt=["SIREN SWEEP", "BEE BAW"])]
    for i, (at, xs) in enumerate(((30, (72, 136)), (140, (104, 168)), (250, (72, 168)), (360, (104, 136)))):
        for cx in xs:
            f.append(hz(WHISTLE, at, pt(cx, Y1 - 8), 1.3, 90, count=2, delay=12, life=110))
    f.append(hz(WHISTLE, 500, pt(88, Y1 - 8), 1.4, 90, life=110, band=1))
    f.append(hz(WHISTLE, 500, pt(152, Y1 - 8), 1.4, 90, life=110, band=2))
    out.append(pat_fx("police_siren_sweep", "Siren Sweep", "sweep", 560, 4, f, x))

    # Constable: truncheon sweeps from alternating sides along three lit lanes; there are always three lanes free.
    f, x = [], [fx(0, "name", 60, text="TRUNCHEON", alt=["I MUST ASK YOU", "WORD, SIR"])]
    for at, y, side in ((40, 90, "R"), (140, 130, "L"), (240, 110, "R"), (340, 150, "L"), (440, 90, "R")):
        x.append(lane(at - 30, y, 16))
        if side == "R":
            f.append(hz(PRONG, at, pt(X2 + 8, y), 2.0, 180, count=2, delay=12, life=110, band=None))
        else:
            f.append(hz(PRONG, at, pt(X1 - 24, y), 2.0, 0, count=2, delay=12, life=110))
        x.append(fx(at, "shake", 6))
    f.append(hz(PRONG, 340, pt(X2 + 8, 110), 2.0, 180, life=110, band=2))
    out.append(pat_fx("police_truncheon_sweep", "Truncheon Sweep", "sweep", 560, 4, f, sorted(x, key=lambda e: e["at"])))

    # Dog Unit: fast charges down a lit lane, a barking wobble, the handler's lead whips (a slow crossing). Fast patterns.
    f, x = [], [fx(0, "name", 60, text="BARK BARK", alt=["OFF THE LEAD", "HEEL, BOY"])]
    for at, y, side in ((50, 110, "R"), (130, 150, "L"), (210, 90, "R"), (290, 130, "L"), (370, 150, "R"), (450, 90, "L")):
        x.append(lane(at - 30, y, 16))
        if side == "R":
            f.append(hz(RAT, at, pt(X2 + 8, y), 3.4, 180, count=2, delay=10, life=80, amp=1.5, period=10))
        else:
            f.append(hz(RAT, at, pt(X1 - 24, y), 3.4, 0, count=2, delay=10, life=80, amp=1.5, period=10))
    f.append(hz(RAT, 210, pt(X1 - 24, 150), 3.4, 0, life=80, band=1))
    f.append(hz(RAT, 450, pt(X2 + 8, 150), 3.4, 180, life=80, band=2))
    out.append(pat_fx("police_dog_charge", "Dog Charge", "pincer", 520, 4, f, sorted(x, key=lambda e: e["at"])))

    # Armed Response (1): laser lanes. A thin red line lights a lane for 30 steps, then a fast round runs down it.
    f, x = [], [fx(0, "name", 60, text="LASER SIGHT", alt=["STAY PUT", "DROP IT"])]
    for at, ys in ((60, (96,)), (130, (136,)), (200, (116, 156)), (290, (90, 130)), (370, (110,)), (440, (96, 156))):
        for y in ys:
            x.append(lane(at - 30, y, 8))
            f.append(hz(BOLT, at, pt(X2 + 8, y - 4), 3.8, 180, size=8, life=70))
        x.append(fx(at, "shake", 5))
    f.append(hz(BOLT, 370, pt(X1 - 24, 150), 3.8, 0, size=8, life=70, band=1))
    f.append(hz(BOLT, 440, pt(X1 - 24, 116), 3.8, 0, size=8, life=70, band=2))
    out.append(pat_fx("police_laser_lanes", "Laser Lanes", "sweep", 520, 4, f, sorted(x, key=lambda e: e["at"])))

    # Armed Response (2): aimed volley. Rounds leave the top corners and track the heart (aim at_marker, fixed at spawn).
    f = []
    for i, at in enumerate((40, 110, 180, 250, 320, 390)):
        f.append(fr(at, pt(X1 + 8 if i % 2 == 0 else X2 - 16, Y1 - 8), 2.6, 90, count=2, delay=12, life=90, size=8))
    f.append(fr(180, pt(128, Y1 - 8), 2.4, 90, life=90, size=8))
    f[-1]["min_band"] = 1
    f.append(fr(320, pt(128, Y1 - 8), 2.4, 90, life=90, size=8))
    f[-1]["min_band"] = 2
    out.append(pat("police_aimed_volley", "Aimed Volley", "fan", 480, 4, f, aim="at_marker"))

    # Riot Squad (1): a shield wall. Three 16 px walls of shields roll in slowly, the gap moves top, bottom, middle.
    f, x = [], [fx(0, "name", 60, text="SHIELD WALL", alt=["MOVE BACK", "HOLD THE LINE"])]
    for at, ys in ((40, (70, 86, 102, 118)), (240, (106, 122, 138, 154)), (440, (70, 86, 138, 154))):
        x.append(lane(at - 30, 112 if at == 440 else (86 if at == 40 else 130), 32))
        for y in ys:
            f.append(hz(STAMP, at, pt(X2 + 6, y), 1.4, 180, size=16, life=140))
    f.append(hz(STAMP, 590, pt(X2 + 6, 112), 1.4, 180, size=16, life=140, band=2))
    out.append(pat_fx("police_shield_wall", "Shield Wall", "wall", 620, 4, f, sorted(x, key=lambda e: e["at"])))

    # Riot Squad (2): helicopter spotlight. Big slow pools of light sweep the arena on a lit column; the middle stays open.
    f, x = [], [fx(0, "name", 60, text="SPOTLIGHT", alt=["EYE IN THE SKY", "IN THE LIGHT"])]
    for at, cx, ang, curve in ((50, 72, 90, 1.5), (150, 168, 90, -1.5), (250, 100, 90, 1.5), (350, 148, 90, -1.5)):
        x.append(column(at - 30, cx, 32))
        f.append(hz(WHISTLE, at, pt(cx, Y1 - 32), 1.2, ang, size=32, curve=curve, life=140))
    f.append(hz(WHISTLE, 250, pt(168, Y1 - 32), 1.2, 90, size=32, life=140, band=2))
    out.append(pat_fx("police_spotlight", "Spotlight", "rain", 520, 4, f, sorted(x, key=lambda e: e["at"])))

    # Inspector finale: a laser lane, a clipped shield and a column of spotlight, in one short sequence of stages.
    f, x = [], [fx(0, "name", 60, text="CASE CLOSED", alt=["YOU ARE NICKED", "LAST QUESTION"])]
    for at, y in ((50, 110), (140, 150), (230, 96)):
        x.append(lane(at - 30, y, 8))
        f.append(hz(BOLT, at, pt(X2 + 8, y - 4), 3.8, 180, size=8, life=70))
    x.append(column(260, 100, 32))
    f.append(hz(WHISTLE, 290, pt(100, Y1 - 32), 1.3, 90, size=32, life=140))
    for y in (70, 86, 138, 154):
        f.append(hz(STAMP, 440, pt(X2 + 6, y), 1.4, 180, size=16, life=140))
    f.append(hz(BOLT, 230, pt(X1 - 24, 150), 3.8, 0, size=8, life=70, band=1))
    out.append(pat_fx("police_inspector_finale", "Case Closed", "wall", 520, 4, f, sorted(x, key=lambda e: e["at"])))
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
