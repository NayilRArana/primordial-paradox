#!/usr/bin/env python3
"""Phase L 2026-12-13 (item 6): the army tier of the WANTED system. Four ORIGINAL enemies, police_army_squad (Soldier Squad), police_army_sniper (Sniper),
police_army_car (Armoured Car) and police_army_tank (Tank), appear at the top two heats (4 and 5) in front of the ordinary police. This tool upserts
everything they need, idempotently: enemy rows, encounters, dialogue, talk cards, offline talk, flags, eight attack patterns (two each, with a telegraph),
five bullet sheets, four overworld chase looks (police_ow_v1 frames 6 to 9) and four battle sheets (64x80, three frames). Original art and text only.
Run: python tools/make_army.py   then   python tools/sync_art.py   and copy data to game/datafiles."""
import copy
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
D = ROOT / "data"
ART = ROOT / "game" / "sprites_src"
IDS = ["police_army_squad", "police_army_sniper", "police_army_car", "police_army_tank"]

# ---------------------------------------------------------------------------------------------------------------- rows
UNITS = {
    "police_army_squad": dict(name="Soldier Squad", hp=56, atk=(4, 5), look=6, chase=0.8, tier=4, noun="The squad", seed=202612031,
                              patterns=["army_squad_volley", "army_squad_grenades"], names=["FIRE AT WILL", "GRENADE OUT"],
                              tele="BOOTS HIT THE GROUND TOGETHER", refusal="wants the cordon",
                              intro=[["* A soldier squad fans out.", "* \"Clear the quay, please.\"", "* Nobody is clearing."],
                                     ["* The squad checks a list.", "* \"You are the list, sir.\"", "* Rifles come up slowly."],
                                     ["* The squad lines the road.", "* \"No more warnings, sir.\"", "* The sergeant means it."],
                                     ["* The squad kneels as one.", "* \"Hold fire. Hold fire.\"", "* Then they do not."]],
                              talk=["* He eyes your shoes.", "* He asks for a name.", "* The radio wants one too."],
                              kill=["* The squad scatters off.", "* Boots go quiet.", "* The quay is very still."],
                              spare=["* The squad lowers rifles.", "* \"Stand down, lads.\"", "* They look relieved."],
                              wants=["a quiet barracks", "tea at the mess"], fears=["paperwork from London", "a bad review"],
                              react=dict(warm=["STAND EASY, LADS", "THAT WAS POLITE"], nudge=["EYES FRONT", "NOTED, SIR"], flat=["HOLD THE LINE", "AWAITING ORDERS"], angry=["DO NOT TEST US", "ON YOUR HEAD"]),
                              wait="THE SERGEANT CHECKS HIS WATCH", sugg=["hello friend please tea and rest", "thanks friend glad to stand down", "kind friend please tea and biscuits"]),
    "police_army_sniper": dict(name="Sniper", hp=44, atk=(5, 6), look=7, chase=0.5, tier=5, noun="The sniper", seed=202612032,
                               patterns=["army_sniper_dots", "army_sniper_cross"], names=["RED DOT", "CROSSHAIRS"],
                               tele="A RED DOT FINDS YOUR CHEST", refusal="wants a clear shot",
                               intro=[["* A red dot crosses you.", "* \"Please hold still, sir.\"", "* It is a long way off."],
                                      ["* The dot settles on you.", "* \"It is nothing personal.\"", "* Somebody checks wind."],
                                      ["* Two dots now, sir.", "* \"Please, do not run.\"", "* You may run anyway."],
                                      ["* The dot does not move.", "* \"Last chance, sir.\"", "* The scope glints."]],
                               talk=["* He breathes out slowly.", "* He mentions the wind.", "* He does not blink."],
                               kill=["* The rifle clatters flat.", "* The dot goes out.", "* Gulls return to the roof."],
                               spare=["* The scope lifts away.", "* \"Not today, sir.\"", "* He packs up slowly."],
                               wants=["a clear sight line", "no wind at all"], fears=["gulls on the lens", "a sneeze at range"],
                               react=dict(warm=["WIND IS CALMING", "THAT WAS KIND"], nudge=["HOLD STILL, SIR", "ONE MOMENT"], flat=["WATCHING, SIR", "STEADY HERE"], angry=["I HAVE A SHOT", "DO NOT MOVE"]),
                               wait="THE DOT DRIFTS ACROSS THE QUAY", sugg=["hello friend please wind and rest", "thanks friend glad to hold still", "kind friend please tea on the roof"]),
    "police_army_car": dict(name="Armoured Car", hp=68, atk=(4, 5), look=8, chase=0.75, tier=4, noun="The car", seed=202612033,
                            patterns=["army_car_ram", "army_car_gun"], names=["RAM RAID", "TURRET CHATTER"],
                            tele="AN ENGINE REVS BEHIND THE GATE", refusal="wants a wider road",
                            intro=[["* An armoured car rolls in.", "* A hatch pops open.", "* \"Mind the paintwork.\""],
                                   ["* The car mounts the kerb.", "* \"Sorry about the planter.\"", "* The turret swings."],
                                   ["* The car idles loudly.", "* \"We have the whole road.\"", "* Windows rattle."],
                                   ["* The car does not slow.", "* \"Last stop, sir.\"", "* The horn is very loud."]],
                            talk=["* The hatch squeaks open.", "* He asks about parking.", "* The engine hums."],
                            kill=["* The engine coughs, stops.", "* Smoke rises, politely.", "* A tyre sighs flat."],
                            spare=["* The car backs away.", "* \"Mind how you go, sir.\"", "* It reverses all night."],
                            wants=["a wide, empty road", "a full tank of diesel"], fears=["narrow lanes", "speed bumps"],
                            react=dict(warm=["ENGINE PURRS", "NICE DRIVING, SIR"], nudge=["MIND THE KERB", "HORN SAYS HELLO"], flat=["IDLING HERE", "GEARS TURN"], angry=["TYRES SQUEAL", "BONNET IS HOT"]),
                            wait="THE ENGINE IDLES LOUDLY", sugg=["hello friend please wide roads", "thanks friend glad to park", "kind friend please diesel and tea"]),
    "police_army_tank": dict(name="Tank", hp=84, atk=(5, 6), look=9, chase=0.55, tier=5, noun="The tank", seed=202612034,
                             patterns=["army_tank_shell", "army_tank_barrage"], names=["MAIN GUN", "TRACK BARRAGE"],
                             tele="THE TURRET GRINDS AROUND", refusal="wants more road",
                             intro=[["* A tank clanks onto quay.", "* A hatch lifts. \"Evening.\"", "* \"Sorry, the bollards.\""],
                                    ["* The tank turns its turret.", "* \"Proportionate, sir.\"", "* The quay shakes."],
                                    ["* The tank crushes a bench.", "* \"We were asked, sir.\"", "* The barrel finds you."],
                                    ["* The tank stops and sighs.", "* \"No more of this, sir.\"", "* The gun lowers a little."]],
                             talk=["* The hatch clangs open.", "* He wipes his glasses.", "* The tracks tick."],
                             kill=["* The turret droops down.", "* The tracks stop turning.", "* It is a very large dent."],
                             spare=["* The tank backs off.", "* \"We never met, sir.\"", "* Bollards are replaced."],
                             wants=["a big open field", "a decent cuppa"], fears=["narrow bridges", "parking tickets"],
                             react=dict(warm=["TRACKS SLOW DOWN", "THE GUN LOWERS"], nudge=["MIND THE BOLLARDS", "TURRET SAYS HELLO"], flat=["CLANK CLANK", "ENGINE IDLES"], angry=["THE BARREL TWITCHES", "STEEL IS JUDGING"]),
                             wait="THE TURRET TURNS SLOWLY", sugg=["hello friend please open fields", "thanks friend glad to back off", "kind friend please tea and rest"]),
}


def enemy_row(i):
    u = UNITS[i]
    return {"id": i, "name": u["name"], "max_hp": u["hp"], "attack": {"min": u["atk"][0], "max": u["atk"][1]}, "sprite": "spr_pp_sailor", "element": "earth",
            "route_kind": "regular", "patterns": list(u["patterns"]), "talk_dialogue": "talk_" + i, "trust_to_spare": 3, "spare_hp_percent": 25,
            "rewards": [{"kind": "health", "count": 3}], "drops": [{"id": "full_english", "chance_percent": 35}], "telegraph_line": u["tele"],
            "spare_hint": "{n} MORE TALKS TO STAND HIM DOWN", "spare_ready_hint": "HE LOWERS HIS GUARD. SPARE.", "spare_refusal": u["refusal"],
            "mercy_bands": [{"min": 0, "speed_mult": 1.0, "fx_power": 1}, {"min": 34, "speed_mult": 1.1, "fx_power": 2}, {"min": 67, "speed_mult": 1.2, "fx_power": 3}],
            "immune_to": ["terrified"], "attack_names": list(u["names"])}


def encounter_row(i, card):
    u = UNITS[i]
    flag = "army_down_" + i[len("police_army_"):]
    return {"id": i, "background": "quay_town", "name": u["name"], "enemies": [i], "seed": u["seed"], "music": "PP-04", "intro_dialogue": "battle_intro_" + i,
            "win_dialogue_kill": i + "_win_kill", "win_dialogue_spare": i + "_win_spare", "lose_dialogue": "battle_lose", "trust_per_talk": 1,
            "flags_on_kill": [flag], "flags_on_spare": [flag], "unlock_exempt": True, "police": True,
            "talk": {"card": i, "card_home": "data/talk_cards.json, id " + i, "options_dialogue": "talk_" + i, "option_count": 3, "mercy_per_option": 20,
                     "mercy_to_spare": 60, "talks_to_spare": 3, "fallback_line": card["pools"]["neutral"][0], "fallback_delta": 0, "fallback_mood": "guarded",
                     "fallback_pool": card["pools"]["neutral"],
                     "fallback_rule": "index = (fnv1a32(normalised line) + mercy before the change) modulo the pool length, no RNG anywhere"}}


def talk_card(i, template):
    u = UNITS[i]
    c = copy.deepcopy(template)
    c["id"] = i
    c["enemy"] = i
    c["voice"] = "Dry polite procedural calm grim understatement, army"
    c["wants"] = list(u["wants"])
    c["fears"] = list(u["fears"])
    c["pools"] = {"weak": ["I will log that, sir.", "That is quite fair, sir.", "I will note that gladly"],
                  "strong": ["That poked a sore spot", "I prefer that stays quiet", "I felt that one, thanks"],
                  "neutral": ["I hold this position", "I wait for the order", "I watch the quay calmly"],
                  "rude": ["I heard that rude remark", "I will remain calm still", "I note your tone, sir"],
                  "cheat": ["I saw that clever trick", "I admire that dodge", "I will counter it calmly"]}
    return c


# ------------------------------------------------------------------------------------------------------------ patterns
def g(at, count, spread, ox, oy, speed, angle, accel=0.0, curve=0, life=100, size=8, delay=0, jit=0, amp=0, per=60, sprite=None):
    f = {"at": at, "count": count, "spread": spread, "origin": {"x": ox, "y": oy}, "speed": speed, "angle": angle, "accel": accel, "curve": curve, "life": life,
         "size": size, "delay": min(delay, 12), "jitter_angle": jit, "wobble": {"amp": amp, "period": per}}
    if sprite:
        f["sprite"] = sprite
    return f


def fx(at, kind, dur, **kw):
    d = {"at": at, "kind": kind, "dur": dur}
    d.update(kw)
    return d


TOP = 62
GRENADE_LIFE = 84   # 60 steps to stop (1.8 speed, accel -0.03), then a 24 step fuse; the blast spawns the step after


def column_for(frame, at, dur):
    """A column warning derived from a hazard frame: it covers the frame's own x span with 3 px either side, never a number typed
    apart from the bullets (Phase O item 2). Only meaningful for a straight vertical burst."""
    return fx(at, "column", dur, x=frame["origin"]["x"] - 3, y=70, w=frame["size"] + 6, h=100)


def rest_point(frame):
    """Where a lobbed hazard stops: the engine's own movement (speed + accel first, then lengthdir, GameMaker direction = 360 - data angle),
    for frame['life'] steps. Top left of the hazard box."""
    import math
    x, y = float(frame["origin"]["x"]), float(frame["origin"]["y"])
    sp = frame["speed"]
    d = math.radians((360 - frame["angle"] % 360) % 360)
    for _ in range(frame["life"]):
        sp = max(0.0, sp + frame["accel"])
        x += sp * math.cos(d)
        y -= sp * math.sin(d)
    return x, y




def patterns():
    P = {}
    # Soldier Squad: bursts down four columns, each announced by a column warning DERIVED from the burst's own frame (Phase O: the
    # old warning sat at ox - 4 on aimed bullets, so it showed one place while the rounds went another), then lobbed grenades
    # that stop, show a closing ring where they rest, and explode into a blast that can hurt.
    fr, ef = [], [fx(0, "name", 50, text="FIRE AT WILL")]
    for i, ox in enumerate((52, 204, 124, 92)):
        at = 40 + 85 * i
        frame = g(at, 3, 0, ox, TOP, 2.1, 90, life=70, delay=7, sprite="spr_pp_bul_round")
        ef.append(column_for(frame, at - 18, 16))
        ef.append(fx(at, "shake", 6, power=1))
        fr.append(frame)
    P["army_squad_volley"] = ("fan", 40 + 85 * 4 + 70, "fixed", fr, ef)
    fr, ef = [], [fx(0, "name", 50, text="GRENADE OUT")]
    spots = ((64, TOP, 90), (192, TOP, 90), (60, 120, 0), (204, 120, 180), (128, TOP, 90), (128, 168, 270))
    for i in range(6):
        ox, oy, an = spots[i]
        at = 36 + 55 * i
        ef.append(fx(at - 14, "flash", 4))
        grenade = g(at, 1, 0, ox, oy, 1.8, an, accel=-0.03, life=GRENADE_LIFE, sprite="spr_pp_bul_grenade")
        rx, ry = rest_point(grenade)
        boom = at + GRENADE_LIFE
        ef.append(fx(boom - 22, "ring", 22, x=int(round(rx + 4)), y=int(round(ry + 4)), w=34, h=14))
        fr.append(grenade)
        # the blast: a 16 px core, then the 32 px fireball, both centred on the grenade's resting point (same data as the ring)
        fr.append(g(boom, 1, 0, int(round(rx - 4)), int(round(ry - 4)), 0.0, 0, life=4, size=16, sprite="spr_pp_bul_blast16"))
        fr.append(g(boom + 4, 1, 0, int(round(rx - 12)), int(round(ry - 12)), 0.0, 0, life=10, size=32, sprite="spr_pp_bul_blast32"))
        ef.append(fx(boom, "flash", 4))
        ef.append(fx(boom, "shake", 8, power=2))
    P["army_squad_grenades"] = ("lob", 36 + 55 * 6 + GRENADE_LIFE + 20, "fixed", fr, ef)
    # Sniper: a red dot warning (flash and ring), then one fast aimed round; then crossing lanes with lane warnings
    fr, ef = [], [fx(0, "name", 50, text="RED DOT")]
    for i in range(4):
        at = 60 + 90 * i
        ef.append(fx(at - 26, "flash", 5))
        ef.append(fx(at - 20, "ring", 18, x=(64, 192)[i % 2], y=TOP + 8, w=16, h=16))
        fr.append(g(at, 1, 0, (56, 200)[i % 2], TOP, 3.0, 90, life=70, sprite="spr_pp_bul_round"))
    P["army_sniper_dots"] = ("fan", 60 + 90 * 4 + 60, "at_marker", fr, ef)
    fr, ef = [], [fx(0, "name", 50, text="CROSSHAIRS")]
    for i in range(4):
        at = 44 + 80 * i
        y = (88, 144)[i % 2]
        ef.append(fx(at - 18, "lane", 16, x=48, y=y - 2, w=160, h=12))
        fr.append(g(at, 2, 0, (24, 216)[i % 2], y, 2.6, (0, 180)[i % 2], life=110, delay=12, sprite="spr_pp_bul_crosshair"))
    P["army_sniper_cross"] = ("sweep", 44 + 80 * 4 + 80, "fixed", fr, ef)
    # Armoured Car: ramming 16 px shells down telegraphed lanes; then machine gun bursts
    fr, ef = [], [fx(0, "name", 50, text="RAM RAID")]
    for i in range(4):
        at = 50 + 80 * i
        y = (86, 132, 100, 148)[i]
        ef.append(fx(at - 20, "lane", 18, x=48, y=y - 2, w=160, h=20))
        ef.append(fx(at, "shake", 8, power=2))
        fr.append(g(at, 1, 0, 216, y, 2.2, 180, life=130, size=16, sprite="spr_pp_bul_shell"))
    P["army_car_ram"] = ("wall", 50 + 80 * 4 + 90, "fixed", fr, ef)
    fr, ef = [], [fx(0, "name", 50, text="TURRET CHATTER")]
    for i in range(4):
        at = 36 + 75 * i
        ef.append(fx(at - 12, "flash", 4))
        fr.append(g(at, 3, 16, (56, 200)[i % 2], TOP, 2.2, 90, life=70, delay=8, sprite="spr_pp_bul_round"))
    P["army_car_gun"] = ("fan", 36 + 75 * 4 + 70, "at_marker", fr, ef)
    # Tank: main gun shells down lanes with a long warning and shake, then a track barrage of falling flares in columns
    fr, ef = [], [fx(0, "name", 50, text="MAIN GUN")]
    for i in range(4):
        at = 56 + 90 * i
        y = (92, 140, 116, 150)[i]
        ef.append(fx(at - 28, "lane", 26, x=48, y=y - 2, w=160, h=20))
        ef.append(fx(at - 4, "flash", 4))
        ef.append(fx(at, "shake", 12, power=3))
        fr.append(g(at, 1, 0, 216, y, 2.4, 180, life=130, size=16, sprite="spr_pp_bul_shell"))
    P["army_tank_shell"] = ("wall", 56 + 90 * 4 + 90, "fixed", fr, ef)
    fr, ef = [], [fx(0, "name", 50, text="TRACK BARRAGE")]
    xs = (64, 160, 100, 192, 76, 148)
    for i in range(6):
        at = 36 + 56 * i
        ef.append(fx(at - 14, "column", 14, x=xs[i] - 2, y=70, w=12, h=100))
        fr.append(g(at, 2, 0, xs[i], TOP, 1.9, 90, life=80, delay=10, sprite="spr_pp_bul_flare"))
    P["army_tank_barrage"] = ("rain", 36 + 56 * 6 + 90, "fixed", fr, ef)
    return {k: {"id": k, "name": v[4][0]["text"].title(), "shape": v[0], "length": min(899, v[1]), "aim": v[2], "max_concurrent": 4, "frames": v[3], "fx": v[4]}
            for k, v in P.items()}


# ---------------------------------------------------------------------------------------------------------------- art
K = (80, 48, 0)
C = {"K": K, "G": (124, 124, 124), "L": (188, 188, 188), "W": (252, 252, 252), "S": (240, 208, 176), "V": (0, 88, 0), "E": (0, 168, 0), "T": (172, 124, 0),
     "R": (248, 56, 0), "Y": (248, 184, 0), "B": (0, 0, 0)}


def outline(im, col):
    px = im.load()
    w, h = im.size
    ring = [(x, y) for x in range(w) for y in range(h) if px[x, y][3] == 0
            and any(0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for xy in ring:
        px[xy] = col + (255,)
    return im


def tile_quantise(im):
    """NES rule: a sprite tile (8x8) carries at most 3 opaque colours. Per tile, keep the 3 most used colours and map the rest to the nearest kept one."""
    from collections import Counter
    px = im.load()
    for ty in range(0, im.height, 8):
        for tx in range(0, im.width, 8):
            cells = [(x, y) for x in range(tx, tx + 8) for y in range(ty, ty + 8) if px[x, y][3]]
            cnt = Counter(px[c][:3] for c in cells)
            if len(cnt) <= 3:
                continue
            keep = [c for c in ((80, 48, 0), (0, 0, 0)) if c in cnt]
            keep += [c for c, _ in cnt.most_common() if c not in keep][:3 - len(keep)]
            for c in cells:
                col = px[c][:3]
                if col not in keep:
                    px[c] = min(keep, key=lambda k: sum((a - b) ** 2 for a, b in zip(k, col))) + (255,)
    return im


def pal(k):
    return C[k] + (255,)


def ow(kind):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == 0:      # soldier: helmet, face, camo body, rifle
        d.rectangle((5, 1, 10, 4), fill=pal("V"))
        d.rectangle((4, 3, 11, 4), fill=pal("E"))
        d.rectangle((5, 5, 10, 8), fill=pal("S"))
        d.point((6, 6), fill=pal("K"))
        d.point((9, 6), fill=pal("K"))
        d.rectangle((4, 9, 11, 13), fill=pal("V"))
        for p in ((5, 10), (8, 11), (10, 10), (6, 12)):
            d.point(p, fill=pal("E"))
        d.rectangle((5, 14, 6, 14), fill=pal("K"))
        d.rectangle((9, 14, 10, 14), fill=pal("K"))
        d.line((12, 8, 13, 14), fill=pal("G"))
    elif kind == 1:    # sniper: ghillie hood, long rifle, scope glint
        d.ellipse((4, 1, 11, 8), fill=pal("T"))
        d.rectangle((6, 4, 9, 6), fill=pal("S"))
        d.point((7, 5), fill=pal("K"))
        d.rectangle((3, 8, 12, 13), fill=pal("V"))
        for p in ((4, 9), (7, 10), (10, 9), (5, 12), (9, 12)):
            d.point(p, fill=pal("T"))
        d.line((0, 7, 15, 11), fill=pal("G"))
        d.point((8, 8), fill=pal("W"))
    elif kind == 2:    # armoured car: hull, wheels, slit window, small turret
        d.rectangle((1, 6, 14, 11), fill=pal("V"))
        d.rectangle((3, 4, 11, 6), fill=pal("E"))
        d.rectangle((4, 7, 10, 8), fill=pal("L"))
        d.line((10, 3, 14, 3), fill=pal("G"))
        d.ellipse((2, 10, 6, 14), fill=pal("G"))
        d.ellipse((9, 10, 13, 14), fill=pal("G"))
        d.point((4, 12), fill=pal("K"))
        d.point((11, 12), fill=pal("K"))
    else:              # tank: tracks, hull, turret, long barrel
        d.rectangle((1, 10, 14, 14), fill=pal("G"))
        for x in range(2, 14, 3):
            d.point((x, 12), fill=pal("K"))
        d.rectangle((2, 7, 13, 10), fill=pal("V"))
        d.rectangle((5, 4, 10, 7), fill=pal("E"))
        d.line((10, 5, 15, 5), fill=pal("G"))
        d.point((7, 5), fill=pal("Y"))
    return outline(im, (0, 0, 0))


def big_frame(kind, bob=0, hit=False):
    f = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(f)
    y = bob

    def person(x, top):
        # helmet, face, vest, legs, rifle
        d.ellipse((x, top + y, x + 14, top + 12 + y), fill=pal("V"))
        d.rectangle((x, top + 6 + y, x + 14, top + 8 + y), fill=pal("E"))
        d.rectangle((x + 2, top + 8 + y, x + 12, top + 16 + y), fill=pal("S"))
        d.point((x + 5, top + 11 + y), fill=pal("K"))
        d.point((x + 9, top + 11 + y), fill=pal("K"))
        d.line((x + 5, top + 14 + y, x + 9, top + 14 + y), fill=pal("R"))
        d.rectangle((x - 1, top + 17 + y, x + 15, top + 34 + y), fill=pal("V"))
        for p in ((x + 2, top + 20), (x + 8, top + 24), (x + 12, top + 19), (x + 4, top + 29), (x + 11, top + 30)):
            d.rectangle((p[0], p[1] + y, p[0] + 2, p[1] + 2 + y), fill=pal("E"))
        d.rectangle((x + 1, top + 35, x + 6, top + 47), fill=pal("T"))
        d.rectangle((x + 8, top + 35, x + 13, top + 47), fill=pal("T"))
        d.rectangle((x - 1, top + 47, x + 6, top + 50), fill=pal("K"))
        d.rectangle((x + 8, top + 47, x + 15, top + 50), fill=pal("K"))
        d.line((x + 15, top + 22 + y, x + 20, top + 44 + y), fill=pal("G"), width=2)

    if kind == 0:      # squad: two soldiers, the nearer one a little lower
        person(6, 14)
        person(38, 22)
    elif kind == 1:    # sniper: a crouched ghillie figure behind a very long rifle
        d.ellipse((12, 40 + y, 40, 68 + y), fill=pal("T"))
        d.ellipse((26, 26 + y, 44, 44 + y), fill=pal("T"))
        d.rectangle((30, 33 + y, 40, 40 + y), fill=pal("S"))
        d.point((33, 36 + y), fill=pal("K"))
        d.point((38, 36 + y), fill=pal("K"))
        for p in ((16, 52), (24, 58), (32, 50), (20, 62), (36, 60), (28, 46)):
            d.rectangle((p[0], p[1] + y, p[0] + 3, p[1] + 3 + y), fill=pal("V"))
        d.rectangle((8, 68, 50, 78), fill=pal("V"))
        d.line((2, 56 + y, 62, 62 + y), fill=pal("G"), width=2)
        d.rectangle((40, 53 + y, 48, 57 + y), fill=pal("L"))
        d.point((44, 55 + y), fill=pal("W"))
    elif kind == 2:    # armoured car, side view, rolling on the floor line
        d.rectangle((2, 44 + y, 60, 66 + y), fill=pal("V"))
        d.rectangle((10, 32 + y, 46, 44 + y), fill=pal("E"))
        d.rectangle((14, 35 + y, 30, 41 + y), fill=pal("L"))
        d.rectangle((33, 35 + y, 43, 41 + y), fill=pal("L"))
        d.rectangle((30, 28 + y, 40, 32 + y), fill=pal("V"))
        d.line((40, 30 + y, 62, 28 + y), fill=pal("G"), width=3)
        d.rectangle((2, 56 + y, 60, 58 + y), fill=pal("G"))
        for cx in (14, 32, 50):
            d.ellipse((cx - 8, 62, cx + 8, 78), fill=pal("G"))
            d.ellipse((cx - 4, 66, cx + 4, 74), fill=pal("K"))
        d.rectangle((50, 46 + y, 58, 50 + y), fill=pal("Y"))
    else:              # tank: tracks, hull, turret, a long barrel
        d.rectangle((2, 58, 62, 77), fill=pal("G"))
        for x in range(6, 60, 8):
            d.ellipse((x - 3, 62, x + 3, 74), fill=pal("K"))
        d.rectangle((6, 44 + y, 58, 58 + y), fill=pal("V"))
        d.rectangle((18, 28 + y, 48, 44 + y), fill=pal("E"))
        d.rectangle((24, 22 + y, 36, 28 + y), fill=pal("V"))
        d.rectangle((44, 34 + y, 63, 38 + y), fill=pal("G"))
        d.point((30, 34 + y), fill=pal("Y"))
        d.point((22, 50 + y), fill=pal("Y"))
        d.rectangle((10, 48 + y, 16, 52 + y), fill=pal("E"))
        d.rectangle((48, 48 + y, 54, 52 + y), fill=pal("E"))
    f = outline(f, K)
    if hit:
        px = f.load()
        for x in range(64):
            for yy in range(80):
                r, gg, b, a = px[x, yy]
                if a and (r, gg, b) != K:
                    px[x, yy] = (252, 252, 252, 255)
    return f


def blast_sheet(n):
    """Phase O: an n px fireball, two frames (the edge flickers). Red rim, orange body, yellow core: 3 opaque colours, so every 8x8 tile
    keeps to the 3 colour rule (ART-BIBLE rule 0). Deterministic: the rim radius wobbles by a fixed pattern, not a random draw."""
    import math
    out = Image.new("RGBA", (n * 2, n), (0, 0, 0, 0))
    px = out.load()
    for k in range(2):
        c = n / 2 - 0.5
        for y in range(n):
            for x in range(n):
                dx, dy = x - c, y - c
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                rim = n / 2 - 0.5 - (1.2 if (int(math.degrees(ang) // 30) + k) % 2 else 0.0)
                if r > rim:
                    continue
                col = (248, 56, 0) if r > rim - max(2.0, n / 8) else ((252, 160, 68) if r > n / 5 else (248, 184, 0))
                px[x + k * n, y] = col + (255,)
    return out


def bullet_sheets():
    from make_enemy_bullets import two
    import make_enemy_bullets as meb
    C2 = meb.C
    s = {}
    s["round"] = two(["........", "...W....", "..WYW...", "..WYW...", "..WYW...", "..WYW...", "...Y....", "........"],
                     ["........", "...W....", "..WYW...", "..WYW...", "..WYW...", "...Y....", "...Y....", "........"])
    s["grenade"] = two(["...GG...", "...WG...", "..GGGG..", ".GGEGGG.", ".GEEEGG.", ".GGEGGG.", "..GGGG..", "........"],
                       ["...GG...", "..WG....", "..GGGG..", ".GGEGGG.", ".GEEEGG.", ".GGEGGG.", "..GGGG..", "........"])
    s["flare"] = two(["...R....", "..RYR...", ".RYWYR..", "..RYR...", "...R....", "..R.R...", ".R...R..", "........"],
                     ["...R....", "..RYR...", ".RYWYR..", "..RYR...", "...R....", "...R....", "..R.R...", "........"])
    s["crosshair"] = two(["...R....", "...R....", "..RWR...", "RRWWWRR.", "..RWR...", "...R....", "...R....", "........"],
                         ["...W....", "...W....", "..WRW...", "WWRRRWW.", "..WRW...", "...W....", "...W....", "........"])
    s["blast16"] = blast_sheet(16)
    s["blast32"] = blast_sheet(32)
    big = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for k in range(2):
        x0 = k * 16
        d.rectangle((x0 + 2, 5, x0 + 12, 10), fill=C2["Y"] + (255,))
        d.polygon([(x0 + 12, 5), (x0 + 15, 7), (x0 + 15, 8), (x0 + 12, 10)], fill=C2["W"] + (255,))
        d.rectangle((x0 + 1, 5, x0 + 3, 10), fill=C2["G"] + (255,))
        d.line((x0 + 4 + k * 2, 6, x0 + 4 + k * 2, 9), fill=C2["W"] + (255,))
    s["shell"] = big
    return s


def write_bullets():
    for name, im in bullet_sheets().items():
        fw = im.height
        fn = "spr_pp_bul_" + name
        im.save(ART / "bullets" / (fn + ".png"))
        (ART / "bullets" / (fn + ".json")).write_text(json.dumps({"name": fn, "file": fn + ".png", "fps": 5.0, "frame_w": fw, "frame_h": fw, "frames": im.width // fw,
                                                                  "format": 1, "kind": "dodge_sprite", "title": fn, "transparent": True, "colour_count": 3}, indent=2) + "\n", encoding="utf-8")


def write_ow_and_big():
    sheet = Image.open(ART / "chars" / "police_ow_v1.png").convert("RGBA").crop((0, 0, 6 * 16, 16))
    out = Image.new("RGBA", (10 * 16, 16), (0, 0, 0, 0))
    out.paste(sheet, (0, 0), sheet)
    for k in range(4):
        f = ow(k)
        out.paste(f, ((6 + k) * 16, 0), f)
    tile_quantise(out)
    out.save(ART / "chars" / "police_ow_v1.png")
    meta = json.loads((ART / "chars" / "police_ow_v1.json").read_text(encoding="utf-8"))
    meta["frames"] = 10
    (ART / "chars" / "police_ow_v1.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    for k, i in enumerate(IDS):
        strip = Image.new("RGBA", (192, 80), (0, 0, 0, 0))
        for n, f in enumerate((big_frame(k, 0), big_frame(k, 1), big_frame(k, 0, True))):
            strip.paste(f, (n * 64, 0), f)
        tile_quantise(strip)
        strip.save(ART / "enemies" / (i + "_big.png"))
        (ART / "enemies" / (i + "_big.json")).write_text(json.dumps({"name": i + "_big", "frame_w": 64, "frame_h": 80, "frames": 3, "fps": 2.0,
                                                                     "frame_names": ["idle0", "idle1", "hit"], "hit_frame": 2, "anchor": "bottom_centre",
                                                                     "note": "Phase L 2026-12-13, army tier. Built by tools/make_army.py."}, indent=2) + "\n", encoding="utf-8")


# ------------------------------------------------------------------------------------------------------------- data io
def load(rel):
    raw = (D / rel).read_bytes().decode("utf-8")
    return json.loads(raw), ("\r\n" if "\r\n" in raw else "\n"), raw.endswith("\n")


def save(rel, data, nl, tail):
    out = json.dumps(data, indent=2, ensure_ascii=False) + ("\n" if tail else "")
    (D / rel).write_bytes((out.replace("\n", "\r\n") if nl == "\r\n" else out).encode("utf-8"))


def dialogue_rows():
    rows = []
    for i in IDS:
        u = UNITS[i]
        rows += [{"id": "battle_intro_" + i, "speaker": "narrator", "lines": u["intro"][0]}, {"id": "talk_" + i, "speaker": "narrator", "lines": u["talk"]},
                 {"id": i + "_win_kill", "speaker": "narrator", "lines": u["kill"]}, {"id": i + "_win_spare", "speaker": "narrator", "lines": u["spare"]}]
        k_lines = [[("* %s watches your hands." % u["noun"])[:28], "* The radio hisses orders.", "* Your file grows."],
                   [("* %s does not blink." % u["noun"])[:28], "* The cordon is closing.", "* Nobody is surprised."],
                   [("* %s has gone quiet." % u["noun"])[:28], "* The road is sealed off.", "* You hear a helicopter."]]
        for k in range(3):
            rows.append({"id": "battle_intro_%s__k%d" % (i, k + 1), "speaker": "narrator", "lines": u["intro"][k + 1]})
            rows.append({"id": "talk_%s__k%d" % (i, k + 1), "speaker": "narrator", "lines": k_lines[k]})
    return rows


def apply():
    en, nl, t = load("enemies/all.json")
    en["enemies"] = [r for r in en["enemies"] if r["id"] not in IDS] + [enemy_row(i) for i in IDS]
    save("enemies/all.json", en, nl, t)
    tc, nl, t = load("talk_cards.json")
    key = [k for k, v in tc.items() if isinstance(v, list)][0]
    template = [r for r in tc[key] if r.get("id") == "police_riot"][0]
    cards = {i: talk_card(i, template) for i in IDS}
    tc[key] = [r for r in tc[key] if r.get("id") not in IDS] + [cards[i] for i in IDS]
    save("talk_cards.json", tc, nl, t)
    ec, nl, t = load("encounters/all.json")
    ec["encounters"] = [r for r in ec["encounters"] if r["id"] not in IDS] + [encounter_row(i, cards[i]) for i in IDS]
    save("encounters/all.json", ec, nl, t)
    dl, nl, t = load("dialogue/all.json")
    rows = dialogue_rows()
    for r in rows:
        for line in r["lines"]:
            assert len(line) <= 28 and "-" not in line and "—" not in line and "–" not in line, (r["id"], line)
    mine = {r["id"] for r in rows}
    dl["dialogue"] = [r for r in dl["dialogue"] if r["id"] not in mine] + rows
    save("dialogue/all.json", dl, nl, t)
    off, nl, t = load("talk_offline.json")
    for i in IDS:
        off["reactions"][i] = UNITS[i]["react"]
        off["waiting"][i] = UNITS[i]["wait"]
        off["suggestions"][i] = list(off["suggestions"]["police_riot"])      # the talk card is the riot template, so its topics and suggested lines are what reach the spare threshold
    save("talk_offline.json", off, nl, t)
    fl, nl, t = load("flags.json")
    for i in IDS:
        f = "army_down_" + i[len("police_army_"):]
        if f not in fl["flags"]:
            fl["flags"].append(f)
    save("flags.json", fl, nl, t)
    pt, nl, t = load("patterns/all.json")
    pats = patterns()
    pt["patterns"] = [p for p in pt["patterns"] if p["id"] not in pats] + list(pats.values())
    save("patterns/all.json", pt, nl, t)
    pj, nl, t = load("project.json")
    pj["heat"]["army"] = {
        "note": "Phase L 2026-12-13: at heat 4 and 5 the first roster slots are army units (slot lists per heat); the rest of the roster follows the normal chain.",
        "slots": {"4": ["police_army_squad", "police_army_car"], "5": ["police_army_tank", "police_army_squad", "police_army_sniper"]},
        "types": [{"id": i, "tier": UNITS[i]["tier"], "look": UNITS[i]["look"], "chase": UNITS[i]["chase"]} for i in IDS]}
    save("project.json", pj, nl, t)


def main():
    write_bullets()
    write_ow_and_big()
    apply()
    print("army tier written:", ", ".join(IDS))


if __name__ == "__main__":
    main()
