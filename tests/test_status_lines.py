"""Phase L 2026-12-13: every status has two wordings (party target, enemy target) and the game shows only the one that applies; every
string the status UI draws uses only glyphs the font has (the semicolon is not one, which garbled the Jittery line) and fits 28 columns."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GML = (ROOT / "game/scripts/pp_battle_director/pp_battle_director.gml").read_text(encoding="utf-8").replace("\r\n", "\n")
FONT = (ROOT / "game/scripts/pp_font/pp_font.gml").read_text(encoding="utf-8")
ST = json.loads((ROOT / "data/status_effects.json").read_text(encoding="utf-8"))["status_effects"]


def font_glyphs():
    m = re.search(r'return "( !\\"\'\(\)\*,-\./[^\n]*?)";', FONT)
    assert m, "the font's glyph string moved"
    return set(m.group(1).replace('\\"', '"'))


def body(name):
    i = GML.index("function %s(" % name)
    return GML[i:GML.index("\n}\n", i)]


def test_every_status_has_both_wordings_and_they_differ():
    assert len(ST) >= 20
    for r in ST:
        a, e = r.get("line_actor", ""), r.get("line_enemy", "")
        assert a and e, r["id"]
        assert a != e, r["id"]
        assert a.startswith(("You", "Your")), (r["id"], a)
        assert e.startswith(("It", "Its")), (r["id"], e)


def test_wordings_fit_28_columns_use_font_glyphs_and_have_no_dashes():
    g = font_glyphs()
    assert ";" not in g and "," in g
    for r in ST:
        for k in ("line_actor", "line_enemy", "plain", "hint_actor", "hint_enemy", "inflict_line", "tick_line", "expire_line", "name"):
            v = r.get(k)
            if not v:
                continue
            v = v.replace("{target}", "")
            assert not (set(v) - g - {"*"}), (r["id"], k, sorted(set(v) - g), v)
            assert "\u2014" not in v and "\u2013" not in v, (r["id"], k)
            if k in ("line_actor", "line_enemy", "hint_actor", "hint_enemy"):
                assert len(v) <= 28, (r["id"], k, v)
        assert len(r["name"]) + 2 + len(r.get("plain", "")) <= 28, r["id"]


def test_the_shown_line_depends_on_the_target_side():
    fn = body("pp_battle_status_line")
    assert '(_target == "actor") ? "line_actor" : "line_enemy"' in fn
    hint = body("pp_battle_effect_hint")
    assert "pp_battle_status_line(_effect_id, _target)" in hint and hint.index("pp_battle_status_line") < hint.index('"plain"')
    insp = body("pp_battle_status_inspect_line")
    assert 'pp_battle_status_line(_e.id, "actor")' in insp
    # every application passes the side the status landed on
    assert 'pp_battle_effect_hint(_inflicts, _who_side)' in GML and 'pp_battle_effect_hint(_inflicts2, "enemy")' in GML
    assert 'pp_battle_effect_hint(_battle.enemy.inflicts_on_hit, "actor")' in GML


def test_jittery_says_what_it_does_on_both_sides():
    j = [r for r in ST if r["id"] == "jittery"][0]
    assert "twice" in j["line_actor"].lower() and "twice" in j["line_enemy"].lower()
    assert (ROOT / "data/status_effects.json").read_bytes() == (ROOT / "game/datafiles/status_effects.json").read_bytes()
