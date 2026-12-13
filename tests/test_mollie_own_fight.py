"""PLAYTEST BATCH 2026-12-13 Phase G: Mollie Dunn has her own enemy and encounter, separate from the Solent student walker."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
EN = {e["id"]: e for e in load("data/enemies/all.json")["enemies"]}
ENC = {e["id"]: e for e in load("data/encounters/all.json")["encounters"]}
DL = {r["id"]: r for r in load("data/dialogue/all.json")["dialogue"]}
FLAGS = load("data/flags.json")["flags"]
CARDS = {c["id"]: c for c in load("data/talk_cards.json")["cards"]}
OFF = load("data/talk_offline.json")
QUAY = [m for m in load("data/maps/all.json")["maps"] if m["id"] == "southampton_town_quay"][0]
OVW = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
LED = (ROOT / "game/scripts/pp_ledger/pp_ledger.gml").read_text(encoding="utf-8")

def test_separate_enemy_and_encounter():
    assert "mollie_dunn" in EN and "mollie_dunn" in ENC and ENC["mollie_dunn"]["enemies"] == ["mollie_dunn"]
    assert EN["mollie_dunn"]["id"] != "ped_solent_student" and ENC["mollie_dunn"]["id"] != "walk_solent_student"
    assert ENC["walk_solent_student"]["enemies"] == ["ped_solent_student"] and EN["ped_solent_student"]["name"] == "Meal Deal Kid"
    assert EN["mollie_dunn"]["name"] == "Mollie Dunn" and len(EN["mollie_dunn"]["name"]) <= 13

def test_she_is_a_human_in_line_with_the_other_pedestrians():
    e, ref = EN["mollie_dunn"], EN["ped_solent_student"]
    for k in ("max_hp", "attack", "patterns", "route_kind", "trust_to_spare", "spare_hp_percent"):
        assert e[k] == ref[k], k
    enc = ENC["mollie_dunn"]
    assert "tier" not in enc and enc["pedestrian"] is True and enc["actor_only"] is True       # human: spare allowed, mercy as a human
    assert e["route_kind"] == "regular" and enc["talk"]["mercy_to_spare"] == 60
    assert e["sprite"] == "spr_pp_ped_solent_student"        # her overworld look is the Solent student, so the battle art is the same one
    assert "actor_only" in LED[LED.index("function pp_pedestrian_pick"):LED.index("function pp_pedestrian_pick") + 900]

def test_her_lines_fit_and_have_no_dashes():
    ids = [ENC["mollie_dunn"][k] for k in ("intro_dialogue", "win_dialogue_kill", "win_dialogue_spare")] + [EN["mollie_dunn"]["talk_dialogue"], "quay_mollie_spared"]
    for i in ids:
        for l in DL[i]["lines"]:
            assert len(l) <= 28 and l.startswith("* ") and "\u2014" not in l and "\u2013" not in l, (i, l)
    assert len(DL["talk_mollie_dunn"]["lines"]) == 3
    assert "mollie_dunn" in CARDS and CARDS["mollie_dunn"]["enemy"] == "mollie_dunn"
    for k in ("reactions", "waiting", "suggestions"): assert "mollie_dunn" in OFF[k]

def test_flags_registered_and_set_by_outcomes():
    enc = ENC["mollie_dunn"]
    assert enc["flags_on_kill"] == ["mollie_dunn_killed"] and enc["flags_on_spare"] == ["mollie_dunn_spared"]
    assert "mollie_dunn_killed" in FLAGS and "mollie_dunn_spared" in FLAGS and all(("mollie_%d" % i) in FLAGS for i in (1, 2, 3))

def test_actors_use_her_own_encounter_and_old_saves_load():
    fighters = [a for a in QUAY["actors"] if a.get("fight_encounter")]
    assert len(fighters) == 5 and all(a["fight_encounter"] == "mollie_dunn" for a in fighters)
    # a save where the walker was killed (ped_solent_student_killed) must change nothing for Mollie: her gate reads only HER enemy
    assert 'pp_flow_encounter_enemy(string(_a.fight_encounter))' in OVW
    assert "ped_solent_student" not in json.dumps([a for a in QUAY["actors"] if a["id"].startswith("mollie_dunn")])
    spared = [a for a in QUAY["actors"] if a["id"] == "mollie_dunn_spared"][0]
    assert spared["condition"] == "mollie_dunn_spared" and "fight_encounter" not in spared and spared["dialogue"] == "quay_mollie_spared"
    # no soft lock: the visit flags are unchanged, and the fight ask is the same YES or NO box
    assert "talk_ask" in OVW and 'fight_ask == ""' in OVW

def test_kill_and_spare_handling_in_the_world():
    blk = OVW[OVW.index("function pp_overworld_battle_finished"):]
    blk = blk[:blk.index("function pp_overworld_spare_effect")]
    assert 'string(_fa_actor.fight_encounter) != string(_encounter_id)' in blk
    assert 'pp_world_destroy_actor(_world, _fa_names[_fa])' in blk and '_fa_actor.fight_encounter = ""' in blk
