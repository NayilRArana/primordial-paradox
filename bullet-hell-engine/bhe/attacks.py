"""Every way the game can play a pattern, worked out from its own data: which enemies use it, at which mercy bands, and at
which police heat. One attack is (pattern id, band, speed multiplier)."""

import json
from fractions import Fraction
from pathlib import Path

SPEED_CAP = Fraction(13, 10)


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=Fraction)


def _patterns_of(enemy):
    """Its own list, what a hp phase adds, and what a TALK answer swaps in."""
    out = list(enemy.get("patterns", []))
    out += [p["pattern_id"] for p in enemy.get("phases", []) if "pattern_id" in p]
    for answer in enemy.get("act_responses", []):
        out += answer.get("pattern_pool", [])
    return out


def _heats(enemy_id, heat):
    """(band, speed) floors pp_police_scale can put on an enemy, one for each heat it can be met at."""
    if not enemy_id.startswith("police_"):
        return [(0, Fraction(1))]
    tiers = {t["id"]: t["tier"] for t in heat["types"] + heat.get("army", {}).get("types", [])}
    tiers[heat["detective"]["id"]] = heat["detective"]["heat"]
    most = len(heat["star_kills"])
    return [(min(2, extra), min(SPEED_CAP, 1 + heat["scale"]["speed_per_extra"] * extra))
            for extra in range(max(0, most - tiers.get(enemy_id, 1)) + 1)]


def attacks(game):
    """{(pattern id, band, speed): [enemy ids]} for the checkout at game. A pattern no enemy uses is listed at band 0."""
    data = Path(game) / "data"
    heat = _read(data / "project.json")["heat"]
    out = {}
    for enemy in _read(data / "enemies" / "all.json")["enemies"]:
        bands = [(i, Fraction(b["speed_mult"])) for i, b in enumerate(enemy.get("mercy_bands", []))] or [(0, Fraction(1))]
        for pid in _patterns_of(enemy):
            for band, speed in bands:
                for floor_band, floor_speed in _heats(enemy["id"], heat):
                    key = (pid, max(band, floor_band), min(SPEED_CAP, max(speed, floor_speed)))
                    users = out.setdefault(key, [])
                    if enemy["id"] not in users:
                        users.append(enemy["id"])
    used = {pid for pid, _, _ in out}
    for raw in _read(data / "patterns" / "all.json")["patterns"]:
        if raw["id"] not in used:
            out[(raw["id"], 0, Fraction(1))] = []
    return out
