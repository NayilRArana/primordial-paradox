"""Calm quay (2026-11-30): world calm helper, storm off, pedestrian encounters, funny items, substances switch."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def gml(name):
    return (ROOT / "game" / "scripts" / name / (name + ".gml")).read_text(encoding="utf-8")


def quay():
    return [m for m in load("data/maps/all.json")["maps"] if m["id"] == "southampton_town_quay"][0]


def test_calm_helper_is_the_all_kills_flag_and_the_storm_obeys_it():
    assert re.search(r"function pp_world_calm\(\)[^}]*world_calm", gml("pp_ledger"), re.S)
    s = gml("pp_storm")
    for fn in ("pp_storm_active", "pp_storm_gate_open", "pp_storm_wind"):
        body = s[s.index("function " + fn):][:600]
        assert "pp_world_calm()" in body, fn
    assert "pp_storm_active(_world)" in gml("pp_audio")  # wind audio stops through the storm gate


def test_navy_dressing_is_removed_when_calm_and_percy_route_is_untouched():
    q = quay()
    wind = [t for t in q["triggers"] if t["id"] == "quay_bridge_wind"]
    assert wind and all(t["calm"] == "off" and t["condition"] == "!morgan_resolved" for t in wind)
    for a in q["actors"]:
        if a["id"] in ("morgan", "percy"):
            assert a["calm_hide"] is True and a["scene"]
    assert "pp_world_calm()" in gml("pp_overworld")


def test_pedestrian_roster_is_wide_complete_and_safe():
    encs = [e for e in load("data/encounters/all.json")["encounters"] if e.get("pedestrian")]
    enemies = {e["id"]: e for e in load("data/enemies/all.json")["enemies"]}
    dlg = {d["id"]: d for d in load("data/dialogue/all.json")["dialogue"]}
    cards = {c["id"] for c in load("data/talk_cards.json")["cards"]}
    off = load("data/talk_offline.json")
    assert len(encs) >= 16
    bad = re.compile(r"[\u2013\u2014]")
    for e in encs:
        assert e["unlock_exempt"] is True  # the Sky Splitter rule must not count them
        eid = e["enemies"][0]
        assert eid in enemies and eid in cards and eid in off["reactions"]
        for k in ("battle_intro_" + eid, "talk_" + eid, eid + "_win_kill", eid + "_win_spare"):
            assert k in dlg, k
        for t in (1, 2, 3):  # a fear variant per kill tier
            for base in ("battle_intro_", "talk_"):
                row = dlg["%s%s__k%d" % (base, eid, t)]
                assert len(row["lines"]) <= 3 and all(len(l) <= 28 for l in row["lines"])
        for d in dlg.values():
            assert not bad.search(" ".join(d.get("lines", [])))
    names = " ".join(e["name"] for e in enemies.values())
    for must in ("Soton Student", "Meal Deal Kid", "Chippy Owner", "Pub Landlord", "Crew Foreman", "Ticket Warden"):
        assert must in names


def test_pedestrian_markers_appear_after_percy_resolved_and_respawn():
    # WANTED 2026-12-02: civilians are present and fightable after the Percy fight on BOTH the spare route
    # and the kill route. The marker gate is percy_resolved, never the calm gate and never
    # all_encounters_killed. percy_resolved is set on both Percy endings and migrated from the older
    # percy_killed / percy_spared flags for pre-existing saves.
    marks = [t for t in quay()["triggers"] if t.get("marker_kind") == "pedestrian"]
    assert len(marks) >= 6
    # R16 (2026-12-04): the Solent student (walk_solent_student) is visible
    # from the start so Nayil can find him; all other pedestrians still
    # wait for percy_resolved.
    others = [t for t in marks if t.get("id") != "walk_solent_student"]
    assert all(t["condition"] == "percy_resolved" and t["once"] is False for t in others)
    assert all("calm" not in t for t in marks)
    flags = load("data/flags.json")["flags"]
    for f in ("percy_resolved", "percy_killed", "percy_spared"):
        assert f in flags, f
    o = gml("pp_overworld")
    # R16 (2026-12-04): the pedestrian branch grew (kill flag plus the Solent
    # look 9 early return), so the 800 char window no longer reaches the calm
    # line. Read the whole function instead.
    hidden = o[o.index("function pp_overworld_marker_hidden"):]
    hidden = hidden[:hidden.index("\n}\n")]
    ped = hidden[hidden.index("pedestrian"):hidden.index("if (!variable_struct_exists(_tr, \"calm\"))")]
    assert "pp_world_percy_gone()" in ped
    gone = o[o.index("function pp_world_percy_gone"):]
    gone = gone[:gone.index(chr(10) + "}" + chr(10))]
    for f in ("percy_resolved", "percy_killed", "percy_spared"):
        assert f in gone, f
    assert "all_encounters_killed" not in ped and "pp_world_calm()" not in ped
    assert 'pp_ledger_set_flag(global.pp_ledger, "percy_resolved", true)' in o
    new_world = o[o.index("function pp_overworld_new"):o.index("function pp_overworld_new") + 1200]
    assert '"percy_killed"' in new_world and '"percy_spared"' in new_world and '"percy_resolved"' in new_world
    finished = o[o.index("function pp_overworld_battle_finished"):o.index("function pp_overworld_battle_finished") + 3500]
    assert '"percy"' in finished and "pp_police_reset_wanted" in finished
    assert "PP_PED_RESPAWN_STEPS" in o and "pp_pedestrian_pick" in o
    assert (ROOT / "game" / "sprites_src" / "chars" / "ped_ow_v1.png").exists()


def test_new_statuses_and_items_resolve():
    rows = {r["id"]: r for r in load("data/status_effects.json")["status_effects"]}
    for sid in ("seasick", "full", "saucy", "smug", "pride", "puffed", "wheezy", "mellow", "jittery", "tripping", "shroomed"):
        assert sid in rows and len(rows[sid]["short"]) <= 6, sid
    items = {i["id"]: i for i in load("data/items.json")["items"]}
    funny = [i for i in items.values() if i["id"] in ("greggs_sausage_roll", "meal_deal", "brickies_flask", "spoons_pint", "curry_sauce_sachet",
             "ferry_ticket", "victoria_sponge", "staffie_treat", "saints_scarf", "tote_bag", "bag_of_chips", "parking_ticket",
             "prosecco_bottle", "commentary_radio", "hot_cross_bun")]
    assert len(funny) >= 14
    shop = {l["item"] for l in load("data/shop.json")["shops"][0]["inventory"]}
    assert all(i["id"] in shop for i in funny)


def test_substances_switch_gates_items_dealer_and_shop():
    assert load("data/project.json")["substances_enabled"] is True
    sub = {i["id"] for i in load("data/items.json")["items"] if i.get("substance")}
    assert len(sub) >= 6
    dealer = [s for s in load("data/shop.json")["shops"] if s["id"] == "bloke_by_the_bins"][0]
    assert {l["item"] for l in dealer["inventory"]} == sub and dealer["location"] == ""
    shop0 = {l["item"] for l in load("data/shop.json")["shops"][0]["inventory"]}
    assert not (shop0 & sub)  # substances are sold only by the dealer
    o = gml("pp_overworld")
    assert "pp_substances_enabled()" in o and 'string(_a.kind) == "dealer"' in o
    assert re.search(r"function pp_substances_enabled\(\)[^}]*substances_enabled", gml("pp_ledger"), re.S)
    actor = [a for a in quay()["actors"] if a["id"] == "bloke_bins"][0]
    # R8: the dealer is placed by the morgan_resolved condition, so he is
    # findable on the quay in a normal run, not only once calm.
    assert actor.get("condition") == "morgan_resolved" and not actor.get("calm_only")
    assert actor["shop"] == "bloke_by_the_bins"
    text = json.dumps(load("data/items.json")["items"]) 
    for word in ("how to", "mg ", "dose", "gram"):
        assert word not in text.lower()


# ---- GATE FIX 2026-11-30: tested against Nayil's REAL save and the REAL reachable route -----------------------------------

REAL_SAVE_FLAGS = {  # decoded from the real pp_save_01.json (third bug report); counters: regulars_killed 5, bosses_killed 1, spared 0
    "kill_quay_officer", "kill_morgan_gate", "morgan_killed", "kill_quay_gull", "kill_quay_knot", "kill_quay_wave",
    "percy_killed", "own_percys_flintlock", "corrupt_seen_1", "corrupt_seen_2", "corrupt_seen_3", "demo_complete",
    "trig_southampton_town_quay_25_30", "trig_southampton_town_quay_24_21", "trig_southampton_town_quay_27_31",
    "trig_southampton_town_quay_24_9",
}


def counted_ids():
    return [e["id"] for e in load("data/encounters/all.json")["encounters"]
            if not e.get("forced_defeat") and not e.get("unlock_exempt")]


MONSTERS = [e["id"] for e in load("data/encounters/all.json")["encounters"] if e.get("tier") == "monster"]


def calm_mirror(flags, spared=0):
    """Python mirror of pp_calm_first_missing / pp_calm_condition. Returns (calm, first_missing). Flags only, no counters."""
    # TIERS 2026-12-13: only the monsters (tier "monster") decide it; a spare of a human never blocks it.
    for eid in MONSTERS:
        if "kill_" + eid not in flags and "dealt_" + eid not in flags:
            return False, eid
    if "percy_killed" in flags or "kill_percy" in flags or "percy_spared" in flags or "percy_resolved" in flags:
        return True, ""
    return False, "percy"


def test_real_save_is_not_calm_and_names_the_rats_then_is_calm_with_them():
    assert counted_ids() == ["morgan_gate", "quay_gull", "quay_rats", "quay_knot", "quay_officer", "quay_wave"]
    flags = set(REAL_SAVE_FLAGS)
    calm, missing = calm_mirror(flags)
    assert calm is False and missing == "quay_rats"
    flags.add("kill_quay_rats")
    assert calm_mirror(flags) == (True, "")
    assert calm_mirror(flags, spared=1)[0] is True      # sparing a human never blocks the calm
    flags.discard("percy_killed")
    assert calm_mirror(flags) == (False, "percy")


def test_counter_never_credits_and_unreachable_rows_are_exempt():
    enc = {e["id"]: e for e in load("data/encounters/all.json")["encounters"]}
    for eid in ("tutorial_sailors", "office_slime", "percy", "deck_hound"):
        assert enc[eid]["unlock_exempt"] is True, eid
    led = gml("pp_ledger")
    body = led[led.index("function pp_all_encounters_killed()"):led.index("function pp_calm_condition()")]
    assert "pp_ledger_kills" not in body and "legacy" not in body
    assert "world_calm" in load("data/flags.json")["flags"]
    cond = led[led.index("function pp_calm_condition()"):][:400]
    assert "percy_killed" in cond and "pp_all_encounters_killed()" in cond


def _walkable(q):
    col = q["collision"]
    return lambda x, y: 0 <= y < len(col) and 0 <= x < len(col[0]) and col[y][x] == "0"


def _reach(q, start, blocked=()):
    ok = _walkable(q)
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in seen and n not in blocked and ok(*n):
                seen.add(n)
                todo.append(n)
    return seen


def test_every_required_encounter_is_reachable_from_the_quay_spawn_by_bfs():
    q = quay()
    sp = q["spawns"]["start"]
    seen = _reach(q, (sp["x"], sp["y"]))
    required = set(counted_ids())
    markers = {}
    for t in q["triggers"]:
        if t["kind"] == "marker" and t["id"] in required:
            markers.setdefault(t["id"], []).append((t["x"], t["y"]))
    for a in q["actors"]:
        if a["id"] == "morgan":
            markers["morgan_gate"] = [(a["x"], a["y"])]
        if a["id"] == "percy":
            markers["percy"] = [(a["x"], a["y"])]
    for eid in list(required) + ["percy"]:
        assert eid in markers, "%s has no marker or actor on the quay" % eid
        assert all(p in seen for p in markers[eid]), "%s unreachable from the quay spawn" % eid


def test_rats_cannot_be_dodged_they_span_the_only_way_to_percy():
    q = quay()
    sp = q["spawns"]["start"]
    rats = {(t["x"], t["y"]) for t in q["triggers"] if t["id"] == "quay_rats"}
    assert len(rats) >= 3 and all(t["condition"] == "!kill_quay_rats" for t in q["triggers"] if t["id"] == "quay_rats")
    percy = [(a["x"], a["y"]) for a in q["actors"] if a["id"] == "percy"][0]
    assert percy in _reach(q, (sp["x"], sp["y"]))
    assert percy not in _reach(q, (sp["x"], sp["y"]), blocked=rats), "a path to Percy that skips the rats exists"


def test_dock_office_has_no_door_from_the_quay_so_its_slime_is_exempt():
    maps = {m["id"]: m for m in load("data/maps/all.json")["maps"]}
    into = [(m, t) for m in maps.values() for t in m["triggers"] if t["kind"] == "map" and t["id"] == "quay_dock_office"]
    assert not into
    assert [e for e in load("data/encounters/all.json")["encounters"] if e["id"] == "office_slime"][0]["unlock_exempt"] is True
