#!/usr/bin/env python3
"""wire_s1_approach.py: the courtyard intro, as data.

Card PP-INTRO (t_def3d8fc). The scene the run opens with, and its three pages of narration, are this card's own words,
so they are written here rather than merged out of authoring\\: the authored S1 move-in stays a dormant draft until
PP-SCENES-WIRE merges it (tools\\sync_data.py keeps authoring\\ out of the build for exactly that reason, and
tests\\test_scenes_s1_s3.py refuses a draft whose flags collide with the live ones).

What this writes, all idempotent and all byte spliced so the rest of each registry keeps its formatting:

    data/scenes/all.json      the s1_approach row: the courtyard map, the arrival tile, fade in, wait, say, end
    data/dialogue/all.json    the s1_courtyard row: three pages, three lines each, 28 characters a line
    pp_config.gml             PP_NEW_GAME_MAP is the courtyard and PP_NEW_GAME_SCENE names the scene, so the run
                              opens where the story opens instead of on the ship's deck

The scene is also the check on the map: a start tile that a wall has swallowed fails tests\\test_wessex_court.py.

Usage:
    python tools/wire_s1_approach.py            write, and print what changed
    python tools/wire_s1_approach.py --check    exit 1 when the data is stale
"""

from __future__ import annotations

import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD = "PP-INTRO (t_def3d8fc)"
COURT_MAP = "wessex_lane_montefiore_court"

SCENES = os.path.join(ROOT, "data", "scenes", "all.json")
DIALOGUE = os.path.join(ROOT, "data", "dialogue", "all.json")
CONFIG = os.path.join(ROOT, "game", "scripts", "pp_config", "pp_config.gml")

APPROACH_SCENE = {
    "id": "s1_approach",
    "name": "S1 APPROACH: the courtyard outside Montefiore, Wessex Lane",
    "map": COURT_MAP,
    "start": {"x": 15, "y": 21},
    "commands": [
        {"cmd": "fade", "mode": "in"},
        {"cmd": "wait", "steps": 18},
        {"cmd": "say", "id": "s1_courtyard"},
        {"cmd": "end"},
    ],
}

APPROACH_DIALOGUE = {
    "id": "s1_courtyard",
    "speaker": "narrator",
    "pages": [
        {"speaker": "narrator", "lines": ["* Montefiore. Block C.", "* Four floors of brick.",
                                          "* NO BALL GAMES."]},
        {"speaker": "narrator", "lines": ["* The tarmac is soft.", "* Two vans, one family.",
                                          "* Everybody looks down."]},
        {"speaker": "zander", "lines": ["* \"Room seven.\"", "* \"Third floor.\"", "* \"One lift.\""]},
    ],
}


def read(path):
    with io.open(path, "r", encoding="utf-8-sig") as handle:
        return handle.read()


def write(path, text):
    with io.open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def upsert(text, row):
    """Replace the row with this id, or append it before the closing bracket. Text, not a json round trip: these
    registries are hand formatted and a re-dump would rewrite every line of a file this card does not own."""
    block = "\n".join("    " + line for line in json.dumps(row, indent=2, ensure_ascii=False).splitlines())
    key_line = '"id": %s,' % json.dumps(row["id"])
    if key_line in text:
        pattern = re.compile(r'\n    \{\n      ' + re.escape(key_line) + r'.*?\n    \}', re.S)
        match = pattern.search(text)
        if not match:
            raise SystemExit("found %s but could not read its block" % row["id"])
        return text[:match.start(0)] + "\n" + block + text[match.end(0):]
    end = text.rfind("\n  ]")
    if end < 0:
        raise SystemExit("no closing array bracket to splice before")
    return text[:end] + ",\n" + block + text[end:]


def config_text(text):
    text = text.replace('#macro PP_NEW_GAME_MAP "southampton_town_quay"', '#macro PP_NEW_GAME_MAP "%s"' % COURT_MAP)
    if "#macro PP_NEW_GAME_SCENE" not in text:
        text = re.sub(r'(#macro PP_NEW_GAME_SPAWN "[^"]*"\n)',
                      lambda m: m.group(1) +
                      '/// Card ' + CARD + ': the walk up the courtyard is the first thing the run says, so the new\n'
                      '/// game request names it here rather than leaving the player to find the door in silence.\n'
                      '#macro PP_NEW_GAME_SCENE "s1_approach"\n', text, count=1)
    return text


def main():
    check = "--check" in sys.argv
    jobs = []
    for path, row in ((SCENES, APPROACH_SCENE), (DIALOGUE, APPROACH_DIALOGUE)):
        old = read(path)
        jobs.append((path, old, upsert(old, row)))
    old_config = read(CONFIG)
    jobs.append((CONFIG, old_config, config_text(old_config)))

    if check:
        stale = [os.path.relpath(path, ROOT) for path, old, new in jobs if old != new]
        print("STALE: " + ", ".join(stale) if stale else "the S1 approach is current")
        return 1 if stale else 0

    for path, old, new in jobs:
        if old != new:
            write(path, new)
            print("wrote %s" % os.path.relpath(path, ROOT))
    print("wire_s1_approach: scene %s on %s, dialogue %s, new game scene %s"
          % (APPROACH_SCENE["id"], COURT_MAP, APPROACH_DIALOGUE["id"], "s1_approach"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
