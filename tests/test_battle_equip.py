"""Battle EQUIP (2026-12-01): the sixth command, the free swap, and its list, against the real data.

The game is GML and is not run here: a Python model of the equip state machine runs over data/items.json and data/flags.json,
and text reads pin that the GML carries the same wiring (command, free swap, 28 column fit).
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRECTOR = ("game", "scripts", "pp_battle_director", "pp_battle_director.gml")
COMMANDS = ("game", "scripts", "pp_battle_commands", "pp_battle_commands.gml")
COLS = 28


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def body(text, name):
    start = text.index("function %s(" % name)
    return text[start:text.index("\n}", start)]


ITEMS = json.loads(read("data", "items.json"))
WEAPONS = [r for r in ITEMS["items"] if r.get("kind") == "weapon"]


class Model:
    """The equip rules of pp_equip_* and the battle list, over a set of ledger flags and a kill tier."""

    def __init__(self, flags=(), tier=0):
        self.flags, self.tier = set(flags), tier
        self.turn_spent = 0
        self.stage = ""
        self.cursor = 0

    def owned(self, row):
        if "own_kill_tier" in row and self.tier >= row["own_kill_tier"]:
            return True
        if "own_flag" not in row:
            return "own_kill_tier" not in row
        return row["own_flag"] in self.flags

    def lst(self, member):
        # R2: a row with a wielders array is shared; pass_on_death_to hands it over once its pass_flag is set.
        out = []
        for r in WEAPONS:
            if r.get("wielder") == member or member in (r.get("wielders") or []):
                if self.owned(r):
                    out.append(r)
            elif r.get("pass_on_death_to") == member and r.get("pass_flag") in self.flags and self.owned(r):
                out.append(r)
        # Bug fix 2026-12-12: the member's own default (party.json weapon) leads the list.
        party = json.loads(read("data", "characters", "party.json"))["characters"]
        dflt = next((c.get("weapon") for c in party if c.get("member", c["id"]) == member), None)
        out.sort(key=lambda r: 0 if r["id"] == dflt else 1)
        return out

    def current(self, member):
        lst = self.lst(member)
        for r in lst:
            if "equip_flag" in r and r["equip_flag"] in self.flags:
                return r
        return lst[0] if lst else None

    def enabled(self, member):
        return len(self.lst(member)) >= 2

    def open(self, member):
        assert self.enabled(member)
        cur, lst = self.current(member), self.lst(member)
        self.cursor = next(i for i, r in enumerate(lst) if r is cur)
        self.stage = "equip"

    def move(self, member, d):
        self.cursor = (self.cursor + d) % len(self.lst(member))

    def confirm(self, member):
        row = self.lst(member)[self.cursor]
        for r in WEAPONS:
            if r.get("wielder") == row["wielder"] and "equip_flag" in r:
                self.flags.discard(r["equip_flag"])
        if "equip_flag" in row:
            self.flags.add(row["equip_flag"])
        self.stage = ""          # a swap never spends the turn: turn_spent is untouched

    def cancel(self):
        self.stage = ""


def diff_parts(now, sel):
    nc = now.get("crit_damage", now["damage_max"])
    sc = sel.get("crit_damage", sel["damage_max"])
    mean = lambda w: (w["damage_min"] + w["damage_max"]) * 0.5 * max(1, w.get("hits", 1))
    return [("ATK", round(mean(sel) - mean(now))), ("CRIT", sc - nc)]


def word(label, d):
    ui = ITEMS["equip_ui"]
    if d == 0:
        return ui["flat"]
    return ui[("atk_" if label == "ATK" else "crit_") + ("up" if d > 0 else "down")]


def diff_text(now, sel):
    ui = ITEMS["equip_ui"]
    if now["id"] == sel["id"]:
        return ui["in_hand"]
    parts = diff_parts(now, sel)
    if all(d == 0 for _, d in parts):
        return ui["same"]
    return " ".join("%s %s%d %s" % (lab, "+" if d > 0 else "", d, word(lab, d)) for lab, d in parts)[:COLS]


def test_default_is_the_knife_and_swap_is_free():
    m = Model(flags={"own_percys_flintlock"})
    assert m.current("zander")["id"] == "dads_good_knife"
    m.open("zander")
    m.move("zander", 1)
    m.confirm("zander")
    assert m.current("zander")["id"] == "percys_flintlock" and m.turn_spent == 0 and m.stage == ""
    m.open("zander")
    assert m.lst("zander")[m.cursor]["id"] == "percys_flintlock", "the cursor opens on the held weapon"
    m.move("zander", -1)
    m.confirm("zander")
    assert m.current("zander")["id"] == "dads_good_knife"


def test_cancel_changes_nothing_and_a_lone_weapon_refuses_equip():
    m = Model(flags={"own_percys_flintlock"})
    m.open("zander")
    m.move("zander", 1)
    m.cancel()
    assert m.current("zander")["id"] == "dads_good_knife" and m.turn_spent == 0
    for member in ("konrad", "hadrian"):
        assert not m.enabled(member)
    # 2026-12-12: the knife is Zander's alone, the trident is Percy's own default, the flintlock is shared (held once).
    assert m.enabled("percy") and [r["id"] for r in m.lst("percy")] == ["trident", "percys_flintlock"]
    assert not Model().enabled("zander"), "a new game holds only the knife"
    assert ITEMS["equip_ui"]["refused"] and len(ITEMS["equip_ui"]["refused"]) <= COLS


def test_corruption_tier_adds_master_bolt_and_it_equips():
    # R2: the Master Bolt is no longer a kill tier reward. Killing every counted storm encounter grants its own
    # flag (own_master_bolt, set by pp_battle_record), and that flag owns the bolt.
    m = Model(flags={"own_master_bolt"})
    ids = [r["id"] for r in m.lst("zander")]
    assert ids == ["dads_good_knife", "master_bolt"]
    m.open("zander")
    m.move("zander", 1)
    m.confirm("zander")
    assert m.current("zander")["id"] == "master_bolt" and "equip_master_bolt" in m.flags
    # the Kirin power reads the equipped Master Bolt flag: the row must exist and key off the same flag
    powers = {p["id"]: p for p in json.loads(read("data", "powers.json"))["powers"]}
    assert powers["sky_splitter_kirin"]["anim"] == "kirin"
    kirin = powers["sky_splitter_kirin"]
    assert kirin["unlock_weapon"] == "master_bolt"
    # model of pp_power_unlocked: the power is live while the wielder's equipped weapon is its unlock_weapon
    assert m.current(kirin["wielder"])["id"] == kirin["unlock_weapon"]
    m.open("zander")
    m.move("zander", -1)
    m.confirm("zander")
    assert m.current("zander")["id"] != kirin["unlock_weapon"], "swapping back to the knife drops the Kirin attack"
    assert "pp_equip_current(string(_power.wielder))" in read("game", "scripts", "pp_ledger", "pp_ledger.gml")


def test_all_three_weapons_equip_in_turn_and_only_one_flag_stays_on():
    m = Model(flags={"own_percys_flintlock", "own_master_bolt"})
    for i in range(3):
        m.open("zander")
        m.cursor = i
        m.confirm("zander")
        on = [r["equip_flag"] for r in WEAPONS if r.get("wielder") == "zander" and r.get("equip_flag") in m.flags]
        assert len(on) <= 1


def test_flags_exist_in_data():
    flags = json.loads(read("data", "flags.json"))["flags"]
    for r in WEAPONS:
        for k in ("own_flag", "equip_flag"):
            if k in r:
                assert r[k] in flags, r[k]


def test_diff_words_and_numbers():
    by = {r["id"]: r for r in WEAPONS}
    knife, gun, bolt = by["dads_good_knife"], by["percys_flintlock"], by["master_bolt"]
    assert diff_text(knife, knife) == "IN HAND NOW"
    assert diff_text(knife, gun) == "ATK +4 harder CRIT -3 less", diff_text(knife, gun)
    assert diff_text(gun, knife) == "ATK -4 softer CRIT +3 more"
    assert diff_text(knife, bolt) == "ATK +2 harder CRIT +24 more", diff_text(knife, bolt)   # Phase P: the bolt's plain top is 16 now (four perfect pulses); the conduit crit is 36 (Phase I 2026-12-13)


def test_every_ui_string_fits_28_columns_and_the_font():
    glyphs = re.search(r'return "(.*)";', body(read("game", "scripts", "pp_font", "pp_font.gml"), "pp_font_glyphs")).group(1).replace('\\"', '"')
    ui = ITEMS["equip_ui"]
    for k, v in ui.items():
        assert len(v) <= COLS and all(c in glyphs for c in v), (k, v)
    for r in WEAPONS:
        if r.get("wielder") == "zander":
            b = r["equip_blurb"]
            assert len(b) <= 13 and all(c in glyphs for c in b), b
            assert len(r["name"]) <= 20, "the list row holds 20 glyphs"
    for text in (json.dumps(ITEMS),):
        assert chr(0x2014) not in text and chr(0x2013) not in text


def test_gml_has_the_command_the_free_swap_and_the_guards():
    cmds, code = read(*COMMANDS), read(*DIRECTOR)
    assert 'label: "EQUIP"' in cmds and "PPCommand.equip" in cmds
    assert "equip = 5" in read("game", "scripts", "pp_config", "pp_config.gml")
    assert "case PPCommand.equip:" in cmds and "pp_battle_equip_list(_battle)) < 2" in cmds
    menu = body(code, "pp_battle_step_menu")
    assert "_entry.id == PPCommand.equip" in menu and "pp_battle_equip_open(_battle)" in menu
    assert menu.index("PPCommand.equip") < menu.index("_battle.turn += 1"), "equip returns before the turn counter moves"
    step = body(code, "pp_battle_equip_step")
    assert "pp_equip_set(" in step and "pp_battle_strike_ready(_battle)" in step and "_battle.turn +=" not in step and "_battle.turn =" not in step
    assert 'pp_pressed("cancel")' in step and 'pp_audio_play("menu_select")' in step
    assert "sub_stage == \"equip\"" in body(code, "pp_battle_sub_step")
    assert "PPCommand.equip) continue" in body(code, "pp_battle_high_swap"), "a High swap must never pick EQUIP"
    draw = body(code, "pp_battle_draw_equip")
    assert "pp_battle_draw_equip_diff(" in draw and "pp_text_fit(" in draw  # rows at pitch 9 inside the 6 row band: list rows, diff, blurb end by y 222, above the border at 224
    y0, pitch, cap = 168 + 8, 9, int(code.split("#macro PP_EQUIP_BATTLE_ROWS ")[1].split()[0])
    assert y0 + cap * pitch + 11 + 8 <= 224, "the equip rows must stay inside the band"
    assert "pp_battle_draw_equip(_battle)" in body(code, "pp_battle_draw_sub")
    assert 'PP: equip swap " + _oldid + " to "' in step and ", turn kept" in step
    assert len(ITEMS["equip_ui"]["keys"]) <= 14
