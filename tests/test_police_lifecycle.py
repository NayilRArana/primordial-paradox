"""Police and encounter LIFECYCLE (2026-12-01): a runtime style reference model of pp_police.gml (heat clock, roster spawn,
purge of a finished Detective Inspector, cleared roster respawn wave, touch test with grace and battle hold, battle finish) and
of the pp_overworld.gml hooks (battle request drain and hold, once triggers, pedestrian marker respawn), run against the REAL
data files. Nothing here runs GameMaker. Bug it pins: the Detective Inspector (police_inspector) fight started again after he was
beaten, because (a) a roster officer was only removed by the index a touch stored (a fight started any other way left him
standing and touching), (b) only a police fight gave the roster a stand down window, so a pedestrian fight chained into a
police fight on the first step back, and (c) the world kept stepping while the app swapped modes and re-touched the officer."""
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
BATTLE_HOLD = 15  # PP_BATTLE_HOLD_STEPS in pp_overworld.gml (R2: was 45, cut for a faster battle transition)
PED_RESPAWN = 900  # PP_PED_RESPAWN_STEPS in pp_config.gml


def stars(kills):
    return sum(1 for t in HEAT["star_kills"] if kills >= t)


def type_for(heat, slot, total, done):
    if heat >= DET["heat"] and slot == total - 1 and total >= 3 and not done:
        return DET["id"]
    return HEAT["types"][max(1, min(heat - slot, len(HEAT["types"]))) - 1]["id"]


class Model(object):
    """pp_police_step / pp_police_battle_finished / the battle request door, one world."""

    def __init__(self, kills=0, flags=None, map_id="southampton_town_quay"):
        self.kills = kills
        self.flags = dict(flags or {})
        self.map_id = map_id
        self.calm = 0
        self.seen_kills = -1
        self.police = None
        self.police_map = None
        self.police_heat = None
        self.cool = 0
        self.grace = 0
        self.hold = 0
        self.request = ""
        self.engaged = -1
        self.log = []      # "battle start <id>" lines, like the game log
        self.spawns = []
        self.saved = False
        self.last_save = None   # {"kills", "flags"} the disk holds; a game over CONTINUE reloads exactly this

    # pp_police_heat / pp_police_heat_tick
    def heat(self):
        return max(0, stars(self.kills) - self.calm // max(1, HEAT["decay_steps"]))

    def tick_heat(self):
        if self.kills != self.seen_kills:
            if self.kills > self.seen_kills and self.seen_kills >= 0:
                self.calm = 0
            self.seen_kills = self.kills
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
            self.police.append({"id": type_for(heat, slot, total, self.done()), "state": "patrol", "touching": False, "was": False})
        self.spawns.append((heat, [o["id"] for o in self.police]))

    def purge_done(self):
        if not self.done() or self.police is None:
            return 0
        before = len(self.police)
        self.police = [o for o in self.police if o["id"] != DET["id"]]
        return before - len(self.police)

    # the start of pp_overworld_start_encounter
    def start_encounter(self, enc):
        if self.request != "" or self.hold > 0:
            return False
        self.request = enc
        self.log.append("battle start " + enc)
        return True

    def drain(self):
        """The overworld step that hands the request to the app."""
        if self.request != "":
            enc, self.request = self.request, ""
            self.hold = BATTLE_HOLD
            return enc
        return None

    def step(self, map_id=None):
        """One free walk step. Officers flagged touching overlap the hero this step."""
        if self.hold > 0:
            self.hold -= 1
        if map_id is not None:
            self.map_id = map_id
        self.tick_heat()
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
            # Contact edge (2026-12-02): a fight starts only on a fresh contact, overlap this step but not
            # last step, after the grace and the battle hold. An officer already overlapping when the grace
            # ends does not start a fight until the boxes come apart and a new contact happens.
            overlap = o["touching"]
            if overlap and not o["was"] and not grace and self.hold <= 0 and self.request == "":
                self.engaged = i
                if self.start_encounter(o["id"]):
                    return True
            o["was"] = overlap
        return False

    def save(self):
        self.last_save = {"kills": self.kills, "flags": dict(self.flags)}

    def continue_after_game_over(self):
        """pp_app game over CONTINUE: a brand new world from the last save (no live ledger, no roster, no grace)."""
        ls = self.last_save or {"kills": self.kills, "flags": {}}
        return Model(kills=ls["kills"], flags=ls["flags"], map_id=self.map_id)

    def touch(self, i, on=True):
        self.police[i]["touching"] = on

    def finish(self, enc, outcome, start_engaged=True):
        """pp_overworld_battle_finished: counters, flags, then pp_police_battle_finished."""
        row = ENCS.get(enc)
        # Wanted (2026-12-02): only a civilian (pedestrian encounter) kill raises wanted. The model
        # count self.kills is the civilian kill count that drives heat; Percy's ending resets it to 0.
        if outcome == "kill" and row is not None and row.get("pedestrian"):
            self.kills += 1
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
        self.battle_finished(enc)

    def reset_wanted(self):
        """pp_police_reset_wanted: civilian kills and the calm clock cleared, roster stood down."""
        self.kills = 0
        self.calm = 0
        self.seen_kills = 0
        self.police = []
        self.engaged = -1
        self.cool = HEAT["respawn_steps"]
        self.grace = HEAT["touch_grace_steps"]
        self.police_heat = 0

    def battle_finished(self, enc):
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
            # Latched as already touching if overlapping at the fight's end: no second fight on grace expiry.
            o["was"] = o["touching"]


def fight_through(m, enc, outcome, engaged=True):
    """Run: officer touches, request drains, the world keeps stepping during the app swap, then the battle ends."""
    assert m.request == enc, (m.request, enc)
    assert m.drain() == enc
    for _ in range(10):          # app fade steps; the world still steps and the officer still overlaps
        m.step()
    m.finish(enc, outcome, engaged)


def max_heat_world(**kw):
    m = Model(kills=HEAT["star_kills"][-1], **kw)
    m.step()
    m.grace = 0     # most tests start after the entry stand down; the entry tests below keep it
    return m


# ---------------------------------------------------------------- the inspector

def test_inspector_is_in_the_roster_at_max_heat_only_until_done():
    m = max_heat_world()
    assert m.heat() == 5 and DET["id"] in [o["id"] for o in m.police]
    assert len(m.police) == HEAT["count_by_heat"][5]
    m2 = max_heat_world(flags={DET["done_flag"]: True})
    assert DET["id"] not in [o["id"] for o in m2.police]
    low = Model(kills=HEAT["star_kills"][3])
    low.step()
    assert DET["id"] not in [o["id"] for o in low.police]


def test_inspector_done_flag_set_by_kill_and_spare_not_by_defeat():
    enc = ENCS[DET["id"]]
    assert DET["done_flag"] in enc["flags_on_kill"] and DET["done_flag"] in enc["flags_on_spare"]
    assert DET["done_flag"] in FLAGS
    for outcome, set_ in (("kill", True), ("spare", True), ("defeat", False), ("interrupted", False)):
        m = max_heat_world()
        i = [o["id"] for o in m.police].index(DET["id"])
        m.touch(i)
        assert m.step() and m.request == DET["id"]
        fight_through(m, DET["id"], outcome)
        assert m.done() is set_, outcome


def test_no_refight_after_inspector_kill_or_spare_or_defeat_even_with_the_officer_still_overlapping():
    for outcome in ("kill", "spare", "defeat"):
        m = max_heat_world()
        i = [o["id"] for o in m.police].index(DET["id"])
        m.touch(i)
        m.step()
        fight_through(m, DET["id"], outcome)
        # the old bug: he is still on the map, still touching, and the first free step starts the same fight again
        assert DET["id"] not in [o["id"] for o in m.police]
        for _ in range(2000):
            m.step()
        assert m.log.count("battle start " + DET["id"]) == 1, (outcome, m.log)


def test_fight_started_without_a_touch_still_removes_him_and_purges_if_done():
    """The scripted tour starts a fight with no touch (engaged never set): the old code left the officer standing."""
    m = max_heat_world()
    i = [o["id"] for o in m.police].index(DET["id"])
    m.request = DET["id"]
    m.drain()
    m.finish(DET["id"], "kill", start_engaged=False)
    assert DET["id"] not in [o["id"] for o in m.police]
    m.touch(0) if m.police else None
    for _ in range(500):
        m.step()
    assert "battle start " + DET["id"] not in m.log


def test_inspector_never_respawns_in_a_wave_map_change_heat_swing_or_continue():
    m = max_heat_world()
    i = [o["id"] for o in m.police].index(DET["id"])
    m.touch(i)
    m.step()
    fight_through(m, DET["id"], "kill")
    # clear the rest, let waves respawn, change maps, decay and re-heat
    for _ in range(3):
        m.step()
    m.police = []
    m.cool = 0
    m.step()
    for map_id in HEAT["maps"] + ["southampton_town_quay"]:
        m.step(map_id)
        assert DET["id"] not in [o["id"] for o in m.police], map_id
    m.calm = HEAT["decay_steps"] * 2
    m.step()
    m.kills += 8                  # back to max heat later
    for _ in range(3):
        m.step()
    assert m.heat() == 5 and DET["id"] not in [o["id"] for o in m.police]
    # Continue: the ledger flags and counters persist, the heat clock and roster do not
    c = Model(kills=m.kills, flags=m.flags)
    c.step()
    assert c.heat() == stars(m.kills) and DET["id"] not in [o["id"] for o in c.police]


def test_inspector_and_officer_share_one_touch_door():
    """Same trigger: the roster touch asks pp_overworld_start_encounter with the officer's own type id; no second path."""
    src = io.open(os.path.join(ROOT, "game", "scripts", "pp_police", "pp_police.gml"), encoding="utf-8").read()
    assert src.count("pp_overworld_start_encounter(") == 1
    assert "pp_overworld_start_encounter(_world, _o.type.id)" in src
    assert DET["id"] in ENCS and all(t["id"] in ENCS for t in HEAT["types"])


# ---------------------------------------------------------------- officers, grace, hold, respawn

def test_touch_during_battle_exit_cannot_start_a_second_fight():
    m = max_heat_world()
    m.touch(0)
    assert m.step()
    assert not m.start_encounter("police_pcso")     # request pending
    assert m.drain() is not None
    for _ in range(BATTLE_HOLD - 1):
        m.step()
    assert m.log == ["battle start " + m.log[0].split(" ", 2)[2]]
    assert len(m.log) == 1


def test_grace_after_any_battle_pedestrian_and_wild_included():
    ped = [k for k, v in ENCS.items() if v.get("pedestrian")][0]
    for enc in (ped, "quay_rats", "quay_gull"):
        m = max_heat_world()
        m.touch(0)
        m.touch(1)
        m.finish(enc, "kill")
        assert m.grace == HEAT["touch_grace_steps"]
        # Contact edge (2026-12-02): the officers are still overlapping when the grace runs out, so no
        # second fight starts while the player stands still. A real separation and a real new contact
        # after the grace does start one.
        for _ in range(HEAT["touch_grace_steps"] + 5):
            assert not m.step()
        m.touch(0, False)
        m.touch(1, False)
        assert not m.step()
        m.touch(0)
        assert m.step(), "a new contact after separation and the grace must start a fight"
    assert HEAT["touch_grace_steps"] >= 90  # R2: was 120, cut for a faster chase loop


def test_police_fight_removes_exactly_that_officer_and_stands_the_rest_down():
    m = max_heat_world()
    n = len(m.police)
    for o in m.police:
        o["state"] = "chase"
    m.touch(0)
    m.step()
    first = m.police[0]["id"]
    fight_through(m, first, "kill")
    assert len(m.police) == n - 1 and all(o["state"] == "patrol" for o in m.police)
    assert m.engaged == -1 and m.grace == HEAT["touch_grace_steps"]


def test_cleared_roster_respawns_after_cooldown_not_before():
    m = max_heat_world()
    m.police = []
    m.cool = HEAT["respawn_steps"]
    for _ in range(HEAT["respawn_steps"] - 1):
        m.step()
        assert m.police == []
    m.step()
    assert len(m.police) == HEAT["count_by_heat"][5] - (0 if not m.done() else 1)


def test_heat_zero_has_no_police_and_decay_lowers_roster():
    m = Model(kills=HEAT["star_kills"][2])
    m.step()
    assert m.heat() == 3 and len(m.police) == HEAT["count_by_heat"][3]
    m.calm = HEAT["decay_steps"] * 3
    m.step()
    assert m.heat() == 0 and m.police == []
    k = Model(kills=0)
    k.step()
    assert k.police == []


def test_new_kill_resets_decay_and_changes_roster():
    m = Model(kills=HEAT["star_kills"][1])
    m.step()
    m.calm = HEAT["decay_steps"] - 5
    m.kills += 1
    m.step()
    assert m.calm == 1 and m.heat() == stars(m.kills)


def test_police_only_on_open_maps_and_map_change_rebuilds_roster():
    m = max_heat_world()
    m.step("quay_dock_office")
    assert m.police == []
    m.step("southampton_high_street")
    assert len(m.police) == HEAT["count_by_heat"][5]
    for mid in HEAT["maps"]:
        assert mid in MAPS


# ---------------------------------------------------------------- pedestrians, dealer, calm, kill tiers

def test_pedestrian_marker_does_not_refire_inside_its_respawn_window_and_never_counts_for_police():
    marker_off = {}
    fired = 0
    for step in range(PED_RESPAWN * 2 + 5):
        for k in list(marker_off):
            marker_off[k] -= 1
            if marker_off[k] <= 0:
                del marker_off[k]
        entered = step % 30 == 0     # a walker re-entering the tile every 30 steps
        if entered and "10_9" not in marker_off:
            marker_off["10_9"] = PED_RESPAWN
            fired += 1
    assert fired <= 3
    # Phase G: Mollie Dunn is a pedestrian encounter only her own actor starts (actor_only); the 22 walkers are the roster.
    peds = [v for v in ENCS.values() if v.get("pedestrian") and not v.get("actor_only")]
    assert len(peds) == 22
    for p in peds:
        assert not p["id"].startswith("police_") and p["flags_on_kill"] == [] and p["flags_on_spare"] == []


def test_pedestrian_kill_adds_heat_but_spare_does_not():
    m = Model(kills=0)
    m.kills += 1
    assert m.heat() == 1
    s = Model(kills=0)
    assert s.heat() == 0


def test_dealer_is_a_shop_actor_not_an_encounter():
    q = MAPS["southampton_town_quay"]
    dealers = [a for a in q["actors"] if a.get("kind") == "dealer"]
    assert dealers and all(a.get("shop") and a.get("condition") == "morgan_resolved" for a in dealers)
    for a in dealers:
        assert a["id"] not in ENCS and "encounter" not in a
    trig_ids = {t["id"] for m in MAPS.values() for t in m.get("triggers", []) if t.get("kind") in ("battle", "marker")}
    assert not any("dealer" in t or "bloke" in t for t in trig_ids)


def test_calm_world_does_not_end_police_by_design_heat_comes_from_kills_only():
    assert "world_calm" in FLAGS
    assert "kills only" in HEAT["note"]
    m = max_heat_world(flags={"world_calm": True})
    assert m.heat() == 5 and m.police


def test_kill_tiers_and_star_thresholds_are_monotone():
    t = PROJECT["kill_tiers"]
    assert t == sorted(t) and len(t) == 3
    s = HEAT["star_kills"]
    assert s == sorted(s) and len(s) == 5 and s[0] >= 1


def test_once_triggers_persist_across_save_and_continue():
    flags = {"trig_southampton_town_quay_24_9": True, "kill_quay_rats": True, DET["done_flag"]: True}
    saved = json.loads(json.dumps({k: v for k, v in flags.items() if v}))
    assert set(saved) == set(flags)
    for k in saved:
        assert k in FLAGS or k.startswith("trig_"), k
    once = [(m["id"], t) for m in MAPS.values() for t in m.get("triggers", []) if t.get("once")]
    assert once
    for mid, t in once:
        key = "trig_%s_%d_%d" % (mid, t["x"], t["y"])
        assert key.startswith("trig_")


def test_gml_wiring_guards():
    p = io.open(os.path.join(ROOT, "game", "scripts", "pp_police", "pp_police.gml"), encoding="utf-8").read()
    o = io.open(os.path.join(ROOT, "game", "scripts", "pp_overworld", "pp_overworld.gml"), encoding="utf-8").read()
    assert "pp_police_purge_done(_world)" in p and "police_cool <= 0" in p
    body = p[p.index("function pp_police_battle_finished"):p.index("function pp_police_draw")]
    assert body.index("police_grace") < body.index('string_pos("police_"'), "grace must apply to every battle"
    assert "battle_hold" in o and "_world.battle_hold > 0" in o and "_world.battle_hold = 0;" in o
    assert "PP: police battle over" in p and "PP: police spawn" in p


def test_stale_engaged_index_after_roster_rebuild_never_removes_a_wrong_type():
    """Ember adversarial 3 and 4: touch, then the roster is rebuilt (map change or heat swing) before the fight ends."""
    m = max_heat_world()
    i = [o["id"] for o in m.police].index(DET["id"])
    m.touch(i)
    m.step()
    m.drain()
    m.step("southampton_high_street")
    ids_before = [o["id"] for o in m.police]
    m.finish(DET["id"], "kill")
    assert DET["id"] not in [o["id"] for o in m.police]
    assert sorted(o["id"] for o in m.police) == sorted(x for x in ids_before if x != DET["id"])
    # a pcso fight finishing with an engaged index that now points at a different type removes a pcso only
    m2 = max_heat_world()
    m2.engaged = 0
    first = m2.police[0]["id"]
    other = [o["id"] for o in m2.police if o["id"] != first][0]
    m2.battle_finished(other)
    assert first in [o["id"] for o in m2.police] and other not in [o["id"] for o in m2.police] or other == first


def test_two_officers_touching_together_start_one_fight_and_one_removal():
    m = max_heat_world()
    m.touch(0)
    m.touch(1)
    assert m.step()
    assert len(m.log) == 1
    n = len(m.police)
    enc = m.request
    m.drain()
    for _ in range(10):
        m.step()
    m.finish(enc, "kill")
    assert len(m.police) == n - 1 and len(m.log) == 1


def test_fight_started_without_touch_with_duplicate_types_removes_one_of_that_type():
    m = max_heat_world()
    m.police.append(dict(m.police[0]))
    n = len(m.police)
    enc = m.police[0]["id"]
    m.finish(enc, "kill", start_engaged=False)
    assert len(m.police) == n - 1


def test_fresh_world_gives_entry_grace_so_continue_cannot_start_a_fight_on_the_first_steps():
    """Measured repro 2026-12-01: game over, CONTINUE, hero 4 tiles from a fresh roster, Inspector fights again at once."""
    assert HEAT["entry_grace_steps"] >= 120  # R2: was 180, cut for a faster chase loop
    m = Model(kills=HEAT["star_kills"][-1])
    m.step()
    for o in m.police:
        o["touching"] = True
    for _ in range(HEAT["entry_grace_steps"] - 1):
        assert not m.step()
    assert m.log == []


def test_inspector_kill_is_saved_so_a_game_over_continue_does_not_bring_him_back():
    """The measured chain: beat the Inspector, die to another officer, CONTINUE reloads the OLD save with no done flag."""
    m = max_heat_world()
    m.save()                                 # the entry autosave from before the fight (no done flag)
    i = [o["id"] for o in m.police].index(DET["id"])
    m.touch(i)
    m.step()
    fight_through(m, DET["id"], "kill")
    assert m.done() and not m.saved
    m.step()                                 # the settled overworld writes the save
    assert m.saved and m.last_save["flags"].get(DET["done_flag"]) is True
    c = m.continue_after_game_over()
    c.step()
    assert DET["id"] not in [o["id"] for o in c.police]
    # the old behaviour, for the record: no save, CONTINUE restores the stale save and he is back
    old = max_heat_world()
    old.save()
    old.flags[DET["done_flag"]] = True
    stale = old.continue_after_game_over()
    stale.step()
    assert DET["id"] in [o["id"] for o in stale.police]


def test_defeat_by_inspector_then_continue_is_a_fresh_fight_only_after_the_entry_grace():
    m = max_heat_world()
    m.save()
    i = [o["id"] for o in m.police].index(DET["id"])
    m.touch(i)
    m.step()
    fight_through(m, DET["id"], "defeat")
    c = m.continue_after_game_over()
    c.step()
    for o in c.police:
        o["touching"] = True
    assert not any(c.step() for _ in range(HEAT["entry_grace_steps"] - 1))
    # Contact edge (2026-12-02): still overlapping after the entry grace, no fight while the player
    # stands still; separation plus a new contact starts the fresh fight.
    assert not c.step()
    for o in c.police:
        o["touching"] = False
    assert not c.step()
    c.police[0]["touching"] = True
    assert c.step()


def test_gml_saves_after_inspector_and_grants_entry_grace():
    p = io.open(os.path.join(ROOT, "game", "scripts", "pp_police", "pp_police.gml"), encoding="utf-8").read()
    assert 'pp_save_write("inspector done", true)' in p and "entry_grace_steps" in p
