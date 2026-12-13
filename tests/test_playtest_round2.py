"""PLAYTEST BATCH 2026-12-13 round 2 (Phase F): trident crit numbers and twist window, dialogue choice arming, weapon how-to
lines, and the NPC fight ask for Mollie Dunn."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
DLG = (ROOT / "game/scripts/pp_dialogue/pp_dialogue.gml").read_text(encoding="utf-8")
OVW = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
CFG = (ROOT / "game/scripts/pp_config/pp_config.gml").read_text(encoding="utf-8")

def macro(name, src=GML):
    return float(re.search(r"#macro %s ([0-9.]+)" % name, src).group(1))

def pyround(x):
    return int(round(x))   # GML round is banker's like Python's

# ------------------------------------------------------------------ 1. the real landed numbers
FIGHT_MIN, FIGHT_MAX = macro("PP_FIGHT_DAMAGE_MIN", CFG), macro("PP_FIGHT_DAMAGE_MAX", CFG)
CRIT_POWER = int(macro("PP_CRIT_POWER"))
MULT = {"zander": 1.0, "percy": 1.0}

def knife(power, who="zander"):
    return max(1, pyround((FIGHT_MIN + (FIGHT_MAX - FIGHT_MIN) * power / 100) * MULT[who]))

def trident(charge, twisted, who="percy"):
    lo, hi, full = macro("PP_THR_WIN_LO"), macro("PP_THR_WIN_HI"), macro("PP_THR_FULL_DAMAGE")
    if lo <= charge <= hi:
        base = full
        if twisted: base = pyround(base * macro("PP_THR_CRIT_MULT"))
    else:
        base = 2
    return max(1, pyround(base * MULT[who]))

def test_landed_damage_figures():
    knife_crits = [knife(p) for p in range(CRIT_POWER, 101)]
    knife_plain_max = knife(CRIT_POWER - 1)
    tri_plain = trident(70, False)
    tri_crit = trident(70, True)
    print("LANDED vs the same enemy (no defence in the engine, both multipliers 1.0): knife crit %s (power %d to 100), "
          "knife best non-crit %d, trident full thrust %d, trident twisted crit %d" % (sorted(set(knife_crits)), CRIT_POWER, knife_plain_max, tri_plain, tri_crit))
    assert max(knife_crits) == 12 and min(knife_crits) >= 11
    assert tri_plain == 12 and tri_crit == 18
    assert tri_crit >= max(knife_crits) * 1.5          # the twisted crit is half as big again as the knife's crit
    assert MULT["percy"] >= MULT["zander"]
    party = json.loads((ROOT / "data/characters/party.json").read_text(encoding="utf-8"))["characters"]
    assert all(c["power_multiplier"] == 1.0 for c in party)

def test_twist_window_is_generous_and_pinned():
    lead, span, travel = int(macro("PP_THR_TWIST_LEAD")), int(macro("PP_THR_TWIST_SPAN")), int(macro("PP_THR_TRAVEL"))
    width = lead + span + 1
    assert width >= 12 and travel - lead >= 1          # 12 steps (200 ms at 60 fps), never before the stab starts
    assert "pp_thr_twist_in_window(_t.rel)" in GML and "Z NOW FOR THE TWIST!" in GML
    assert "_rel >= PP_THR_TRAVEL - PP_THR_TWIST_LEAD && _rel <= PP_THR_TRAVEL + PP_THR_TWIST_SPAN" in GML

# ------------------------------------------------------------------ 2. choice boxes arm late and never time out
ARM = int(macro("PP_CHOICE_ARM_STEPS", DLG))

class Box:
    """pp_dialogue_step in the small: the choice page and the press, mirrored from the GML."""
    def __init__(self): self.wait, self.picked, self.cursor = -1, None, 0
    def step(self, typed_done, pressed):
        if not typed_done: self.wait = -1; return
        if self.wait != 0:
            self.wait = ARM if self.wait < 0 else self.wait - 1
            return
        if pressed: self.picked = self.cursor

def test_the_press_that_shows_the_choice_never_picks():
    b = Box()
    b.step(True, True)                     # the confirm that skipped the typing, same frame as the page completing
    assert b.picked is None
    for _ in range(ARM): b.step(True, True)  # mashing through the arming steps picks nothing
    assert b.picked is None
    b.step(True, True)
    assert b.picked == 0

def test_choice_never_times_out():
    b = Box()
    for _ in range(100000): b.step(True, False)
    assert b.picked is None and b.wait == 0

def test_gml_pins_for_the_dialogue_fix():
    assert "#macro PP_CHOICE_ARM_STEPS 12" in DLG and ARM == 12
    assert "choice_wait: -1" in DLG and "_d.choice_wait = PP_CHOICE_ARM_STEPS" in DLG
    assert 'pp_text_reveal_step(_d.reveal, pp_action("confirm") && !pp_pressed("confirm"))' in DLG
    assert "timeout" not in DLG[DLG.index("function pp_dialogue_step"):DLG.index("function pp_dialogue_advance")].lower()

# ------------------------------------------------------------------ 3. how-to lines
def howto_strings():
    body = GML[GML.index("function pp_battle_howto_lines"):GML.index("function pp_cdt_grade_word")]
    return re.findall(r'"([^"]+)"', body)

def test_howto_lines_for_every_weapon():
    s = " | ".join(howto_strings())
    for needle in ("PRESS Z AS EACH PULSE HITS", "THE GOLD NODE", "HOLD Z TO DRAW BACK", "LET GO IN THE GOLD WINDOW", "PRESS Z NOW TO TWIST!",
                   "PRESS Z WHEN THE RING HITS", "THE GOLD RING", "PRESS Z WHEN THE MARK IS"):
        assert needle in s, needle
    for t in howto_strings():
        if t.isupper() or t.replace(" ", "").replace(":", "").replace("!", "").replace(".", "").isalpha():
            assert len(t) <= 28, t
    assert "pp_battle_draw_howto(_battle)" in GML and "else if (_battle.phase == PPBattlePhase.resolve) pp_battle_draw_howto" in GML

def test_conduit_per_pulse_feedback_words():
    body = GML[GML.index("function pp_cdt_grade_word"):GML.index("function pp_battle_draw_howto")]
    for w in ("PERFECT", "GOOD", "GRAZE", "MISS"):
        assert '"%s"' % w in body
    assert "pp_cdt_grade_word(_c.grades[array_length(_c.grades) - 1]) + \"!\"" in GML

# ------------------------------------------------------------------ 4. who offers a fight
def test_mollie_follows_the_same_flow():
    maps = json.loads((ROOT / "data/maps/all.json").read_text(encoding="utf-8"))["maps"]
    quay = [m for m in maps if m["id"] == "southampton_town_quay"][0]
    offers = sorted(a["id"] for a in quay["actors"] if a.get("fight_encounter"))
    assert offers == sorted(["mollie_dunn_1", "mollie_dunn_2", "mollie_dunn_3", "mollie_dunn_again", "mollie_dunn_calm"])
    enc = {e["id"] for e in json.loads((ROOT / "data/encounters/all.json").read_text(encoding="utf-8"))["encounters"]}
    assert all(a["fight_encounter"] in enc for a in quay["actors"] if a.get("fight_encounter"))
    assert 'talk_ask: ""' in OVW and "_world.talk_ask = string(_talk.fight_encounter)" in OVW
    assert 'pp_overworld_fight_ask(_world, _ta, "", _world.talk_ask_name)' in OVW
    assert '_fe + "_killed") || pp_ledger_flag(global.pp_ledger, _fe + "_spared")' in OVW

def test_non_combat_npcs_are_the_designed_ones():
    maps = json.loads((ROOT / "data/maps/all.json").read_text(encoding="utf-8"))["maps"]
    quay = [m for m in maps if m["id"] == "southampton_town_quay"][0]
    non = {a["id"] for a in quay["actors"] if not a.get("fight_encounter")}
    assert {"morgan", "percy", "shopkeeper", "save_star_quay", "save_star_bridge", "bloke_bins"} <= non
