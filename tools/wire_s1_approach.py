#!/usr/bin/env python3
"""wire_s1_approach.py: the intro's words, as data.

Card PP-INTRO (t_def3d8fc). Three beats on three maps: the street outside the gate, the lawn between the wings, and
room 4.12. The lines are the ones posted on the card, unchanged in wording. The box's own limits (28 characters a line,
3 lines a page, 3 pages a box, spec 05) decide how they are cut: a sentence the card wrote as one line becomes the
lines the box can show, and a beat that needs more than nine lines becomes more than one box, played in order.

What this tool does NOT own: the maps. `tools/make_wessex_court.py` writes the courtyard row and the two scene
triggers that point at `s1_courtyard_play` and `s1_room_play`, so the ids here and the trigger ids there are one
agreement. The opening pair lives in `game/scripts/pp_config/pp_config.gml`:

    #macro PP_NEW_GAME_MAP "wessex_lane_montefiore_court"
    #macro PP_NEW_GAME_SCENE "s1_approach"

`--check` compares the committed files only. `output/` is gitignored and must never enter the comparison, or the
check is green here and red in a clean checkout.
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENES = os.path.join(ROOT, "data", "scenes", "all.json")
DIALOGUE = os.path.join(ROOT, "data", "dialogue", "all.json")

WIDTH = 28
LINES_PER_PAGE = 3
PAGES_PER_ROW = 3

# The card's three beats, in card order. Narration keeps the asterisk the card's text carries; speech is quoted,
# which is how every other row reads.
BLOCKS = {
    "s1_approach_lines": [
        ("narrator", ["* Wessex Lane. Two wings of red brick, a lawn, a bike rack with one bike missing a wheel.",
                      "* A man is standing at the gate with a box he has not put down."]),
        ("konrad", ['"Montefiore. Fourth block. You are in the small room."']),
        ("zander", ['"The letter said the room with the desk under the window."']),
        ("konrad", ['"I wrote the letter. I asked for the small one."']),
        ("narrator", ["* He lifts the second box without being asked, and does not hand it over."]),
        ("konrad", ['"Your brother had a first from Cambridge by your age."',
                    '"You will not be the second disappointment in this family."']),
        ("narrator", ["* He walks in without looking back to see whether you follow."]),
    ],
    "s1_courtyard_lines": [
        ("narrator", ["* A square of lawn between two wings. Bins. A door marked LAUNDRY."]),
        ("konrad", ['"Eight hours a day. I will know the hours you keep."']),
        ("zander", ['"I have a timetable."']),
        ("konrad", ['"You have a timetable I have seen."']),
        ("narrator", ["* He does not raise his voice. That is the part that lands."]),
        ("konrad", ['"Second year you will have a paper. Not a hope of one. A paper."']),
        ("narrator", ["* Somewhere above, a window closes."]),
    ],
    "s1_room_lines": [
        ("narrator", ["* Room 4.12. A bed, a desk under the window, a chair, a wardrobe with a swollen door."]),
        ("konrad", ['"The desk faces the wall so the window cannot distract you."']),
        ("zander", ['"I can turn it."']),
        ("konrad", ['"You can. You will not."']),
        ("narrator", ["* He squares the last box to the wall with his foot."]),
        ("konrad", ['"I built this. Every door you walk through, I paid for it."']),
        ("narrator", ["* The radiator ticks. It stops while he is speaking."]),
        ("konrad", ['"Do not embarrass me in front of people who matter."']),
        ("narrator", ["* He leaves. The door does not quite close.",
                      "* On the desk, a card in his hand: MONTE FIORE, 4.12."]),
        ("zander", ['"Right."']),
    ],
}

# The card writes the names its reviewers know; the game's rows address a speaker the way `data/sfx_blips.json` does,
# where Konrad is Kronos and Zander is Zeus. A row whose speaker is not in that table prints with no voice, and
# tests/test_sfx_blips.py exists to catch exactly that.
SPEAKER = {"konrad": "kronos", "zander": "zeus", "narrator": "narrator"}

RETIRED_DIALOGUE = ("s1_courtyard", "s1_approach_lines", "s1_courtyard_lines", "s1_room_lines")



def read(path):
    with io.open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def wrap(line, width=WIDTH):
    """The box holds 28 characters on a line, so a sentence the card wrote as one line is cut where the box can show
    it. Words are kept whole; nothing is reworded."""
    if len(line) <= width:
        return [line]
    out, current = [], ""
    for word in line.split(" "):
        candidate = word if not current else current + " " + word
        if len(candidate) <= width:
            current = candidate
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def pages_for(pages):
    """One page per speaker turn, at most three lines a page and three pages a box (spec 05)."""
    turns, current, speaker = [], [], None
    for speaker_name, lines in pages:
        speaker_name = SPEAKER[speaker_name]
        for line in lines:
            for piece in wrap(line):
                if speaker_name != speaker or len(current) == LINES_PER_PAGE:
                    if current:
                        turns.append((speaker, current))
                    current, speaker = [], speaker_name
                current.append(piece)
    if current:
        turns.append((speaker, current))
    boxes, group = [], []
    for speaker_name, lines in turns:
        group.append({"speaker": speaker_name, "lines": lines})
        if len(group) == PAGES_PER_ROW:
            boxes.append(group)
            group = []
    if group:
        boxes.append(group)
    return boxes


def dialogue_rows(prefix):
    rows = []
    for index, box in enumerate(pages_for(BLOCKS[prefix]), start=1):
        rows.append({"id": "%s_%d" % (prefix, index), "speaker": box[0]["speaker"], "pages": box})
    return rows


def scene_rows():
    beats = [
        ("s1_approach", "S1 APPROACH: the gate outside Montefiore, Wessex Lane",
         "wessex_lane_montefiore_court", 15, 21, "s1_approach_lines", True),
        ("s1_courtyard_play", "S1 COURTYARD: the lawn between the wings",
         "wessex_lane_montefiore_court", 15, 10, "s1_courtyard_lines", False),
        ("s1_room_play", "S1 ROOM: 4.12, Montefiore",
         "wessex_lane_montefiore", 7, 12, "s1_room_lines", False),
    ]
    out = []
    for scene_id, name, map_id, x, y, prefix, fade in beats:
        commands = []
        if fade:
            commands.extend([{"cmd": "fade", "mode": "in"}, {"cmd": "wait", "steps": 18}])
        for row in dialogue_rows(prefix):
            commands.append({"cmd": "say", "id": row["id"]})
        commands.append({"cmd": "end"})
        out.append({"id": scene_id, "name": name, "map": map_id, "start": {"x": x, "y": y},
                    "commands": commands})
    return out


def block_text(row, indent):
    body = json.dumps(row, indent=2, ensure_ascii=False)
    return "\n".join(indent + line for line in body.splitlines())


def upsert(text, key, row):
    """Replace the row with this id in place, or append it before the array's close. Text, not re-serialisation:
    the file's formatting is shared with every other lane and a full rewrite would move all of it."""
    ident = json.dumps(row["id"])
    pattern = re.compile(r'\n    \{\n      "id": %s,.*?\n    \}' % re.escape(ident), re.S)
    body = block_text(row, "    ")
    match = pattern.search(text)
    if match:
        return text[:match.start()] + "\n" + body + text[match.end():]
    end = text.rfind("\n  ]")
    if end < 0:
        raise SystemExit("%s has no closing %s array" % (key, key))
    return text[:end] + ",\n" + body + text[end:]


def drop(text, dialogue_id):
    ident = json.dumps(dialogue_id)
    pattern = re.compile(r',\n    \{\n      "id": %s,.*?\n    \}' % re.escape(ident), re.S)
    return pattern.sub("", text, count=1)


def main():
    check = "--check" in sys.argv
    text_dialogue = read(DIALOGUE)
    text_scenes = read(SCENES)

    rows = []
    for prefix in BLOCKS:
        rows.extend(dialogue_rows(prefix))

    new_dialogue = text_dialogue
    for dialogue_id in RETIRED_DIALOGUE:
        new_dialogue = drop(new_dialogue, dialogue_id)
    for row in rows:
        new_dialogue = upsert(new_dialogue, "dialogue", row)

    new_scenes = text_scenes
    scenes = scene_rows()
    for row in scenes:
        new_scenes = upsert(new_scenes, "scenes", row)

    json.loads(new_dialogue)
    json.loads(new_scenes)

    if check:
        stale = []
        if new_dialogue != text_dialogue:
            stale.append("data/dialogue/all.json")
        if new_scenes != text_scenes:
            stale.append("data/scenes/all.json")
        print("STALE: " + ", ".join(stale) if stale else "the S1 approach is current")
        return 1 if stale else 0

    if new_dialogue != text_dialogue:
        with io.open(DIALOGUE, "w", encoding="utf-8", newline="") as handle:
            handle.write(new_dialogue)
    if new_scenes != text_scenes:
        with io.open(SCENES, "w", encoding="utf-8", newline="") as handle:
            handle.write(new_scenes)
    print("wire_s1_approach: %d dialogue rows, %d scenes" % (len(rows), len(scenes)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
