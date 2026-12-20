"""Enemies of our own: the Last Ferryman and Hadrian (REBUILD 1.9b).

read() gives each enemy file by enemy id. add(root) puts them into a copy
of the game rooted at root: rows into data/enemies/all.json,
data/encounters/all.json, data/dialogue/all.json and data/talk_cards.json
(replacing a row of the same id), the three parts of data/talk_offline.json
(reactions, waiting and suggestions), and pictures into
game/sprites_src/bullets when named spr_pp_bul_ and into
game/sprites_src/enemies otherwise. Nothing outside root is written, so the
real game data is never touched by this module.
"""

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ("last_ferryman.json", "hadrian.json")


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


def add(root):
    """Add both enemies to the game copy at root, replacing rows by id. Returns the enemy ids added."""
    root = Path(root)
    enemies = read()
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
        folder = "bullets" if path.name.startswith("spr_pp_bul_") else "enemies"
        dest_dir = root / "game" / "sprites_src" / folder
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest_dir / path.name)
    return sorted(enemies)
