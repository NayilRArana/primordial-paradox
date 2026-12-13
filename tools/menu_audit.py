#!/usr/bin/env python3
"""Phase I 2026-12-13: PNG mocks of every menu, drawn with the game's real font sheet, window sheet and cursor at the coordinates
the GML draw code uses (pp_pause_menu, pp_shop, pp_title, pp_battle_director, pp_dialogue), plus a width audit of the same strings
(right edge must stay inside the window's inner text area, x 16 to 240). Usage: python tools/menu_audit.py [outdir]"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "game" / "datafiles" / "art"
GLYPHS = " !\"'()*,-./0123456789:?ABCDEFGHIJKLMNOPQRSTUVWXYZ[]abcdefghijklmnopqrstuvwxyz"
FONT = Image.open(ART / "spr_pp_font8.png").convert("RGBA")
WIN = Image.open(ART / "spr_pp_window.png").convert("RGBA")
CUR = Image.open(ART / "spr_pp_menu_cursor.png").convert("RGBA")
INNER_LEFT, INNER_RIGHT = 16, 240


class Screen:
    def __init__(self, name):
        self.name = name
        self.im = Image.new("RGBA", (256, 240), (0, 0, 0, 255))
        self.items = []

    def window(self, x, y, wt, ht):
        for ty in range(ht):
            for tx in range(wt):
                col = 0 if tx == 0 else (2 if tx == wt - 1 else 1)
                row = 0 if ty == 0 else (2 if ty == ht - 1 else 1)
                t = WIN.crop(((row * 3 + col) * 8, 0, (row * 3 + col) * 8 + 8, 8))
                self.im.paste(t, (x + tx * 8, y + ty * 8), t)

    def text(self, s, x, y, note=""):
        self.items.append((s, x, y, note))
        for i, ch in enumerate(s):
            k = GLYPHS.find(ch)
            if k < 0:
                continue
            g = FONT.crop((k * 8, 0, k * 8 + 8, 8))
            self.im.paste(g, (x + i * 8, y), g)

    def centre(self, s, cx, y):
        self.text(s, cx - len(s) * 4, y)

    def cursor(self, x, y):
        c = CUR.crop((0, 0, 8, 8))
        self.im.paste(c, (x, y), c)

    def audit(self):
        bad = []
        for s, x, y, note in self.items:
            if x + len(s) * 8 > INNER_RIGHT + (8 if self.name.startswith("title") else 0) or any(ch not in GLYPHS for ch in s):
                bad.append((s, x + len(s) * 8))
        return bad


def screens():
    out = []
    s = Screen("pause_items")
    s.window(8, 8, 30, 26)
    for t, y in (("ZANDER", 16), ("HP 20/20", 32), ("WILL 10/10", 40), ("GOLD 12", 56), ("HEAT 0", 72), ("MERCY 3/5", 80), ("STATUS none", 88), ("ITEMS", 104)):
        s.text(t, 16, y)
    for i, (n, c) in enumerate((("Builders Tea", 2), ("Meal Deal", 1), ("Charger", 1))):
        s.text(n, 24, 120 + i * 8)
        s.text("x" + str(c), 232 - 16, 120 + i * 8)
    s.cursor(16, 120)
    s.text("Z EQUIP  RIGHT OBJECTIVES", 16, 200)
    out.append(s)

    s = Screen("pause_equip")
    s.window(8, 8, 30, 26)
    s.text("EQUIP", 16, 16)
    s.text("ZANDER", 124, 16)
    for i, n in enumerate(("Dad's Good Knife", "Master Bolt", "Percy's Flintlock")):
        s.text(n, 40, 40 + i * 12)
    s.cursor(24, 40)
    s.text("NOW", 64, 84)
    s.text("SELECTED", 160, 84)
    s.text("CRIT", 16, 100)
    s.text("12", 64, 100)
    s.text("36", 160, 100)
    s.text("ESC back", 16, 192)
    out.append(s)

    import re
    gml = (ROOT / "game/scripts/pp_pause_menu/pp_pause_menu.gml").read_text(encoding="utf-8")
    s = Screen("pause_objectives")
    s.window(8, 8, 30, 26)
    s.text("OBJECTIVES", 16, 16)
    rows = [("MAIN QUEST", "DONE"), ("Calm the storm: defeat", ""), ("Morgan and Percy.", ""), ("", ""), ("MAIN QUEST 2", "OPEN"), ("Kill every monster.", ""),
            ("KILLED 1 of 4", ""), ("NEXT: clear the quay.", ""), ("", ""), ("SIDE: MASTER BOLT", "OPEN"), ("Defeat Morgan and every", ""),
            ("monster to earn it.", ""), ("DEALT WITH 2 of 5", ""), ("", ""), ("SIDE: TOWN", "OPEN"), ("Talk to the NPCs, see what", ""), ("happens, and find the shops.", ""), ("Mind the heat and police.", ""), ("NEXT: try the quay shop.", "")]
    for i, (t, r) in enumerate(rows[:19]):
        if t:
            s.text(t, 16, 32 + i * 8)
        if r:
            s.text(r, 240 - len(r) * 8, 32 + i * 8)
    s.text("*", 8, 32)
    s.text("UP DOWN SCROLL  LEFT BACK", 16, 192)
    out.append(s)

    s = Screen("battle_command")
    s.window(8, 168, 30, 8)
    for i, lab in enumerate(("FIGHT", "POWER", "TALK", "SPARE", "ITEM", "EQUIP")):
        s.text(lab, 40 + (i % 3) * 72, 178 + (i // 3) * 14)
    s.cursor(28, 178)
    s.text("HELD: Dad's Good Knife", 16, 220)
    out.append(s)

    s = Screen("battle_items")
    s.window(8, 168, 30, 8)
    for i, n in enumerate(("Builders Tea  x2", "Meal Deal  x1", "Charger  x1")):
        s.text(n, 40, 178 + i * 10)
    s.cursor(28, 178)
    out.append(s)

    s = Screen("shop")
    s.window(0, 0, 32, 30)
    s.text("QUAY SHOP", 16, 16)
    s.text("BUY", 16, 26)
    s.text("GOLD 12", 224 - 56, 16)
    for i, (n, p) in enumerate((("Builders Tea", "4"), ("Meal Deal", "3"), ("Charger", "2"))):
        s.text(n, 28, 40 + i * 12)
        s.text(p, 200, 40 + i * 12)
    s.cursor(16, 40)
    s.text("Z BUY LEFT/RIGHT SELL X EXIT", 16, 150)
    out.append(s)

    s = Screen("title_slots")
    s.centre("NEW GAME: CHOOSE A SLOT", 128, 66)
    for i, l in enumerate(("SLOT 1  EMPTY", "SLOT 2  QUAY  12 GOLD", "SLOT 3  EMPTY")):
        s.text(l, 16, 80 + i * 20)
    s.centre("Z CHOOSE   X BACK", 128, 168)
    out.append(s)

    s = Screen("title_options")
    s.window(24, 84, 26, 9)
    s.centre("SETTINGS", 128, 92)
    s.centre("SETTINGS ARE ON SHORE LEAVE", 128, 108)
    s.centre("BACK", 128, 128)
    s.cursor(128 - 40, 128)
    out.append(s)

    s = Screen("title_overwrite")
    s.centre("OVERWRITE SLOT 2?", 128, 84)
    s.centre("THE OLD RUN IS KEPT AS A BACKUP", 128, 100)
    s.centre("YES", 96, 128)
    s.centre("NO", 160, 128)
    out.append(s)

    s = Screen("choice_box_fight_ask")
    s.window(8, 168, 30, 8)
    s.text("* Mollie grips her umbrella.", 16, 176)
    s.text("* Fight her?", 16, 188)
    s.text("YES", 56, 208)
    s.text("NO", 136, 208)
    s.cursor(40, 208)
    out.append(s)
    return out


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("D:/Remote-Inbox/pp-win/menu-audit")
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    for s in screens():
        big = s.im.resize((512, 480), Image.NEAREST)
        big.save(out / (s.name + ".png"))
        report[s.name] = s.audit()
    print(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    main()
