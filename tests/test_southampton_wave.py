"""PLAYTEST BATCH 2026-12-13 Phase E: Southampton cheap first wave plus the Berners-Lee nods 1 to 7."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
def load(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
DL = {r["id"]: r for r in load("data/dialogue/all.json")["dialogue"]}
EN = {e["id"]: e for e in load("data/enemies/all.json")["enemies"]}
ENC = {e["id"]: e for e in load("data/encounters/all.json")["encounters"]}
QUAY = [m for m in load("data/maps/all.json")["maps"] if m["id"] == "southampton_town_quay"][0]

def pages(i):
    r = DL[i]
    return [p["lines"] for p in r["pages"]] if "pages" in r else [r["lines"][k:k + 3] for k in range(0, len(r["lines"]), 3)]

def test_monster_names_ids_untouched():
    assert [ENC[i]["name"] for i in ("quay_gull", "quay_rats", "quay_knot", "quay_wave")] == ["Quay Gull", "Woolhouse Rat", "Pier Knot", "Double Tide"]
    assert [EN[i]["name"] for i in ("gull", "deck_rat", "rope_knot", "rogue_wave")] == ["Quay Gull", "Woolhouse Rat", "Pier Knot", "Double Tide"]
    assert all(len(EN[i]["name"]) <= 13 for i in ("gull", "deck_rat", "rope_knot", "rogue_wave"))   # the plate fits 13 columns
    assert [ENC[i]["enemies"] for i in ("quay_gull", "quay_rats", "quay_knot", "quay_wave")] == [["gull"], ["deck_rat"], ["rope_knot"], ["rogue_wave"]]

def test_intro_and_talk_reminder_lines_fit():
    for i in ("battle_intro_gull", "battle_intro_deck_rat", "battle_intro_rope_knot", "battle_intro_rogue_wave"):
        assert all(len(l) <= 28 and l.startswith("* ") for l in DL[i]["lines"]), i
    for e in ("gull", "deck_rat", "rope_knot", "rogue_wave"):
        rem = EN[e]["talk_reminder"]
        assert len(rem) == 3 and all(len(l) <= 28 and l.startswith("* ") for l in rem)
    assert EN["rogue_wave"]["talk_reminder"][1] == "* It rises, stalls, rises."      # fact check: never 'twice'
    assert "* The tide comes in." in DL["battle_intro_rogue_wave"]["lines"] and "* Then hangs about." in DL["battle_intro_rogue_wave"]["lines"]
    gml = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8")
    assert "talk_reminder" in gml

SAYS = {"say_notice_board", "say_lamp_web", "say_door_404", "say_data_pod", "say_public_terminal", "say_web_science",
        "say_plaque_berners_lee", "say_hythe_board", "say_no_ball_games", "say_gull_bin", "say_unilink_stop",
        "say_woolston_chain", "say_door_red_funnel_calm", "say_door_dancing_man"}

def test_every_new_text_fits_the_box_and_page():
    for i in SAYS:
        for pg in pages(i):
            assert 1 <= len(pg) <= 3, i
            assert all(len(l) <= 28 and l.startswith("* ") for l in pg), (i, pg)

def test_named_plaque_and_nods_wording():
    flat = " ".join(l[2:] for pg in pages("say_plaque_berners_lee") for l in pg)
    assert flat == "A small plaque. Sir Tim Berners-Lee devised the web and wrote the first browser and server at CERN. He has a Southampton connection. Please keep the doors open."
    assert "web.is.for.everyone.test" in " ".join(l for pg in pages("say_lamp_web") for l in pg)
    assert "this.is" not in json.dumps(DL["say_lamp_web"])
    assert pages("say_door_404")[0] == ["* ERROR 404: ROOM NOT", "* FOUND. It has moved.", "* Try the corridor."]
    assert pages("say_notice_board")[0] == ["* PUBLIC NOTICE BOARD", "* Anyone may read this.", "* Anyone may add to it."]
    assert "intentionally open" in json.dumps(DL["say_public_terminal"])
    assert "WEB SCIENCE" in json.dumps(DL["say_web_science"]) and "DATA POD" in json.dumps(DL["say_data_pod"])
    stu = " ".join(DL["talk_ped_soton_student"]["lines"])
    assert "dissertation is on the" in stu and "links to something" in stu

PLACED = {  # id: (x, y, tile char)
    "say_notice_board": (14, 14, "S"), "say_public_terminal": (13, 14, "D"), "say_lamp_web": (19, 23, "L"),
    "say_door_404": (29, 7, "D"), "say_data_pod": (38, 28, "X"), "say_web_science": (21, 7, "S"),
    "say_plaque_berners_lee": (31, 25, "S"), "say_hythe_board": (26, 16, "S"), "say_no_ball_games": (26, 7, "S"),
    "say_gull_bin": (36, 15, "O"), "say_unilink_stop": (32, 15, "h"), "say_woolston_chain": (21, 33, "b"),
}

def test_placement_on_the_quay():
    by = {t["id"]: t for t in QUAY["triggers"] if t["kind"] == "say"}
    for i, (x, y, ch) in PLACED.items():
        assert (by[i]["x"], by[i]["y"]) == (x, y), i
        assert QUAY["tiles"][y][x] == ch, i
    funnel = [t for t in QUAY["triggers"] if t["id"] == "say_door_red_funnel"]
    assert len(funnel) == 3 and all(t["calm_id"] == "say_door_red_funnel_calm" for t in funnel)
    ov = (ROOT / "game/scripts/pp_overworld/pp_overworld.gml").read_text(encoding="utf-8")
    assert 'variable_struct_exists(_trigger, "calm_id") && pp_world_calm()' in ov

def test_held_back_and_softened_claims_are_absent():
    blob = json.dumps(DL) + json.dumps(EN) + json.dumps(QUAY)
    for bad in ("Titanic", "724", "175", "Hythe Pier Warden", "Every ten minutes", "Tide comes in. Twice", "ship horn", "Mayflower"):
        assert bad not in blob, bad
    assert "UNILINK stop. U1." in blob and "Every few minutes" in blob
    assert "ran here till 1977" not in blob or "till 1977" in blob

def test_no_long_dashes_and_datafiles_match():
    for i in SAYS:
        assert "\u2014" not in json.dumps(DL[i], ensure_ascii=False) and "\u2013" not in json.dumps(DL[i], ensure_ascii=False)
    for n in ("maps", "dialogue", "enemies", "encounters"):
        assert (ROOT / "data" / n / "all.json").read_bytes() == (ROOT / "game/datafiles" / n / "all.json").read_bytes()
