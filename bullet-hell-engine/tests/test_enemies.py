"""test_enemies (REBUILD 1.9b, 1.10): each new enemy is whole, its lines fit,
its makers give the committed files, nobody beats it by standing still, and
adding it changes nothing else.

Not checked, with reason: the fade and actor fields of the ferryman attacks.
The local arena used here has no fade or actor support yet, so those attacks
are written in compilable form (faint sprite names, throws as shots, the
rest recorded in each pattern's fx note in patterns/ferryman.json). The
standing-still check below therefore runs the compiled first attack rather
than the VM version with fade timing. It is not faked: if the arena import
fails the test fails, it does not skip silently.
"""

import copy
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

import enemies
from bhe.arena import Arena
from bhe.bots import still
from bhe.recipe import compile_pattern, read_file
from helpers import ENGINE, GAME

FERRY = enemies.read()["last_ferryman"]
HADRIAN = enemies.read()["hadrian"]


def keywords(card, which):
    words = set()
    for topic in card[which]:
        words.update(topic["keywords"])
    return words


def all_lines(data):
    lines = []
    for row in data["dialogue"]:
        lines += row["lines"]
    pools = data["talk_card"]["pools"]
    for section in pools.values():
        if isinstance(section, dict):
            for tier in section.values():
                lines += tier
        else:
            lines += section
    for tier in data["talk_offline"]["reactions"].values():
        lines += tier
    lines.append(data["talk_offline"]["waiting"])
    lines += data["talk_offline"]["suggestions"]
    return lines


def test_ferryman_is_whole():
    e = FERRY["enemy"]
    for key in ("id", "name", "max_hp", "attack", "sprite", "battle_sprite", "element", "route_kind",
                "patterns", "phases", "immune_to", "fear_tiers", "talk_dialogue", "trust_to_spare",
                "spare_hp_percent", "rewards", "drops", "telegraph_line", "attack_names"):
        assert key in e, key
    assert e["id"] == "last_ferryman" and e["max_hp"] == 36
    assert e["attack"] == {"min": 2, "max": 3}
    assert e["patterns"] == ["m2_ferry_lights", "m2_ferry_fares", "m2_ferry_step"]
    assert e["phases"][0]["hp_at_or_below"] == 70 and e["phases"][0]["pattern_id"] == "m2_ferry_crossing"
    assert {"frightened", "terrified"} <= set(e["immune_to"])
    assert [t["tier"] for t in e["fear_tiers"]] == ["k1", "k2", "k3"]
    assert [t["min_kills"] for t in e["fear_tiers"]] == sorted(t["min_kills"] for t in e["fear_tiers"])
    assert any(r.get("id") == "salve" for r in e["rewards"])
    assert any(d.get("id") == "ferry_ticket" for d in e["drops"])
    enc = FERRY["encounter"]
    assert enc["id"] == "quay_ferryman" and enc["unlock_exempt"] is True and enc["enemies"] == ["last_ferryman"]
    assert {"ferry", "fare", "ticket", "home", "rest"} <= keywords(FERRY["talk_card"], "weak_topics")
    assert {"bridge", "closed", "dead"} <= keywords(FERRY["talk_card"], "strong_topics")


def test_hadrian_is_whole():
    e = HADRIAN["enemy"]
    for key in ("id", "name", "max_hp", "attack", "sprite", "battle_sprite", "element", "route_kind",
                "patterns", "mercy_bands", "phases", "talk_dialogue", "trust_to_spare",
                "spare_hp_percent", "rewards", "drops", "telegraph_line", "attack_names"):
        assert key in e, key
    assert e["id"] == "hadrian" and e["max_hp"] == 44
    assert e["attack"] == {"min": 3, "max": 5}
    assert e["patterns"] == ["m3_hadrian_packets", "m3_hadrian_helm"]
    assert e["phases"][0]["hp_at_or_below"] == 70 and e["phases"][0]["pattern_id"] == "m3_hadrian_witnesses"
    assert enc_id(HADRIAN) == "hadrian_hall"
    assert {"family", "rest"} <= keywords(HADRIAN["talk_card"], "weak_topics")
    assert {"father", "money", "titles"} <= keywords(HADRIAN["talk_card"], "strong_topics")
    # Mercy bands of Percy, copied from the existing percy row when the game is beside us.
    percy_path = GAME / "data" / "enemies" / "all.json"
    if percy_path.is_file():
        rows = json.loads(percy_path.read_text(encoding="utf-8-sig"))["enemies"]
        percy = next(r for r in rows if r["id"] == "percy")
        assert e["mercy_bands"] == percy["mercy_bands"]
    else:
        assert e["mercy_bands"] == [{"min": 0, "speed_mult": 1.0, "fx_power": 1},
                                    {"min": 34, "speed_mult": 1.15, "fx_power": 2},
                                    {"min": 67, "speed_mult": 1.3, "fx_power": 3}]


def enc_id(data):
    return data["encounter"]["id"]


def test_lines_fit():
    limit = 48
    cards_path = GAME / "data" / "talk_cards.json"
    if cards_path.is_file():
        game_cards = json.loads(cards_path.read_text(encoding="utf-8-sig"))["cards"]
        lengths = []

        def walk(x):
            if isinstance(x, str):
                lengths.append(len(x))
            elif isinstance(x, dict):
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)

        for card in game_cards:
            walk(card.get("pools", {}))
        if lengths:
            limit = max(lengths)
    for data in (FERRY, HADRIAN):
        for line in all_lines(data):
            assert len(line) <= limit, (line, limit, len(line))
            assert len(line) <= 64


def test_art_sizes_and_frames():
    art = ENGINE / "enemies" / "art"
    expect = {
        "last_ferryman_big": ((192, 80), 3), "last_ferryman_haunt": ((256, 80), 4),
        "spr_pp_bul_corpse_lamp": ((32, 16), 2), "spr_pp_bul_corpse_lamp_faint": ((32, 16), 2),
        "spr_pp_bul_marsh_light": ((16, 8), 2), "spr_pp_bul_marsh_light_faint": ((16, 8), 2),
        "spr_pp_bul_obol": ((32, 16), 2), "spr_pp_bul_obol_faint": ((32, 16), 2),
        "hadrian_big": ((192, 80), 3), "spr_pp_hadrian_edge": ((384, 80), 6),
        "spr_pp_hadrian_vanish": ((192, 80), 3), "spr_pp_bul_bident_dir": ((128, 16), 8),
        "spr_pp_bul_packet": ((16, 8), 2), "spr_pp_bul_cable": ((16, 8), 2),
        "spr_pp_bul_shade": ((32, 16), 2), "spr_pp_fx_glint": ((24, 8), 3),
    }
    for name, (size, frames) in expect.items():
        with Image.open(art / f"{name}.png") as img:
            assert img.size == size, name
        meta = json.loads((art / f"{name}.json").read_text(encoding="utf-8"))
        assert meta["frames"] == frames and meta["name"] == name, name
    edge = json.loads((art / "spr_pp_hadrian_edge.json").read_text(encoding="utf-8"))
    assert edge["foot"] and all("hand" in p for p in edge["poses"])
    # Faint variants keep at most half the solid pixels.
    for solid_name in ("spr_pp_bul_corpse_lamp", "spr_pp_bul_marsh_light", "spr_pp_bul_obol"):
        with Image.open(art / f"{solid_name}.png") as solid, Image.open(art / f"{solid_name}_faint.png") as faint:
            def opaque(im):
                raw = im.convert("RGBA").tobytes()
                return sum(1 for i in range(3, len(raw), 4) if raw[i])
            solid_n = opaque(solid)
            faint_n = opaque(faint)
            assert 0 < faint_n < solid_n and faint_n * 2 <= solid_n + 4, solid_name


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def test_makers_regenerate_committed_art(tmp_path):
    """Run both makers in a copied tree and compare hashes with the committed art.

    The fixture copies patterns/ and enemies/ both, since a maker may read
    its art (the Part 2 lesson in 'A test that copied too little').
    """
    work = tmp_path / "engine"
    shutil.copytree(ENGINE / "patterns", work / "patterns")
    shutil.copytree(ENGINE / "enemies", work / "enemies")
    original = {p.name: sha(p) for p in sorted((ENGINE / "enemies" / "art").iterdir()) if p.is_file()}
    for maker in ("make_ferryman_art.py", "make_hadrian_art.py"):
        done = subprocess.run([sys.executable, "-B", str(work / "enemies" / maker)],
                              capture_output=True, text=True)
        assert done.returncode == 0, done.stderr
    redone = {p.name: sha(p) for p in sorted((work / "enemies" / "art").iterdir()) if p.is_file()}
    assert redone == original


def minimal_game(root):
    (root / "data" / "enemies").mkdir(parents=True)
    (root / "data" / "encounters").mkdir(parents=True)
    (root / "data" / "dialogue").mkdir(parents=True)
    (root / "data").mkdir(parents=True, exist_ok=True)
    files = {
        "data/enemies/all.json": {"format": 1, "kind": "enemies", "enemies": [
            {"id": "keep_me", "name": "KEEP", "max_hp": 9}, {"id": "hadrian", "name": "OLD HADRIAN"}]},
        "data/encounters/all.json": {"format": 1, "kind": "encounters", "encounters": [
            {"id": "keep_enc", "enemies": ["keep_me"]}]},
        "data/dialogue/all.json": {"format": 1, "kind": "dialogues", "dialogue": [
            {"id": "keep_line", "speaker": "narrator", "lines": ["* hi"]},
            {"id": "talk_hadrian", "speaker": "x", "lines": ["old"]}]},
        "data/talk_cards.json": {"format": 1, "kind": "talk_cards", "cards": [
            {"id": "keep_card", "enemy": "keep_me"}, {"id": "hadrian", "enemy": "hadrian", "old": True}]},
        "data/talk_offline.json": {"format": 1, "kind": "talk_offline", "rules": {},
                                   "reactions": {"keep_me": {"warm": ["K"]}, "hadrian": {"warm": ["OLD"]}},
                                   "waiting": {"keep_me": "KEEP WAITS"},
                                   "suggestions": {"keep_me": ["keep"]}},
    }
    for rel, data in files.items():
        (root / rel).write_text(json.dumps(data), encoding="utf-8")
    return files


def test_add_changes_only_intended_rows(tmp_path):
    root = tmp_path / "game"
    before = minimal_game(root)
    snapshot = copy.deepcopy(before)
    assert enemies.add(root) == ["atlas", "hadrian", "konrad", "last_ferryman", "mika", "prometheus"]

    def load(rel):
        return json.loads((root / rel).read_text(encoding="utf-8"))

    got_enemies = load("data/enemies/all.json")["enemies"]
    assert got_enemies[0] == snapshot["data/enemies/all.json"]["enemies"][0]
    assert [r["id"] for r in got_enemies] == ["keep_me", "hadrian", "last_ferryman", "konrad", "atlas", "prometheus", "mika"]
    assert next(r for r in got_enemies if r["id"] == "hadrian")["max_hp"] == 44

    got_enc = load("data/encounters/all.json")["encounters"]
    assert got_enc[0] == snapshot["data/encounters/all.json"]["encounters"][0]
    assert {r["id"] for r in got_enc} == {"keep_enc", "quay_ferryman", "hadrian_hall", "konrad_hall", "atlas_prison", "prometheus_prison", "mika_deck"}

    got_dlg = load("data/dialogue/all.json")["dialogue"]
    assert got_dlg[0] == snapshot["data/dialogue/all.json"]["dialogue"][0]
    assert len([r for r in got_dlg if r["id"] == "talk_hadrian"]) == 1
    assert next(r for r in got_dlg if r["id"] == "talk_hadrian")["lines"] != ["old"]

    got_cards = load("data/talk_cards.json")["cards"]
    assert got_cards[0] == snapshot["data/talk_cards.json"]["cards"][0]
    assert "old" not in next(r for r in got_cards if r["id"] == "hadrian")

    offline = load("data/talk_offline.json")
    assert offline["reactions"]["keep_me"] == snapshot["data/talk_offline.json"]["reactions"]["keep_me"]
    assert offline["waiting"]["keep_me"] == "KEEP WAITS"
    assert offline["suggestions"]["keep_me"] == ["keep"]
    for eid in ("hadrian", "last_ferryman", "konrad", "atlas", "prometheus", "mika"):
        assert offline["reactions"][eid]["warm"] and offline["waiting"][eid] and offline["suggestions"][eid]

    bullets = root / "game" / "sprites_src" / "bullets"
    others = root / "game" / "sprites_src" / "enemies"
    for name in ("spr_pp_bul_corpse_lamp.png", "spr_pp_bul_corpse_lamp_faint.json", "spr_pp_bul_bident_dir.png",
                 "spr_pp_bul_packet.png", "spr_pp_bul_cable.png", "spr_pp_bul_shade.png"):
        assert (bullets / name).is_file(), name
    for name in ("last_ferryman_big.png", "last_ferryman_haunt.json", "hadrian_big.png",
                 "spr_pp_hadrian_edge.png", "spr_pp_hadrian_edge.json", "spr_pp_hadrian_vanish.png",
                 "spr_pp_fx_glint.png"):
        assert (others / name).is_file(), name

    # A second add replaces by id instead of duplicating.
    enemies.add(root)
    assert [r["id"] for r in load("data/enemies/all.json")["enemies"]] == ["keep_me", "hadrian", "last_ferryman", "konrad", "atlas", "prometheus", "mika"]
    assert len(load("data/dialogue/all.json")["dialogue"]) == len(got_dlg)


def test_ferryman_patterns_compile_and_still_player_is_hit():
    patterns = read_file(ENGINE / "patterns" / "ferryman.json")
    assert set(patterns) == {"m2_ferry_lights", "m2_ferry_fares", "m2_ferry_step", "m2_ferry_crossing"}
    for pid, data in patterns.items():
        assert data["length"] in (740, 690, 744, 760), pid
        compile_pattern(data)
    first = compile_pattern(patterns["m2_ferry_lights"])
    arena = Arena(first, FERRY["encounter"]["seed"])
    while not arena.ended:
        arena.step(still(arena))
    assert arena.hits > 0
