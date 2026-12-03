"""Round 3 fix lane (2026-12-02) tests: banner, quay row 0, stance move, drop cap, equip wield gate.

Source tests in the repo's usual style: read the GML, the generator and the art
tree the game loads and pin the r3-fix shape, so a revert fails.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import make_quay_town  # noqa: E402
import quay_collision_audit as audit  # noqa: E402

DIRECTOR = "game/scripts/pp_battle_director/pp_battle_director.gml"
MEMBER_NAMES = ("zander", "konrad", "hadrian", "percy")


def gml(rel=DIRECTOR):
    return (ROOT / rel).read_text(errors="ignore")


def fn_body(src, name):
    start = src.index("function " + name)
    rest = src[start + len("function " + name):]
    nxt = rest.find("\nfunction ")
    return rest if nxt < 0 else rest[:nxt]


def code_only(text):
    # Same strip test_final_battle.py applies: drop // comments, then lowercase.
    return re.sub(r"//.*", "", text).lower()


def test_banner_contains_no_member_name():
    src = gml()
    # The banner is the closing-board line itself; the percy_dead flag name elsewhere
    # in the function is data, not the banner text.
    banner_lines = [ln for ln in src.splitlines() if "TRIDENT PASSES" in ln]
    assert banner_lines, "trident banner is gone"
    for ln in banner_lines:
        for name in MEMBER_NAMES:
            assert name not in ln.lower(), (name, ln)
    assert "* THE TRIDENT PASSES ON." in src
    # The whole-file code scan test_final_battle.py runs must stay clean.
    code = code_only(src)
    for name in ("zander", "konrad", "hadrian"):
        assert name not in code, name


def test_generator_row_0_matches_committed_quay_row_0():
    built = make_quay_town.build_all()
    committed = audit.room()
    assert built["room"]["tiles"][0] == committed["tiles"][0]
    assert built["room"]["collision"][0] == committed["collision"][0]
    # And the whole room, as test_quay_collision.py pins it.
    assert built["room"]["tiles"] == committed["tiles"]
    assert built["room"]["collision"] == committed["collision"]


def test_boss_stance_not_under_title_and_still_indexed():
    assert not (ROOT / "game/sprites_src/title/boss_stance_r3.png").exists()
    assert not (ROOT / "game/sprites_src/title/boss_stance_r3.json").exists()
    boss_png = ROOT / "game/sprites_src/boss/boss_stance_r3.png"
    boss_json = ROOT / "game/sprites_src/boss/boss_stance_r3.json"
    assert boss_png.is_file() and boss_json.is_file()
    sidecar = json.loads(boss_json.read_text())
    assert sidecar["name"] == "boss_stance_r3"
    # The game draw still resolves: the art index carries the name.
    manifest = json.loads((ROOT / "game/datafiles/art/title_manifest.json").read_text())
    names = {a["name"] for a in manifest.get("animations", []) if isinstance(a, dict) and a.get("name")}
    assert "boss_stance_r3" in names
    assert (ROOT / "game/datafiles/art/boss_stance_r3.png").is_file()


def test_roll_drop_mentions_max_carry():
    roll = fn_body(gml(), "pp_battle_roll_drop")
    assert "max_carry" in roll
    assert "_battle.actor.items" in roll


def test_equip_set_mentions_pp_equip_wields():
    body = fn_body(gml(), "pp_equip_set")
    assert "pp_equip_wields" in body
    assert "pp_equip_owned" in body
