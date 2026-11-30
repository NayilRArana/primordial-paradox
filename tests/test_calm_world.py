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
    assert re.search(r"function pp_world_calm\(\)[^}]*all_encounters_killed", gml("pp_ledger"), re.S)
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
    bad = re.compile(r"[–—]")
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
    for must in ("Soton Student", "Solent Student", "Chip Shop Owner", "Pub Landlord", "Crew Foreman", "Parking Warden"):
        assert must in names


def test_pedestrian_markers_are_calm_only_and_respawn():
    marks = [t for t in quay()["triggers"] if t.get("marker_kind") == "pedestrian"]
    assert len(marks) >= 6 and all(t["calm"] == "only" and t["once"] is False for t in marks)
    assert "PP_PED_RESPAWN_STEPS" in gml("pp_overworld") and "pp_pedestrian_pick" in gml("pp_overworld")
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
    assert actor["calm_only"] is True and actor["shop"] == "bloke_by_the_bins"
    text = json.dumps(load("data/items.json")["items"]) 
    for word in ("how to", "mg ", "dose", "gram"):
        assert word not in text.lower()
