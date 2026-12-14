"""Wanted / mercy separation and the double police fight fix (2026-12-02): a runtime style reference model of
pp_police.gml, pp_ledger.gml, pp_overworld.gml and pp_battle_director.gml, run against the REAL data files.
Nothing here runs GameMaker.

Rules pinned:
1. After any police fight ends (kill, spare, defeat via Continue), the same or another officer cannot start a
   fight without a real new contact after the grace period. The old level touch test fired the moment the
   grace ran out while the player stood still; the fix is a contact edge (fresh overlap only) plus the grace.
2. Mercy and wanted are two separate systems. Mercy is an in-battle meter only (talk_mercy in the director);
   wanted level (police heat) is an overworld value only, read from the civilian kill count, never from mercy.
3. The Percy fight ending (kill or spare) puts wanted at exactly 0, whatever the mercy meter or earlier kills.
4. Wanted rises with civilian (pedestrian encounter) kills and, since 2026-12-13, police kills (not the army tier), per the star_kills thresholds in data. Sparing
   a civilian does not raise it. Percy and story enemy kills never raise it.
5. Civilians are present and fightable after the Percy fight on both routes. Their presence is gated on
   percy_resolved, never on all_encounters_killed (the storm ending is unchanged).
6. Wanted level and the civilian kill count survive save and Continue. The count is bit flags in the ledger
   (wanted_kill_1 .. wanted_kill_64) because the save document carries the four route counters and the named
   flags and nothing else; flags are the save-safe channel and they are listed in data/flags.json.
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(*p):
    with io.open(os.path.join(ROOT, *p), encoding="utf-8-sig") as h:
        return json.load(h)


PROJECT = load("data", "project.json")
HEAT = PROJECT["heat"]
DET = HEAT["detective"]
ENCS = {e["id"]: e for e in load("data", "encounters", "all.json")["encounters"]}
FLAGS = set(load("data", "flags.json")["flags"])
MAPS = {m["id"]: m for m in load("data", "maps", "all.json")["maps"]}
WEIGHTS = [1, 2, 4, 8, 16, 32, 64]  # wanted_kill_1 .. wanted_kill_64 in pp_ledger.gml
BATTLE_HOLD = 15  # PP_BATTLE_HOLD_STEPS in pp_overworld.gml (R2: was 45, cut for a faster battle transition)


# --------------------------------------------------------------- pure mirrors
def stars(kills):
    return sum(1 for t in HEAT["star_kills"] if kills >= t)


def heat_of(civilian_kills, calm):
    return max(0, stars(civilian_kills) - calm // max(1, HEAT["decay_steps"]))


def encode_flags(n):
    n = max(0, min(127, n))
    return {"wanted_kill_%d" % w: bool((n // w) % 2) for w in WEIGHTS}


def decode_flags(flags):
    return sum(w for w in WEIGHTS if flags.get("wanted_kill_%d" % w))


def type_for(heat, slot, total, done):
    if heat >= DET["heat"] and slot == total - 1 and total >= 3 and not done:
        return DET["id"]
    return HEAT["types"][max(1, min(heat - slot, len(HEAT["types"]))) - 1]["id"]


def civilians_present(flags):
    """pp_overworld_marker_hidden for pedestrian markers: percy_resolved, percy_killed or percy_spared.
    Never all_encounters_killed, never world_calm."""
    return bool(flags.get("percy_resolved") or flags.get("percy_killed") or flags.get("percy_spared"))


class Model(object):
    """One overworld: wanted from civilian kills, roster, contact edge, grace, hold, save/Continue."""

    def __init__(self, flags=None, map_id="southampton_town_quay"):
        self.flags = dict(flags or {})
        self.map_id = map_id
        self.calm = 0
        self.seen = -1
        self.police = None
        self.police_map = None
        self.police_heat = None
        self.cool = 0
        self.grace = 0
        self.hold = 0
        self.request = ""
        self.engaged = -1
        self.log = []
        self.saved = False
        self.last_save = None  # what the disk holds: true flags only, names the save validator allows

    @property
    def civilian_kills(self):
        return decode_flags(self.flags)

    def set_civilian_kills(self, n):
        self.flags.update(encode_flags(n))

    def add_civilian_kill(self):
        self.set_civilian_kills(self.civilian_kills + 1)

    def heat(self):
        return heat_of(self.civilian_kills, self.calm)

    def tick(self):
        k = self.civilian_kills
        if k != self.seen:
            if k > self.seen and self.seen >= 0:
                self.calm = 0
            self.seen = k
        self.calm += 1

    def done(self):
        return bool(self.flags.get(DET["done_flag"]))

    def spawn(self, heat):
        self.police = []
        self.police_heat = heat
        if heat <= 0:
            return
        total = HEAT["count_by_heat"][min(heat, len(HEAT["count_by_heat"]) - 1)]
        for slot in range(total):
            self.police.append({"id": type_for(heat, slot, total, self.done()),
                                "state": "patrol", "touching": False, "was": False})

    def purge_done(self):
        if not self.done() or self.police is None:
            return 0
        before = len(self.police)
        self.police = [o for o in self.police if o["id"] != DET["id"]]
        return before - len(self.police)

    def start_encounter(self, enc):
        if self.request != "" or self.hold > 0:
            return False
        self.request = enc
        self.log.append("battle start " + enc)
        return True

    def drain(self):
        if self.request != "":
            enc, self.request = self.request, ""
            self.hold = BATTLE_HOLD
            return enc
        return None

    def step(self, map_id=None):
        if self.hold > 0:
            self.hold -= 1
        if map_id is not None:
            self.map_id = map_id
        self.tick()
        if self.map_id not in HEAT["maps"]:
            self.police = []
            return False
        heat = self.heat()
        if self.police is None or self.police_map != self.map_id or self.police_heat != heat:
            self.police_map = self.map_id
            self.cool = HEAT["respawn_steps"]
            self.spawn(heat)
            self.grace = max(self.grace, HEAT.get("entry_grace_steps", 300))
        if heat <= 0:
            return False
        self.purge_done()
        if self.done() and not self.saved:
            self.save()
            self.saved = True
        if self.cool > 0:
            self.cool -= 1
        if not self.police and self.cool <= 0:
            self.cool = HEAT["respawn_steps"]
            self.spawn(heat)
            self.purge_done()
            self.grace = max(self.grace, HEAT.get("entry_grace_steps", 300))
        grace = self.grace > 0
        if grace:
            self.grace -= 1
        for i, o in enumerate(self.police):
            overlap = o["touching"]
            if overlap and not o["was"] and not grace and self.hold <= 0 and self.request == "":
                self.engaged = i
                if self.start_encounter(o["id"]):
                    return True
            o["was"] = overlap
        return False

    def touch(self, i, on=True):
        self.police[i]["touching"] = on

    def separate_all(self):
        for o in self.police:
            o["touching"] = False

    def reset_wanted(self):
        """pp_police_reset_wanted."""
        self.set_civilian_kills(0)
        self.calm = 0
        self.seen = 0
        self.police = []
        self.engaged = -1
        self.cool = HEAT["respawn_steps"]
        self.grace = HEAT["touch_grace_steps"]
        self.police_heat = 0

    def finish(self, enc, outcome, start_engaged=True):
        """pp_overworld_battle_finished: record, flags, Percy reset, pp_police_battle_finished."""
        row = ENCS.get(enc)
        if outcome == "kill" and row is not None and (row.get("pedestrian") or (row.get("police") and not enc.startswith("police_army_"))):
            self.add_civilian_kill()
        if outcome == "kill":
            for f in row.get("flags_on_kill", []):
                self.flags[f] = True
        if outcome == "spare":
            for f in row.get("flags_on_spare", []):
                self.flags[f] = True
        if outcome in ("kill", "spare") and row is not None and row.get("enemies") and row["enemies"][0] == "percy":
            self.flags["percy_resolved"] = True
            self.reset_wanted()
        self.hold = 0
        if not start_engaged:
            self.engaged = -1
        self.grace = HEAT["touch_grace_steps"]
        if self.police is None:
            return
        if enc.startswith("police_"):
            idx = -1
            if 0 <= self.engaged < len(self.police) and self.police[self.engaged]["id"] == enc:
                idx = self.engaged
            else:
                for i, o in enumerate(self.police):
                    if o["id"] == enc:
                        idx = i
                        break
            if idx >= 0:
                del self.police[idx]
            if enc == DET["id"]:
                self.purge_done()
            self.cool = HEAT["respawn_steps"]
        self.engaged = -1
        for o in self.police:
            o["state"] = "patrol"
            o["was"] = o["touching"]

    def save(self):
        """pp_save snapshot: only set flags are written, and only names the save allows."""
        snap = {k: True for k, v in self.flags.items() if v}
        for k in snap:
            assert k in FLAGS or k.startswith("trig_") or k.startswith("scene_"), k
        self.last_save = {"flags": snap}

    def continue_after_game_over(self):
        ls = self.last_save or {"flags": {k: v for k, v in self.flags.items() if v}}
        return Model(flags=dict(ls["flags"]), map_id=self.map_id)


def wanted_world(kills=0, flags=None):
    m = Model(flags=flags)
    m.set_civilian_kills(kills)
    m.step()
    m.grace = 0  # most tests start after the entry stand down
    return m


def fight_through(m, enc, outcome):
    assert m.request == enc, (m.request, enc)
    assert m.drain() == enc
    for _ in range(10):
        m.step()
    m.finish(enc, outcome)


PED = [k for k, v in ENCS.items() if v.get("pedestrian")][0]


# ------------------------------------------------------------------ item 1
def test_no_second_police_fight_without_new_contact_after_win_kill_spare():
    for outcome in ("kill", "spare"):
        m = wanted_world(kills=HEAT["star_kills"][1])  # heat 2, two officers, one survives the fight
        m.touch(0)
        assert m.step()
        enc = m.request
        fight_through(m, enc, outcome)
        # Officer(s) still overlapping, grace runs out, long wait: exactly one fight, the one just fought.
        for o in m.police:
            o["touching"] = True
        for _ in range(HEAT["touch_grace_steps"] + 200):
            assert not m.step()
        assert m.log == ["battle start " + enc], (outcome, m.log)
        # A real separation and a real new contact after the grace: a fight may start again.
        m.separate_all()
        assert not m.step()
        m.touch(0)
        assert m.step()
        assert len(m.log) == 2, (outcome, m.log)


def test_officer_arriving_during_grace_does_not_fire_on_grace_expiry():
    m = wanted_world(kills=HEAT["star_kills"][1])  # heat 2, one officer survives the fight
    m.touch(0)
    m.step()
    enc = m.request
    fight_through(m, enc, "kill")
    # A surviving officer walks onto the hero during the grace (fresh overlap, still in grace).
    m.separate_all()
    assert not m.step()
    m.touch(0)
    assert not m.step()
    for _ in range(HEAT["touch_grace_steps"] + 50):
        assert not m.step()
    assert m.log == ["battle start " + enc]


def test_defeat_then_continue_needs_entry_grace_and_new_contact():
    m = wanted_world(kills=HEAT["star_kills"][0])
    m.save()
    m.touch(0)
    m.step()
    enc = m.request
    fight_through(m, enc, "defeat")  # defeat records nothing; Continue reloads the save
    c = m.continue_after_game_over()
    c.step()
    for o in c.police:
        o["touching"] = True  # fresh roster spawned near the hero, all overlapping
    for _ in range(HEAT["entry_grace_steps"] + 50):
        assert not c.step()
    assert c.log == []
    c.separate_all()
    assert not c.step()
    c.touch(0)
    assert c.step()
    assert len(c.log) == 1


def test_respawn_wave_needs_new_contact():
    m = wanted_world(kills=HEAT["star_kills"][0])
    m.police = []
    m.cool = 0
    m.step()  # respawn wave spawns with the entry grace
    for o in m.police:
        o["touching"] = True
    for _ in range(HEAT["entry_grace_steps"] + 50):
        assert not m.step()
    assert m.log == []
    m.separate_all()
    m.step()
    m.touch(0)
    assert m.step()


def test_inspector_refight_after_continue_needs_new_contact():
    m = wanted_world(kills=HEAT["star_kills"][-1])
    m.save()  # entry autosave, no done flag
    i = [o["id"] for o in m.police].index(DET["id"])
    m.touch(i)
    m.step()
    fight_through(m, DET["id"], "defeat")  # done flag not set by a defeat
    c = m.continue_after_game_over()
    c.step()
    assert DET["id"] in [o["id"] for o in c.police]  # he may return on Continue...
    for o in c.police:
        o["touching"] = True
    for _ in range(HEAT["entry_grace_steps"] + 50):
        assert not c.step()  # ...but only on a real new contact after the entry grace
    assert c.log == []
    c.separate_all()
    c.step()
    c.touch(0)
    assert c.step()


def test_gml_wiring_contact_edge():
    p = io.open(os.path.join(ROOT, "game", "scripts", "pp_police", "pp_police.gml"), encoding="utf-8").read()
    assert "pp_overworld_start_encounter(_world, _o.type.id)" in p
    assert p.count("pp_overworld_start_encounter(") == 1
    assert "_was_touch" in p and "battle_hold" in p and "touch: false" in p
    assert ".touch = pp_world_boxes_overlap" in p


# ------------------------------------------------------------------ item 3
def test_percy_ending_resets_wanted_to_zero_on_both_routes():
    for outcome in ("kill", "spare"):
        m = wanted_world(kills=10, flags={"percy_spared": True})
        m.calm = HEAT["decay_steps"] * 2  # decayed, and a high mercy reading elsewhere changes nothing
        m.police = [{"id": "police_pcso", "state": "chase", "touching": True, "was": True}]
        m.finish("percy", outcome)
        assert m.civilian_kills == 0 and m.heat() == 0, outcome
        assert m.flags.get("percy_resolved") is True
        assert m.police == []
        for _ in range(50):
            assert not m.step()
        assert m.heat() == 0 and m.log == []


def test_percy_defeat_does_not_reset_wanted():
    m = wanted_world(kills=7)
    m.finish("percy", "defeat")
    assert m.civilian_kills == 7 and m.heat() == stars(7)
    assert not m.flags.get("percy_resolved")


def test_gml_wiring_percy_reset():
    o = io.open(os.path.join(ROOT, "game", "scripts", "pp_overworld", "pp_overworld.gml"), encoding="utf-8").read()
    body = o[o.index("function pp_overworld_battle_finished"):o.index("function pp_overworld_trigger_seen")]
    assert "percy_resolved" in body and "pp_police_reset_wanted(_world)" in body
    assert 'pp_flow_encounter_enemy(_encounter_id) == "percy"' in body
    p = io.open(os.path.join(ROOT, "game", "scripts", "pp_police", "pp_police.gml"), encoding="utf-8").read()
    reset = p[p.index("function pp_police_reset_wanted"):p.index("function pp_police_ai")]
    assert "pp_ledger_reset_civilian_kills" in reset and "global.pp_heat.kills = 0" in reset
    assert "global.pp_heat.calm = 0" in reset and "_world.police = []" in reset


# ------------------------------------------------------------------ item 4
def test_only_civilian_and_police_kills_raise_wanted():
    m = wanted_world(kills=0)
    for enc in ("percy", "morgan_gate", "quay_rats", "police_army_tank"):
        m.finish(enc, "kill")
        assert m.civilian_kills == 0 and m.heat() == 0, enc
    m.finish(PED, "spare")
    assert m.civilian_kills == 0 and m.heat() == 0
    m.finish(PED, "defeat")
    assert m.civilian_kills == 0 and m.heat() == 0
    m.finish(PED, "kill")
    assert m.civilian_kills == 1 and m.heat() == 1
    m.finish(PED, "kill")
    assert m.civilian_kills == 2 and m.heat() == 2


def test_police_kills_count_like_civilians_and_the_army_is_reachable_by_a_mix():
    # 2026-12-13, Nayil: as in GTA, cop kills add heat. Army units do not.
    cops = [k for k, v in ENCS.items() if v.get("police") and not k.startswith("police_army_")]
    assert "police_constable" in cops and DET["id"] in cops
    for n in range(1, 7):
        a, b = wanted_world(kills=0), wanted_world(kills=0)
        for _ in range(n):
            a.finish("police_constable", "kill")
            b.finish(PED, "kill")
        assert a.civilian_kills == b.civilian_kills == n and a.heat() == b.heat()
    m = wanted_world(kills=0)
    for enc in (PED, "police_constable", PED, DET["id"]):          # 4 mixed kills = heat 4, where the army leads the roster
        m.finish(enc, "kill")
    assert m.heat() == 4 and HEAT["army"]["slots"]["4"]
    m.finish("police_riot", "kill")
    m.finish(PED, "kill")
    assert m.heat() == 5 and HEAT["army"]["slots"]["5"]            # 6 mixed kills = heat 5
    k = m.civilian_kills
    m.finish("police_army_tank", "kill")
    assert m.civilian_kills == k                                   # an army kill adds nothing


def test_star_thresholds_from_data():
    th = HEAT["star_kills"]
    assert th == [1, 2, 3, 4, 6]       # Phase M 2026-12-13: the quay holds 8 pedestrian markers plus Mollie, so the old 7 and 10 were out of reach
    assert [heat_of(k, 0) for k in (0, 1, 2, 3, 4, 5, 6, 9, 10, 99)] == [0, 1, 2, 3, 4, 4, 5, 5, 5, 5]
    for k in range(0, 30):
        assert heat_of(k + 1, 0) >= heat_of(k, 0)


def test_gml_wiring_civilian_and_police():
    d = io.open(os.path.join(ROOT, "game", "scripts", "pp_battle_director", "pp_battle_director.gml"), encoding="utf-8").read()
    body = d[d.index("function pp_battle_record"):d.index("function pp_battle_publish_outcome")]
    assert "pp_ledger_add_civilian_kill" in body and "pedestrian" in body and "police_army_" in body and "encounter.police" in body
    p = io.open(os.path.join(ROOT, "game", "scripts", "pp_police", "pp_police.gml"), encoding="utf-8").read()
    heat = p[p.index("function pp_police_heat()"):p.index("function pp_police_heat_tick")]
    assert "pp_ledger_civilian_kills" in heat and "pp_ledger_kills" not in heat and "mercy" not in heat.lower()


# ------------------------------------------------------------------ item 2
def test_mercy_and_wanted_are_separate_systems():
    storm = io.open(os.path.join(ROOT, "game", "scripts", "pp_storm", "pp_storm.gml"), encoding="utf-8").read()
    assert "function pp_world_mercy()" not in storm
    hud = storm[storm.index("function pp_storm_hud_draw"):storm.index("function pp_storm_hud_draw") + 400]
    assert '"MERCY"' not in hud and "pp_world_mercy" not in hud
    d = io.open(os.path.join(ROOT, "game", "scripts", "pp_battle_director", "pp_battle_director.gml"), encoding="utf-8").read()
    assert "talk_mercy" in d  # the in-battle mercy meter remains
    p = io.open(os.path.join(ROOT, "game", "scripts", "pp_police", "pp_police.gml"), encoding="utf-8").read()
    hud_draw = p[p.index("function pp_police_hud_draw"):]
    assert '"HEAT"' in hud_draw


# ------------------------------------------------------------------ item 5
def test_civilians_present_after_percy_on_both_routes():
    quay = MAPS["southampton_town_quay"]
    peds = [t for t in quay["triggers"] if t.get("kind") == "marker" and t.get("marker_kind") == "pedestrian"]
    assert len(peds) == 8
    for t in peds:
        # R16 (2026-12-04): the Solent student is visible from the start so
        # Nayil can find him; every other pedestrian still waits for Percy.
        if t.get("id") == "walk_solent_student":
            assert t.get("condition", "") == "", t
        else:
            assert t.get("condition") == "percy_resolved", t
        assert "calm" not in t, t  # not calm gated any more
    assert civilians_present({"percy_spared": True}) is True   # spare route, no all_encounters_killed
    assert civilians_present({"percy_killed": True}) is True   # kill route, no all_encounters_killed
    assert civilians_present({"percy_resolved": True}) is True
    assert civilians_present({}) is False
    assert civilians_present({"world_calm": True}) is False    # calm alone does not place them
    assert civilians_present({"all_encounters_killed": True}) is False
    assert "percy_resolved" in FLAGS
    # the storm ending is untouched: calm still needs every counted encounter and Percy dead
    ledger = io.open(os.path.join(ROOT, "game", "scripts", "pp_ledger", "pp_ledger.gml"), encoding="utf-8").read()
    calm = ledger[ledger.index("function pp_calm_condition"):ledger.index("function pp_calm_missing_text")]
    assert "pp_all_encounters_killed" in calm and "percy_killed" in calm


def test_gml_wiring_civilian_presence():
    o = io.open(os.path.join(ROOT, "game", "scripts", "pp_overworld", "pp_overworld.gml"), encoding="utf-8").read()
    body = o[o.index("function pp_overworld_marker_hidden"):o.index("function pp_overworld_fire")]
    gone = o[o.index("function pp_world_percy_gone"):o.index("function pp_overworld_marker_hidden")]
    assert "pedestrian" in body and "pp_world_percy_gone()" in body and "percy_resolved" in gone
    assert "all_encounters_killed" not in body


# ------------------------------------------------------------------ item 6
def test_civilian_count_bit_encoding_roundtrip():
    for n in list(range(0, 128)):
        assert decode_flags(encode_flags(n)) == n, n
    assert decode_flags(encode_flags(200)) == 127  # clamped to the exact range the flags encode
    assert all(k in FLAGS for k in encode_flags(5))


def test_wanted_and_count_survive_save_and_continue():
    m = wanted_world(kills=7)
    assert m.heat() == stars(7)
    m.save()
    c = m.continue_after_game_over()
    c.step()
    assert c.civilian_kills == 7
    assert c.heat() == stars(7)  # wanted level survives; the calm clock restarts on Continue
    # a reset is saved as absence: cleared bit flags are false and never written
    m.reset_wanted()
    m.save()
    assert not any(k.startswith("wanted_kill_") for k in m.last_save["flags"])
    c2 = m.continue_after_game_over()
    c2.step()
    assert c2.civilian_kills == 0 and c2.heat() == 0


def test_gml_wiring_flags_channel():
    ledger = io.open(os.path.join(ROOT, "game", "scripts", "pp_ledger", "pp_ledger.gml"), encoding="utf-8").read()
    for name in ("pp_ledger_civilian_kills", "pp_ledger_set_civilian_kills",
                 "pp_ledger_add_civilian_kill", "pp_ledger_reset_civilian_kills"):
        assert "function %s(" % name in ledger, name
    for w in WEIGHTS:
        assert ("wanted_kill_%d" % w) in FLAGS
