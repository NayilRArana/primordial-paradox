#!/usr/bin/env python3
"""wire_intro_carpark.py: the game's opening, as data (card PP-CUTSCENE-REAL, t_83c3840b).

Cold boot to control, with no key after NEW GAME, is a route a player walks:

    title -> crawl -> carpark (scene s0_carpark, map halls_car_park)
          -> arrive  (scene s0_quay, map southampton_town_quay)
          -> quay    (the map step that already existed, unchanged)
          -> morgan -> percy

`s0_carpark` is B1, B2, B3 and B4: the car park outside Montefiore Halls, the cut to black, the return outside,
and Urien at the reception door. `s0_quay` is B6 and B7: the storm at the quay, and Konrad's sprite walking into
Zander's and being destroyed. The route hands from one to the other, so neither scene needs a branch or a flag,
and the end of s0_quay hands to the quay map step, which is what puts the player in control (B8) on the spawn
tile the route has always used.

What this tool owns:

    data/dialogue/all.json      the intro's thirteen entries, c_* ids only
    data/scenes/all.json        s0_carpark and s0_quay
    data/slice.json             the crawl's next, and the two steps it now hands to

It writes text, not re-serialised JSON: the three files are shared with every other lane, and a json.dump would
reindent all of them. Every line it writes is checked against the box the game draws it in (28 characters, three
lines a page), so a typo here fails in this tool instead of on the screen.

Usage:
    python tools/wire_intro_carpark.py            write the three files
    python tools/wire_intro_carpark.py --check    exit 1 when any of them is stale
"""

from __future__ import annotations

import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import wire_s1_approach as w1  # noqa: E402  read, block_text and upsert: the text splicers the S1 card wrote

DIALOGUE = os.path.join(ROOT, "data", "dialogue", "all.json")
SCENES = os.path.join(ROOT, "data", "scenes", "all.json")
SLICE = os.path.join(ROOT, "data", "slice.json")
CARD = "PP-CUTSCENE-REAL (t_83c3840b)"

LINE_CHARS = 28
PAGES = 3
PAGE_LINES = 3

CARPARK = "halls_car_park"
QUAY = "southampton_town_quay"


def read(path):
    with io.open(path, "r", encoding="utf-8-sig", newline="") as handle:
        return handle.read()


# ---------------------------------------------------------------------------------------------------------------
# The words. Urien is heard at the door: ouranos_ow24 is one 16x24 frame with no walk cycle, so the intro does not
# put him on the floor. That is the card's own reading of B3, which says he CALLS OUT, and it is the honest one:
# a single frame dragged around the map would be a stand in for art that does not exist.

def dialogue_rows():
    def pages(speaker, *page_lines):
        return {"speaker": speaker, "pages": [{"speaker": speaker, "lines": list(lines)} for lines in page_lines]}

    rows = [
        pages("narrator", ["* An engine ticks, cooling.", "* Two men, third floor."]),
        pages("konrad", ["Third floor. Naturally.", "Carry the bags up, he said."]),
        pages("zander", ["It's a car park, Konrad.", "Two minutes from the door."]),
        pages("konrad", ["Two minutes. In this.", "With the bags."]),
        pages("urien", ["Wait. You two. Wait.", "Don't walk off on me."]),
        pages("zander", ["Sir?"]),
        pages("urien", ["Third floor. Same as yours.", "The lift died on Tuesday.", "I can't manage the stairs."]),
        pages("konrad", ["And?"]),
        pages("urien", ["It's one bag.", "It's her things."]),
        pages("zander", ["...Give it here.", "We're going up anyway."]),
        pages("konrad", ["Get in. We'll drive round.", "It's blowing a gale."]),
        pages("konrad", ["Southampton. Ten past four.", "Told you it'd be wet."]),
        pages("zander", ["It's a hurricane."]),
        pages("konrad", ["It's a Tuesday."]),
        pages("zander", ["Konrad. Look at me.", "Konrad?"]),
        pages("zander", ["...Konrad.", "You were just here."]),
    ]
    ids = ["c_carpark_engine", "c_konrad_floor", "c_zander_bags", "c_konrad_wind", "c_urien_call",
           "c_zander_sir", "c_urien_plea", "c_konrad_flat", "c_urien_one_bag", "c_zander_helps",
           "c_konrad_keys", "c_quay_arrive", "c_quay_zander", "c_quay_tuesday", "c_quay_look", "c_quay_alone"]
    out = []
    if len(ids) != len(rows):
        raise SystemExit("%d dialogue ids for %d rows" % (len(ids), len(rows)))
    for dialogue_id, row in zip(ids, rows):
        row = dict({"id": dialogue_id}, **row)
        validate_dialogue(row)
        out.append(row)
    return out


def validate_dialogue(row):
    """The box's own limits, before the file is touched: three pages, three lines, 28 characters."""
    pages = row["pages"]
    if not (1 <= len(pages) <= PAGES):
        raise SystemExit("%s has %d pages, the box holds %d" % (row["id"], len(pages), PAGES))
    for index, page in enumerate(pages):
        if not (1 <= len(page["lines"]) <= PAGE_LINES):
            raise SystemExit("%s page %d has %d lines, the box holds %d"
                             % (row["id"], index, len(page["lines"]), PAGE_LINES))
        for line in page["lines"]:
            if len(line) > LINE_CHARS:
                raise SystemExit("%s page %d: %r is %d characters, the box holds %d"
                                 % (row["id"], index, line, len(line), LINE_CHARS))


# ---------------------------------------------------------------------------------------------------------------
# The scenes. B1 to B4 in the car park, B6 and B7 at the quay. Says carry a hold, so the whole thing plays with no
# key: that is the card's no input requirement, and it is the one place in the game that asks for it.

def scene_rows():
    carpark = [
        {"cmd": "fade", "mode": "in", "steps": 1},
        # The car is sound only: no tile in the shipped sheets is a car, and the card's list of new assets is
        # actors, ambience and map, not a vehicle. The engine is the car.
        {"cmd": "ambience", "id": "car_engine_loop", "gain": 0.26},
        {"cmd": "wait", "steps": 90},
        {"cmd": "sfx", "id": "door_hatch"},
        {"cmd": "ambience", "id": "park_ambient", "gain": 0.30},
        {"cmd": "spawn", "actor": "konrad", "x": 14, "y": 14},
        {"cmd": "face", "actor": "konrad", "dir": "right"},
        {"cmd": "say", "id": "c_carpark_engine", "hold": 75},
        {"cmd": "say", "id": "c_konrad_floor", "hold": 75},
        {"cmd": "say", "id": "c_zander_bags", "hold": 75},
        {"cmd": "say", "id": "c_konrad_wind", "hold": 60},
        # B1: toward the reception doors. Two moves of four, not one of eight: a move is capped at eight tiles, and
        # the pair land on the lawn in front of the door (15,10 and 14,10).
        {"cmd": "move", "dir": "up", "tiles": 4},
        {"cmd": "move", "actor": "konrad", "dir": "up", "tiles": 4},
        # B2: a cut to black, held. steps 1 is the cut; the default twelve is the fade the rest of the game uses.
        {"cmd": "fade", "mode": "out", "steps": 1},
        {"cmd": "wait", "steps": 75},
        # B3: back outside, and Urien at the door.
        {"cmd": "fade", "mode": "in", "steps": 1},
        {"cmd": "say", "id": "c_urien_call", "hold": 90},
        {"cmd": "say", "id": "c_zander_sir", "hold": 60},
        {"cmd": "say", "id": "c_urien_plea", "hold": 140},
        {"cmd": "say", "id": "c_konrad_flat", "hold": 60},
        {"cmd": "say", "id": "c_urien_one_bag", "hold": 75},
        {"cmd": "say", "id": "c_zander_helps", "hold": 90},
        {"cmd": "say", "id": "c_konrad_keys", "hold": 90},
        # B4: back to the bays, the car, and the drive out.
        {"cmd": "move", "dir": "down", "tiles": 4},
        {"cmd": "move", "actor": "konrad", "dir": "down", "tiles": 4},
        {"cmd": "sfx", "id": "door_hatch"},
        {"cmd": "ambience", "id": "car_engine_loop", "gain": 0.26},
        # B5: the cut to black, and a hold on it, because a cut that is replaced by the next scene's fade in on the
        # next frame is a flash of black rather than a cut.
        {"cmd": "fade", "mode": "out", "steps": 1},
        {"cmd": "wait", "steps": 45},
        {"cmd": "ambience", "stop": True},
        {"cmd": "end"},
    ]
    quay = [
        {"cmd": "fade", "mode": "in", "steps": 1},
        # B6: wind and water. The hurricane is the map's own storm bed (pp_audio_wind_step); this is the water
        # under it, and the two are heard together.
        {"cmd": "ambience", "id": "water_quay", "gain": 0.30},
        {"cmd": "spawn", "actor": "konrad", "x": 23, "y": 1},
        {"cmd": "face", "actor": "konrad", "dir": "right"},
        {"cmd": "say", "id": "c_quay_arrive", "hold": 90},
        {"cmd": "flash", "steps": 2},
        {"cmd": "sfx", "id": "thunder_soft"},
        {"cmd": "shake", "steps": 8, "strength": 1},
        {"cmd": "say", "id": "c_quay_zander", "hold": 60},
        {"cmd": "say", "id": "c_quay_tuesday", "hold": 60},
        {"cmd": "say", "id": "c_quay_look", "hold": 90},
        # B7: Konrad walks into Zander and is destroyed, and it is not silent.
        {"cmd": "move", "actor": "konrad", "dir": "right", "tiles": 1},
        {"cmd": "sfx", "id": "merge_swell"},
        {"cmd": "flash", "steps": 1},
        {"cmd": "destroy", "actor": "konrad"},
        {"cmd": "say", "id": "c_quay_alone", "hold": 110},
        {"cmd": "ambience", "stop": True},
        {"cmd": "end"},
    ]
    return [
        {"id": "s0_carpark", "name": "S0 the car park: the engine, the cut, and Urien at the door",
         "map": CARPARK, "start": {"x": 15, "y": 14}, "commands": carpark},
        {"id": "s0_quay", "name": "S0 the quay: the storm, and Konrad walks into Zander",
         "map": QUAY, "start": {"x": 24, "y": 1}, "commands": quay},
    ]


# ---------------------------------------------------------------------------------------------------------------
# The route: the crawl hands to the car park, and the car park hands to the arrival at the quay. The quay map step
# itself is untouched, so every shot in data/slice.json's own shot table still names a step that exists.

NEW_STEPS = [
    {"id": "carpark", "kind": "scene", "label": "the car park outside Montefiore Halls", "scene": "s0_carpark",
     "next": "arrive"},
    {"id": "arrive", "kind": "scene", "label": "the Town Quay, first sight of the storm", "scene": "s0_quay",
     "next": "quay"},
]


def splice_route(text):
    """The crawl hands to the car park, and the two new steps sit between it and the quay."""
    body = text
    pattern = re.compile(r"(\n      \{\n        \"id\": \"crawl\",.*?\n      \})", re.S)
    match = pattern.search(body)
    if not match:
        raise SystemExit("data/slice.json has no crawl step to hand from")
    crawl = match.group(1)
    if '"next": "carpark"' in crawl:
        fixed = crawl
    else:
        fixed = crawl.replace('"next": "quay"', '"next": "carpark"')
        if fixed == crawl:
            raise SystemExit("the crawl step does not hand to quay; it is not the row this card knows")
    if '"id": "carpark"' in body:
        # Already spliced: drop the two steps and put them back, so a re-run is idempotent and the order is ours.
        for step in NEW_STEPS:
            body = re.sub(r',?\n      \{\n        "id": "%s",.*?\n      \}' % re.escape(step["id"]),
                          "", body, count=1, flags=re.S)
        match = pattern.search(body)
        if not match:
            raise SystemExit("data/slice.json lost its crawl step while re-splicing")
        crawl = match.group(1)
        fixed = crawl.replace('"next": "quay"', '"next": "carpark"')
    steps = ""
    for step in NEW_STEPS:
        steps += ",\n" + w1.block_text(step, "      ")
    return body[:match.start()] + fixed + steps + body[match.end():]


def main():
    check = "--check" in sys.argv
    text_dialogue = read(DIALOGUE)
    text_scenes = read(SCENES)
    text_slice = read(SLICE)

    new_dialogue = text_dialogue
    for row in dialogue_rows():
        new_dialogue = w1.upsert(new_dialogue, "dialogue", row)
    new_scenes = text_scenes
    for row in scene_rows():
        new_scenes = w1.upsert(new_scenes, "scenes", row)
    new_slice = splice_route(text_slice)

    for name, text in (("data/dialogue/all.json", new_dialogue), ("data/scenes/all.json", new_scenes),
                       ("data/slice.json", new_slice)):
        json.loads(text)

    if check:
        stale = []
        for name, new, old in (("data/dialogue/all.json", new_dialogue, text_dialogue),
                               ("data/scenes/all.json", new_scenes, text_scenes),
                               ("data/slice.json", new_slice, text_slice)):
            if new != old:
                stale.append(name)
        print("STALE: " + ", ".join(stale) if stale else "the intro is current")
        return 1 if stale else 0

    for path, new, old in ((DIALOGUE, new_dialogue, text_dialogue), (SCENES, new_scenes, text_scenes),
                           (SLICE, new_slice, text_slice)):
        if new != old:
            with io.open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(new)

    print("wire_intro_carpark: %d dialogue rows, %d scenes, the route's crawl hands to the car park"
          % (len(dialogue_rows()), len(scene_rows())))
    for row in scene_rows():
        says = sum(1 for c in row["commands"] if c["cmd"] == "say")
        holds = sum(c.get("hold", 0) for c in row["commands"] if c["cmd"] == "say")
        print("wire_intro_carpark: %s on %s, %d commands, %d says, %d hold steps typed by the scene itself"
              % (row["id"], row["map"], len(row["commands"]), says, holds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
