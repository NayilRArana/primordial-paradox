"""Round 3 wire lane (2026-12-02) tests: r3 art wired into the game.

Percy overworld sheet macro, Morgan navy to pirate phase sprite swap, Percy boss
intro stance image, and battle background strips pointed at the _r3 names.
Source and data tests in the repo's usual style: read the GML and data the game
loads and assert the wired shape, so a revert fails.
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
OVERWORLD = "game/scripts/pp_overworld/pp_overworld.gml"
DIRECTOR = "game/scripts/pp_battle_director/pp_battle_director.gml"


def gml(rel):
    return (ROOT / rel).read_text(errors="ignore")


def data(rel):
    return json.loads((ROOT / rel).read_text())


def fn_body(src, name):
    """The text of one GML function, from its 'function <name>' line to the next top level function."""
    start = src.index("function " + name)
    rest = src[start + len("function " + name):]
    nxt = rest.find("\nfunction ")
    return rest if nxt < 0 else rest[:nxt]


def art_index_names():
    manifest = data("game/datafiles/art/title_manifest.json")
    names = set()
    for anim in manifest.get("animations", []):
        if isinstance(anim, dict) and anim.get("name"):
            names.add(anim["name"])
    return names


# 1. Percy overworld sheet.

def test_percy_macro_points_at_r3_sheet():
    src = gml(OVERWORLD)
    assert '#macro PP_PERCY_SHEET "percy_ow_r3"' in src
    assert "percy_ow_v2" not in src.split("PP_PERCY_SHEET")[1].split("\n")[0]
    # Fallback behaviour kept: the actor sheet reader still guards on the art index.
    assert 'pp_art_has(PP_PERCY_SHEET)' in src
    assert "percy_ow_r3" in art_index_names()


# 2. Morgan navy to pirate transform sprites.

def test_morgan_row_and_phase_sprites_name_indexed_sheets():
    enemies = {e["id"]: e for e in data("data/enemies/all.json")["enemies"]}
    morgan = enemies["morgan"]
    assert morgan["battle_sprite"] == "morgan_navy_big"
    phases = [p for p in morgan["phases"] if p["hp_at_or_below"] == 60]
    assert len(phases) == 1
    assert phases[0]["sprite"] == "morgan_pirate_big"
    names = art_index_names()
    assert "morgan_navy_big" in names
    assert "morgan_pirate_big" in names


def test_phase_schema_accepts_sprite():
    jsonschema = pytest.importorskip("jsonschema")
    schema = data("data/schemas/enemies.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    phase = schema["$defs"]["phase"]
    assert "sprite" in phase["properties"], "phase def must allow the sprite field"
    assert phase["properties"]["sprite"]["type"] == "string"
    assert "sprite" not in phase["required"], "sprite stays optional"
    validator = jsonschema.Draft202012Validator(schema)
    errors = list(validator.iter_errors(data("data/enemies/all.json")))
    assert errors == [], [str(e.message) for e in errors][:5]


def test_phase_crossing_swaps_battle_sprite():
    src = gml(DIRECTOR)
    body = fn_body(src, "pp_battle_enemy_phase_sync")
    assert 'variable_struct_exists(_row, "sprite")' in body
    assert "_battle.enemy_battle_sprite = string(_row.sprite)" in body
    big = fn_body(src, "pp_battle_enemy_big_name")
    assert "enemy_battle_sprite" in big
    assert 'variable_struct_exists(_battle.enemy, "battle_sprite")' in big


# 3. Percy boss intro stance image.

def test_stance_image_drawn_in_intro_file():
    src = gml(DIRECTOR)
    assert "boss_stance_r3" in src
    assert "quay_percy_intro" in src
    field = fn_body(src, "pp_battle_draw_field")
    # R10 boss v3: drawn at whole scale below the banner (56 tall), whole instead of cropped.
    # y is 88 not 56: feet at 200 stand on the ink ground band, the bottom
    # third is used. The 56 pin left legs over a black triangle and an empty
    # teal bottom third (coordinator, 2026-12-03 about 23:00).
    # y is 92 not 88 (R14: feet overlap the ground band at 200 instead
    # of ending exactly on it, where black shoes read as floating).
    assert '_battle.phase != PPBattlePhase.dodge' in src
    assert 'pp_battle_bg_y() + 92' in field
    assert 'pp_art_has("boss_stance_r3")' in field
    # Title text and timing untouched: the intro dialogue step is still there.
    step = fn_body(src, "pp_battle_step_intro")
    assert "intro_dialogue" in step
    dialogue = data("data/dialogue/all.json")
    ids = {d["id"]: d for d in dialogue["dialogues"]} if "dialogues" in dialogue else {}
    if not ids:
        # Fallback shape: walk any list of rows carrying an id.
        def walk(node):
            if isinstance(node, dict):
                if node.get("id"):
                    ids[node["id"]] = node
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(dialogue)
    intro = ids["quay_percy_intro"]
    text = json.dumps(intro)
    assert "PERCY SKYE" not in text  # the banner draws the title; no duplicate in the dialogue
    assert "Reincarnation of Poseidon" not in text
    assert "boss_stance_r3" in art_index_names()


# 4. Battle backgrounds point at the _r3 strips.

STRIPS = ["corridor", "wardroom", "deck_night", "quay_dusk", "quay_town",
          "ship_deck", "ship_office", "deck_night_r3", "quay_dusk_r3"]


def bg_clean(raw):
    s = raw.lower().replace(" ", "_").replace("-", "_")
    if len(s) >= 10 and s[:10] == "bg_battle_":
        s = s[10:]
    elif len(s) >= 7 and s[:7] == "battle_":
        s = s[7:]
    return s if s in STRIPS else ""


def test_encounter_bg_names_resolve_to_r3_strips():
    src = gml(DIRECTOR)
    assert '"deck_night_r3"' in src and '"quay_dusk_r3"' in src
    names = art_index_names()
    enc = data("data/encounters/all.json")["encounters"]
    by_id = {e["id"]: e for e in enc}
    assert by_id["tutorial_sailors"]["bg_battle"] == "bg_battle_deck_night_r3"
    assert by_id["percy"]["bg_battle"] == "bg_battle_quay_dusk_r3"
    assert by_id["morgan_gate"]["bg_battle"] == "bg_battle_quay_dusk_r3"
    for row in enc:
        for key in ("bg_battle", "background"):
            if key in row:
                cleaned = bg_clean(row[key])
                assert cleaned != "", (row["id"], key, row[key])
                assert "bg_battle_" + cleaned in names, row["id"]
    # No encounter still names an old strip without its _r3 replacement where one exists.
    for row in enc:
        assert row.get("bg_battle") != "bg_battle_deck_night"
        assert row.get("bg_battle") != "bg_battle_quay_dusk"


def test_no_em_or_en_dashes_in_touched_files():
    for rel in (OVERWORLD, DIRECTOR, "data/enemies/all.json",
                "data/schemas/enemies.schema.json", "data/encounters/all.json"):
        text = (ROOT / rel).read_text(errors="ignore")
        assert "\u2014" not in text and "\u2013" not in text, rel
