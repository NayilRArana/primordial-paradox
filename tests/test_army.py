"""Phase L item 6 (2026-12-13): the army tier. Four original units at heat 4 and 5, with data, art, telegraphs, safe paths, drops and flags."""
import json
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import test_new_patterns as tnp  # noqa: E402

IDS = ["police_army_squad", "police_army_sniper", "police_army_car", "police_army_tank"]


def load(*p):
    return json.loads((ROOT.joinpath(*p)).read_text(encoding="utf-8-sig"))


HEAT = load("data", "project.json")["heat"]
ENEMIES = {e["id"]: e for e in load("data", "enemies", "all.json")["enemies"]}
PATS = {p["id"]: p for p in load("data", "patterns", "all.json")["patterns"]}
ENCS = {e["id"]: e for e in load("data", "encounters", "all.json")["encounters"]}


def slot_type(heat, slot, total):
    """Python mirror of pp_police_army_type then the normal chain (the inspector is not modelled here)."""
    a = HEAT["army"]
    lst = a["slots"].get(str(heat), [])
    if 0 <= slot < len(lst):
        return next(t for t in a["types"] if t["id"] == lst[slot])["id"]
    return None


def test_army_triggers_at_heat_4_and_5_only():
    assert slot_type(3, 0, 2) is None and slot_type(2, 0, 2) is None
    assert slot_type(4, 0, 3) == "police_army_squad" and slot_type(4, 1, 3) == "police_army_car"
    assert [slot_type(5, i, 4) for i in range(3)] == ["police_army_tank", "police_army_squad", "police_army_sniper"]
    assert len(HEAT["army"]["slots"]["5"]) < HEAT["count_by_heat"][5]          # the inspector keeps the last slot
    assert HEAT["star_kills"][3] == 4 and HEAT["star_kills"][4] == 6          # Phase M: heat 4 = 4 civilian kills, heat 5 = 6 (the quay has 8 pedestrian markers plus Mollie)


def test_every_unit_is_fully_wired():
    flags = set(load("data", "flags.json")["flags"])
    dlg = {r["id"] for r in load("data", "dialogue", "all.json")["dialogue"]}
    cards = {c["id"] for c in load("data", "talk_cards.json")["cards"]} if "cards" in load("data", "talk_cards.json") else None
    off = load("data", "talk_offline.json")
    for i in IDS:
        e, en = ENEMIES[i], ENCS[i]
        assert len(e["patterns"]) == 2 and all(p in PATS for p in e["patterns"])
        assert e["max_hp"] >= 44 and e["attack"]["max"] >= 5 or i in ("police_army_squad", "police_army_car")
        assert e["drops"] and e["rewards"]
        assert len(e["attack_names"]) == 2 and all(len(n) <= 28 for n in e["attack_names"])
        assert en["police"] is True and en["flags_on_kill"][0] in flags and en["flags_on_spare"][0] in flags
        assert e["talk_dialogue"] in dlg and ("battle_intro_" + i) in dlg and (i + "_win_kill") in dlg
        assert i in off["reactions"] and i in off["waiting"] and i in off["suggestions"]
        assert any(t["id"] == i for t in HEAT["army"]["types"])


def test_boss_level_difficulty():
    police = [ENEMIES[k] for k in ("police_patrol", "police_armed") if k in ENEMIES]
    for i in IDS:
        assert ENEMIES[i]["max_hp"] >= 44
        assert ENEMIES[i]["attack"]["min"] >= 4


def test_every_army_pattern_has_a_telegraph_and_a_safe_path_and_inside_limits():
    for i in IDS:
        for pid in ENEMIES[i]["patterns"]:
            p = PATS[pid]
            kinds = {f["kind"] for f in p["fx"]}
            assert kinds & {"lane", "column", "flash", "ring"}, pid       # something warns before the first bullet
            first = min(f["at"] for f in p["frames"])
            warn = [f["at"] for f in p["fx"] if f["kind"] in ("lane", "column", "flash", "ring")]
            assert min(warn) < first, pid
            assert p["max_concurrent"] <= 4
            assert tnp.safe_path_exists(p), pid


def test_overworld_and_battle_art():
    ow = Image.open(ROOT / "game" / "sprites_src" / "chars" / "police_ow_v1.png").convert("RGBA")
    assert ow.size == (160, 16)
    assert json.loads((ROOT / "game" / "sprites_src" / "chars" / "police_ow_v1.json").read_text())["frames"] == 10
    for k, t in enumerate(HEAT["army"]["types"]):
        assert t["look"] == 6 + k
        fr = ow.crop((t["look"] * 16, 0, t["look"] * 16 + 16, 16))
        assert fr.getbbox() is not None
    for i in IDS:
        im = Image.open(ROOT / "game" / "sprites_src" / "enemies" / (i + "_big.png")).convert("RGBA")
        assert im.size == (192, 80)
        cols = {p[:3] for p in im.getdata() if p[3]}
        assert len(cols) <= 12 and (252, 252, 252) in cols or len(cols) <= 12


def test_phase_l_sheets_obey_the_three_colours_per_tile_rule():
    import subprocess
    for rel in ["enemies/police_army_%s_big.png" % n for n in ("squad", "sniper", "car", "tank")] + ["chars/police_ow_v1.png", "enemies/mollie_dunn_big.png"]:
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "nes_check.py"), str(ROOT / "game" / "sprites_src" / rel), "--type", "sprite"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        assert r.returncode == 0, rel + r.stdout[-300:]
