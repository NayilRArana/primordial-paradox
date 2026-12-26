"""Enemies of our own: the Last Ferryman, Hadrian, Konrad, Atlas,
Prometheus and Mika (REBUILD 1.9b).

read() gives each enemy file by enemy id. add(root, ids=None) puts
enemies into a copy of the game rooted at root: rows into
data/enemies/all.json, data/encounters/all.json,
data/dialogue/all.json and data/talk_cards.json (replacing a row of
the same id), the three parts of data/talk_offline.json
(reactions, waiting and suggestions), and pictures into
game/sprites_src/bullets when named spr_pp_bul_ and into
game/sprites_src/enemies otherwise. Nothing outside root is
written, so the real game data is never touched by this module.

With no ids, add() adds every enemy in FILES. tests/test_enemies.py pins
that full set exactly.
"""

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ("last_ferryman.json", "hadrian.json", "konrad.json", "atlas.json",
         "prometheus.json", "mika.json")
# Music each new fight plays: cue id, title and a stream the game already ships in datafiles/streams.
CUES = (("PP-19", "Konrad", "pp_konrad_theme"), ("PP-20", "Hadrian", "pp_battle_v3_fight"),
        ("PP-21", "Atlas", "pp_04_fight_baroque_v11"), ("PP-22", "Prometheus", "pp_fight_v2_fight"))
STRIPS = '"quay_dusk_r3"]'            # the end of the game's list of battle backdrops
DEFAULT_ADD_IDS = ("last_ferryman", "hadrian", "konrad", "atlas", "prometheus", "mika")


def read():
    """Each enemy file, by enemy id."""
    out = {}
    for name in FILES:
        data = json.loads((HERE / name).read_text(encoding="utf-8"))
        out[data["id"]] = data
    return out


def _load(path):
    if not path.is_file():
        raise FileNotFoundError(f"enemies.add: no such file in the game copy: {path}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _save(path, data):
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def _upsert(rows, row):
    for i, old in enumerate(rows):
        if isinstance(old, dict) and old.get("id") == row.get("id"):
            rows[i] = row
            return
    rows.append(row)


def _upsert_into(path, key, rows):
    data = _load(path)
    if not isinstance(data.get(key), list):
        raise ValueError(f"enemies.add: {path} has no {key} list")
    for row in rows:
        _upsert(data[key], row)
    _save(path, data)


def add(root, ids=None):
    """Add enemies to the game copy at root, replacing rows by id.

    ids names the enemies from read() to add. With no ids it adds
    DEFAULT_ADD_IDS. Returns the enemy ids added, sorted.
    """
    root = Path(root)
    all_enemies = read()
    wanted = list(DEFAULT_ADD_IDS) if ids is None else list(ids)
    for eid in wanted:
        if eid not in all_enemies:
            raise ValueError(f"enemies.add: no enemy file for id {eid!r}")
    enemies = {eid: all_enemies[eid] for eid in wanted}
    for data in enemies.values():
        _upsert_into(root / "data" / "enemies" / "all.json", "enemies", [data["enemy"]])
        _upsert_into(root / "data" / "encounters" / "all.json", "encounters", [data["encounter"]])
        _upsert_into(root / "data" / "dialogue" / "all.json", "dialogue", data["dialogue"])
        _upsert_into(root / "data" / "talk_cards.json", "cards", [data["talk_card"]])

        offline_path = root / "data" / "talk_offline.json"
        offline = _load(offline_path)
        parts = data["talk_offline"]
        for part in ("reactions", "waiting", "suggestions"):
            if not isinstance(offline.get(part), dict):
                raise ValueError(f"enemies.add: {offline_path} has no {part} object")
            offline[part][data["id"]] = parts[part]
        _save(offline_path, offline)

    art = HERE / "art"
    for path in sorted(art.iterdir()):
        if not path.is_file() or path.suffix not in (".png", ".json"):
            continue
        folder = ("bullets" if path.name.startswith("spr_pp_bul_") else "bg" if path.name.startswith("bg_battle_") else "enemies")
        dest_dir = root / "game" / "sprites_src" / folder
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest_dir / path.name)
    bullets, patterns = root / "game" / "sprites_src" / "bullets", root / "data" / "patterns" / "all.json"
    if patterns.is_file() and bullets.is_dir():
        from .make_boss_art import sized
        sized(bullets, _load(patterns).get("patterns", []))

    # The backdrop list and the cue table name what a fight may use, so a new backdrop or song is added to them.
    director = root / "game" / "scripts" / "pp_battle_director" / "pp_battle_director.gml"
    if director.is_file():
        text = director.read_bytes().decode("utf-8")
        if '"prison"' not in text and STRIPS in text:
            director.write_bytes(text.replace(STRIPS, STRIPS[:-1] + ', "prison"]', 1).encode("utf-8"))
    audio = root / "data" / "audio.json"
    if audio.is_file():
        _upsert_into(audio, "cues", [{"id": cid, "title": title, "asset": asset, "delivered_file": f"game/datafiles/streams/{asset}.ogg",
                                      "loop": True, "volume": 0.7, "pending": False, "fallback": "PP-06", "placeholder": True,
                                      "placeholder_sound": None, "boss": True} for cid, title, asset in CUES])
    return sorted(enemies)
